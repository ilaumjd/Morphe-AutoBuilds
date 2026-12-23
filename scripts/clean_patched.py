#!/usr/bin/env python3
"""Delete old patched builds (and optionally old originals) to free disk space.

apks/patched keeps every build the pipeline makes. Two ways to prune it:

* Default (needs the ``gh`` CLI): for each app that has a release on GitHub, only the
  APK attached to that release is kept. Builds of apps with no release yet are left alone.
* ``--keep N`` (offline): keep the N newest builds of each app/arch/patch source,
  ordered by build date. Nothing on GitHub is consulted.

Older builds are deleted together with their ``.idsig`` signature and ``.patches.json``
report. Originals in apks/original are only touched with ``--originals K``, which keeps
the K highest versions of each app/arch (older ones are re-downloaded if ever needed).

    python scripts/clean_patched.py --dry-run                 # published-only, list
    python scripts/clean_patched.py --keep 2 --dry-run        # newest 2 per app, list
    python scripts/clean_patched.py --keep 2 --originals 1    # delete it
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from paths import ORIGINAL_APKS_DIR, ORIGINAL_SUFFIXES, PATCHED_APKS_DIR  # noqa: E402

ARCH = r"(?P<arch>arm64-v8a|armeabi-v7a|universal)"
ASSET = re.compile(
    rf"^(?P<app>[^-]+)-{ARCH}-(?P<source>[^-]+)-v(?P<version>.+)-(?P<date>\d{{8}})\.apk$"
)
ORIGINAL = re.compile(
    rf"^(?P<app>[^-]+)-{ARCH}-original-v(?P<version>.+?)"
    rf"(?:{'|'.join(re.escape(s) for s in ORIGINAL_SUFFIXES)})$"
)
SUFFIXES = (".apk.idsig", ".patches.json", ".apk")


def published_assets() -> set[str]:
    out = subprocess.run(
        ["gh", "api", "repos/{owner}/{repo}/releases?per_page=100"],
        check=True, capture_output=True, text=True,
    ).stdout
    return {
        asset["name"]
        for release in json.loads(out)
        for asset in release.get("assets", [])
        if asset["name"].endswith(".apk")
    }


def build_name(path: Path) -> str | None:
    """The ``<...>.apk`` build a file belongs to (the APK itself, its .idsig or report)."""
    for suffix in SUFFIXES:
        if path.name.endswith(suffix):
            return path.name[: -len(suffix)] + ".apk"
    return None


def builds(directory: Path) -> dict[str, list[Path]]:
    """Every file in ``directory`` grouped by the build it belongs to."""
    files: dict[str, list[Path]] = defaultdict(list)
    for path in sorted(directory.iterdir()):
        build = build_name(path) if path.is_file() else None
        if build and ASSET.match(build):
            files[build].append(path)
    return files


def stale_unpublished(directory: Path, published: set[str]) -> tuple[list[Path], list[str]]:
    """Files to delete, and the apps skipped because they have no release."""
    published_apps = {m["app"] for name in published if (m := ASSET.match(name))}
    stale, unpublished = [], set()
    for build, paths in builds(directory).items():
        app = ASSET.match(build)["app"]
        if app not in published_apps:
            unpublished.add(app)
        elif build not in published:
            stale.extend(paths)
    return stale, sorted(unpublished)


def stale_keep_newest(directory: Path, keep: int) -> list[Path]:
    """Files of every build beyond the ``keep`` newest of its app/arch/source."""
    files = builds(directory)
    groups: dict[tuple[str, str, str], list[str]] = defaultdict(list)
    for build in files:
        m = ASSET.match(build)
        groups[(m["app"], m["arch"], m["source"])].append(build)

    def newest_first(build: str) -> tuple[str, float]:
        apk = directory / build
        return ASSET.match(build)["date"], apk.stat().st_mtime if apk.exists() else 0.0

    stale = []
    for names in groups.values():
        for build in sorted(names, key=newest_first, reverse=True)[keep:]:
            stale.extend(files[build])
    return stale


def version_key(version: str) -> tuple:
    return tuple(int(n) for n in re.findall(r"\d+", version))


def stale_originals(directory: Path, keep: int, in_use: set[tuple[str, str, str]]) -> list[Path]:
    """Originals beyond the ``keep`` highest versions of each app/arch.

    An original that a remaining patched build was made from (``in_use``: app, arch and
    patched version, which is the original's version plus an optional ``-p<patches>``)
    is always kept, since apps pinned to an older version would otherwise re-download it.
    """
    groups: dict[tuple[str, str], list[tuple[tuple, Path]]] = defaultdict(list)
    used: set[Path] = set()
    for path in directory.iterdir():
        if not (path.is_file() and (m := ORIGINAL.match(path.name))):
            continue
        app, arch, version = m["app"], m["arch"], m["version"]
        groups[(app, arch)].append((version_key(version), path))
        if any(a == app and r == arch and (v == version or v.startswith(f"{version}-p"))
               for a, r, v in in_use):
            used.add(path)
    stale = []
    for entries in groups.values():
        entries.sort(key=lambda e: (e[0], e[1].stat().st_mtime), reverse=True)
        stale.extend(path for _, path in entries[keep:] if path not in used)
    return stale


def notify(title: str, body: str, priority: str = "default") -> None:
    """Post to ntfy (NTFY_URL / NTFY_TOPIC / NTFY_TOKEN, as notify_ntfy.py). Never raises."""
    base = os.getenv("NTFY_URL", "").rstrip("/")
    if not base:
        print("NTFY_URL not set; skipping ntfy notification.", file=sys.stderr)
        return
    headers = {"Title": title, "Priority": priority, "Tags": "broom"}
    if token := os.getenv("NTFY_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    request = Request(f"{base}/{os.getenv('NTFY_TOPIC', 'morphe')}",
                      data=body.encode("utf-8"), headers=headers, method="POST")
    try:
        with urlopen(request, timeout=30):
            pass
    except (URLError, OSError) as error:
        print(f"ntfy notification failed: {error}", file=sys.stderr)


def size_of(directory: Path) -> int:
    return sum(p.stat().st_size for p in directory.iterdir() if p.is_file()) if directory.is_dir() else 0


def positive(value: str) -> int:
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return n


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="only list what would be deleted")
    parser.add_argument("--keep", type=positive, metavar="N",
                        help="keep the N newest builds per app/arch/source (offline, no gh)")
    parser.add_argument("--originals", type=positive, metavar="K",
                        help="also keep only the K highest original versions per app/arch")
    parser.add_argument("--notify", action="store_true", help="send a summary (or failure) to ntfy")
    parser.add_argument("--dir", type=Path, default=PATCHED_APKS_DIR, help="patched builds folder")
    parser.add_argument("--originals-dir", type=Path, default=ORIGINAL_APKS_DIR,
                        help="original APKs folder")
    args = parser.parse_args()
    args.dir = ROOT / args.dir
    args.originals_dir = ROOT / args.originals_dir

    try:
        return clean(args)
    except Exception as error:
        if args.notify and not args.dry_run:
            notify("Morphe: cleanup failed", f"{type(error).__name__}: {error}", "high")
        raise


def clean(args: argparse.Namespace) -> int:
    unpublished: list[str] = []
    if args.keep:
        stale = stale_keep_newest(args.dir, args.keep)
    else:
        published = published_assets()
        if not published:
            print("No published APKs found on the releases; refusing to delete anything.",
                  file=sys.stderr)
            return 1
        stale, unpublished = stale_unpublished(args.dir, published)
    if args.originals:
        doomed = set(stale)
        in_use = {
            (m["app"], m["arch"], m["version"])
            for build, paths in builds(args.dir).items()
            if not doomed.issuperset(paths) and (m := ASSET.match(build))
        }
        stale += stale_originals(args.originals_dir, args.originals, in_use)

    total = 0
    apks = originals = 0
    for path in stale:
        total += path.stat().st_size
        apks += path.name.endswith(".apk") and path.parent == args.dir
        originals += path.parent == args.originals_dir
        print(f"{'Would delete' if args.dry_run else 'Deleting'} {path}")
        if not args.dry_run:
            path.unlink()
    if unpublished:
        print(f"Left alone (no release yet): {', '.join(unpublished)}")
    summary = f"{len(stale)} file(s), {total / 1048576:.0f} MB {'would be ' if args.dry_run else ''}deleted."
    print(summary)

    if args.notify and not args.dry_run:
        free = shutil.disk_usage(args.dir).free
        body = "\n".join([
            f"Removed {apks} patched build(s) and {originals} original(s): {total / 1073741824:.1f} GB freed.",
            f"patched/: {len(list(args.dir.glob('*.apk')))} build(s), {size_of(args.dir) / 1073741824:.1f} GB",
            f"original/: {size_of(args.originals_dir) / 1073741824:.1f} GB",
            f"Disk free: {free / 1073741824:.0f} GB",
        ])
        title = f"Morphe: cleanup freed {total / 1073741824:.1f} GB" if stale else "Morphe: cleanup, nothing to remove"
        notify(title, body, "default" if stale else "min")
    return 0


if __name__ == "__main__":
    sys.exit(main())
