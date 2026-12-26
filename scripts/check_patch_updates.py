#!/usr/bin/env python3
"""Detect patch-bundle changes per configured app, not per source bundle."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from scripts.app_patch_fingerprint import app_bundle_digest
from src.utils import detect_forgejo_release


def github_json(url: str) -> dict | list:
    headers = {"Accept": "application/vnd.github+json"}
    token = os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return json.load(response)


def gitlab_release(project: str, tag: str) -> dict:
    """Newest stable GitLab release of ``project`` (tags with a pre-release suffix are skipped)."""
    if tag != "latest":
        raise RuntimeError(f"Only the latest GitLab release is supported, not {tag!r}")
    url = f"https://gitlab.com/api/v4/projects/{quote(project, safe='')}/releases"
    with urlopen(Request(url, headers={"Accept": "application/json"}), timeout=30) as response:
        releases = json.load(response)
    stable = [release for release in releases if "-" not in release["tag_name"]]
    if not stable:
        raise RuntimeError(f"No stable GitLab release found for {project}")
    release = stable[0]
    return {
        "id": release["tag_name"],
        "tag_name": release["tag_name"],
        "published_at": release.get("released_at"),
        "assets": [
            {"id": link.get("id"), "name": link["name"], "size": 0,
             "updated_at": release.get("released_at"),
             "browser_download_url": link["direct_asset_url"]}
            for link in release["assets"]["links"] if link["name"].endswith(".mpp")
        ],
    }


def release_for(entry: dict) -> dict:
    if "forgejo" in entry:
        return detect_forgejo_release(entry["forgejo"], entry["repo"], entry.get("tag", "latest"))
    if "gitlab" in entry:
        from src.utils import detect_gitlab_release
        return detect_gitlab_release(entry["gitlab"], entry.get("tag", "latest"))
    user, repo = entry["user"], entry["repo"]
    tag = entry.get("tag", "latest")
    api = f"https://api.github.com/repos/{user}/{repo}/releases"
    if tag == "latest":
        return github_json(f"{api}/latest")  # type: ignore[return-value]
    if tag == "prerelease":
        releases = github_json(api)
        prereleases = [release for release in releases if release.get("prerelease")]
        if not prereleases:
            raise RuntimeError(f"No prerelease found for {user}/{repo}")
        return max(prereleases, key=lambda release: release["created_at"])
    return github_json(f"{api}/tags/{tag}")  # type: ignore[return-value]


def _asset_url(asset: dict) -> str | None:
    return asset.get("browser_download_url") or asset.get("download_url") or asset.get("direct_asset_url")


def source_state(source: str, entries: list[dict]) -> dict:
    source_entries = json.loads((ROOT / "sources" / f"{source}.json").read_text())
    bundles = []
    for entry in source_entries[1:]:
        if entry.get("repo") == "morphe-cli":
            continue
        release = release_for(entry)
        if "forgejo" in entry:
            repository = f"{entry['forgejo'].rstrip('/')}/{entry['repo']}"
        elif "gitlab" in entry:
            repository = entry["gitlab"]
        else:
            repository = f"{entry['user']}/{entry['repo']}"
        assets = [
            {
                "id": asset.get("id"),
                "name": asset["name"],
                "size": asset.get("size", 0),
                "updated_at": asset.get("updated_at", asset.get("created_at")),
                "digest": asset.get("digest"),
                "download_url": _asset_url(asset),
            }
            for asset in release.get("assets", []) if asset["name"].endswith(".mpp")
        ]
        bundles.append({
            "repository": repository,
            "requested_tag": entry.get("tag", "latest"),
            "release_id": release.get("id", release.get("tag_name")),
            "tag_name": release["tag_name"],
            "published_at": release.get("published_at"),
            "assets": assets,
        })
    return {
        "entries_sha256": entries_hash(entries),
        "bundles": bundles,
    }


def patch_rules(entry: dict) -> list[str] | None:
    path = ROOT / "patches" / f"{entry['app_name']}-{entry['source']}.txt"
    if not path.exists():
        return None
    return [line.strip() for line in path.read_text().splitlines() if line.strip().startswith(("+", "-"))]


def app_entries_hash(entry: dict) -> str:
    app = entry["app_name"]
    build_entry = {key: value for key, value in entry.items() if key != "title"}
    sidecars: dict[str, str] = {}
    for platform in ("apkmirror", "apkpure", "aptoide", "github", "apkcombo", "apkfab"):
        path = ROOT / "apps" / platform / f"{app}.json"
        if path.exists():
            sidecars[str(path.relative_to(ROOT))] = path.read_text()
    for suffix in (".txt", ".options.json"):
        path = ROOT / "patches" / f"{app}-{entry['source']}{suffix}"
        if path.exists():
            sidecars[str(path.relative_to(ROOT))] = path.read_text()
    payload = {"entry": build_entry, "rules": patch_rules(entry), "sidecars": sidecars}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def entries_hash(entries: list[dict]) -> str:
    """Legacy source-wide config hash, retained for state migration."""
    payload = []
    for entry in entries:
        item = {key: value for key, value in entry.items() if key not in {"title", "package"}}
        rules = patch_rules(entry)
        if rules is not None:
            item["patch_rules"] = rules
        payload.append(item)
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _bundle_signature(state: dict | None) -> str:
    """Metadata signature without signed URLs (which may change independently)."""
    if not state:
        return ""
    stable = []
    for bundle in state.get("bundles", []):
        stable.append({
            key: bundle.get(key) for key in ("repository", "requested_tag", "release_id", "tag_name", "published_at")
        })
        stable[-1]["assets"] = [
            {key: asset.get(key) for key in ("id", "name", "size", "updated_at")}
            for asset in bundle.get("assets", [])
        ]
    return hashlib.sha256(json.dumps(stable, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _previous_baseline(
    app: str, source: str, previous: dict, current_source: dict,
    source_entries: list[dict], config_hash: str,
) -> dict:
    """Recover an app-level baseline from the old source-level state during migration."""
    old_source = previous.get("sources", {}).get(source)
    if not old_source:
        return {"source": source, "config_sha256": None, "patch_sha256": None, "bundles_sha256": None}
    old_patch_hash = app_bundle_digest(old_source.get("bundles", []), app, source_entries)
    if old_source.get("entries_sha256") != current_source.get("entries_sha256"):
        old_config_hash = None  # Old state cannot tell which app entry changed; rebuild conservatively.
    else:
        old_config_hash = config_hash
    if old_patch_hash is None and _bundle_signature(old_source) == _bundle_signature(current_source):
        # The source release is unchanged; no missing historical file can imply a patch change.
        old_patch_hash = app_bundle_digest(current_source.get("bundles", []), app, source_entries)
    return {
        "source": source,
        "config_sha256": old_config_hash,
        "patch_sha256": old_patch_hash,
        "bundles_sha256": _bundle_signature(old_source),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--previous", type=Path, required=True)
    parser.add_argument("--state", type=Path, required=True)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    config = json.loads((ROOT / "patch-config.json").read_text())
    entries_by_source: dict[str, list[dict]] = {}
    for entry in config["patch_list"]:
        entries_by_source.setdefault(entry["source"], []).append(entry)

    try:
        previous = json.loads(args.previous.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        previous = {"sources": {}, "apps": {}}

    current_sources = {
        source: source_state(source, entries)
        for source, entries in sorted(entries_by_source.items())
    }
    current_apps: dict[str, dict] = {}
    baseline_apps: dict[str, dict] = {}
    apps_to_build: list[str] = []
    sources_to_build: set[str] = set()
    old_apps = previous.get("apps", {})

    for app_entry in config["patch_list"]:
        app, source = app_entry["app_name"], app_entry["source"]
        config_hash = app_entries_hash(app_entry)
        current_source = current_sources[source]
        previous_source = previous.get("sources", {}).get(source)
        prior = old_apps.get(app)

        current_bundle_hash = _bundle_signature(current_source)
        if prior:
            baseline = prior
            if prior.get("bundles_sha256") == current_bundle_hash:
                patch_hash = prior.get("patch_sha256")
            else:
                patch_hash = app_bundle_digest(
                    current_source["bundles"], app, entries_by_source[source], force_download=True
                )
        else:
            baseline = _previous_baseline(
                app, source, previous, current_source, entries_by_source[source], config_hash
            )
            if baseline.get("patch_sha256") is None or _bundle_signature(previous_source) != _bundle_signature(current_source):
                patch_hash = app_bundle_digest(
                    current_source["bundles"], app, entries_by_source[source], force_download=True
                )
            else:
                patch_hash = baseline["patch_sha256"]

        if patch_hash is None:
            raise RuntimeError(f"Unable to fingerprint patch bundle for {app}/{source}")
        current_app = {
            "source": source,
            "config_sha256": config_hash,
            "patch_sha256": patch_hash,
            "bundles_sha256": current_bundle_hash,
        }
        current_apps[app] = current_app
        baseline_apps[app] = baseline
        if args.force or any(current_app.get(key) != baseline.get(key) for key in ("source", "config_sha256", "patch_sha256")):
            apps_to_build.append(app)
            sources_to_build.add(source)

    candidate = {
        "sources": current_sources,
        "apps": current_apps,
        "apps_to_build": sorted(apps_to_build),
        "baseline_apps": baseline_apps,
    }
    args.state.write_text(json.dumps(candidate, indent=2) + "\n")
    write_output("should_build", str(bool(apps_to_build)).lower())
    write_output("apps_to_build", ",".join(sorted(apps_to_build)))
    write_output("sources_to_build", ",".join(sorted(sources_to_build)))
    print(f"Apps requiring a build: {', '.join(sorted(apps_to_build))}" if apps_to_build else "Patch state is unchanged.")


def write_output(name: str, value: str) -> None:
    output = os.getenv("GITHUB_OUTPUT")
    if output:
        with Path(output).open("a") as file:
            file.write(f"{name}={value}\n")
    else:
        print(f"{name}={value}")


if __name__ == "__main__":
    try:
        main()
    except (HTTPError, KeyError, RuntimeError, TimeoutError) as error:
        print(f"Unable to determine patch state: {error}", file=sys.stderr)
        raise SystemExit(1)
