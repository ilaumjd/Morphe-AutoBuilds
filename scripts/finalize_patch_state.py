#!/usr/bin/env python3
"""Advance app patch fingerprints only for successful or unchanged apps."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def load(path: Path) -> dict:
    try:
        return json.loads(path.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return {"sources": {}, "apps": {}}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--previous", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    args = parser.parse_args()

    previous = load(args.previous)
    candidate = load(args.candidate)
    results = load(args.results)
    successful = set(results.get("successful_apps", []))
    if "successful_apps" not in results:
        successful_sources = set(results.get("successful_sources", []))
        successful.update(
            app for app, state in candidate.get("apps", {}).items()
            if state.get("source") in successful_sources
        )

    pending = set(candidate.get("apps_to_build", []))
    current_apps = candidate.get("apps", {})
    baselines = candidate.get("baseline_apps", {})
    old_apps = previous.get("apps", {})
    merged_apps = {}
    for app, current in current_apps.items():
        if app not in pending or app in successful:
            merged_apps[app] = current
        else:
            baseline = baselines.get(app) or old_apps.get(app)
            if baseline is not None:
                merged_apps[app] = baseline

    args.candidate.write_text(json.dumps({
        "sources": candidate.get("sources", {}),
        "apps": merged_apps,
        "apps_to_build": sorted(pending),
    }, indent=2) + "\n")
    print(f"Recorded app patch state for: {', '.join(sorted(successful)) or 'none'}")


if __name__ == "__main__":
    main()
