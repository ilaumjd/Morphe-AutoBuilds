"""App-scoped fingerprints for Morphe patch bundles."""
from __future__ import annotations

import hashlib
import json
import os
import re
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent.parent
GENERIC_PACKAGE_PARTS = {
    "com", "org", "net", "android", "app", "apps", "client", "mobile",
    "google", "ungoogled", "morphe", "patches",
}


def _token(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


def _app_aliases(app_name: str, entries: list[dict]) -> set[str]:
    """Names used for this app in package namespaces and patch module paths."""
    aliases = {_token(app_name)}
    for entry in entries:
        if entry["app_name"] != app_name:
            continue
        # patch-config's package can be a renamed output package; use store
        # package IDs for namespaces present in upstream patch bundles.
        packages = []
        for platform in ("apkmirror", "apkpure", "aptoide", "github"):
            path = ROOT / "apps" / platform / f"{app_name}.json"
            try:
                packages.append(json.loads(path.read_text()).get("package", ""))
            except (OSError, json.JSONDecodeError):
                pass
        for package in packages:
            parts = [_token(p) for p in package.split(".") if _token(p) and _token(p) not in GENERIC_PACKAGE_PARTS]
            aliases.update(p for p in parts if len(p) >= 4)
            # Some patch repositories join adjacent package components (e.g. server.auditor -> serverauditor).
            for start in range(len(parts)):
                joined = ""
                for part in parts[start:]:
                    joined += part
                    if len(joined) >= 5:
                        aliases.add(joined)
    aliases.discard("")
    return aliases


def _is_common(path: str) -> bool:
    parts = tuple(p.lower() for p in PurePosixPath(path).parts)
    if path == "extensions/extension.mpe":
        return True
    if "shared" in parts or "universal" in parts:
        return True
    if parts[:2] == ("app", "morphe") and len(parts) > 2 and parts[2] == "util":
        return True
    if parts and parts[0] == "util":
        return True
    # HXReborn ships app patches as separate MPEs with shared helper MPEs.
    if parts and parts[0] == "extensions" and PurePosixPath(path).stem.startswith("shared-"):
        return True
    return False


def _is_app_payload(path: str, aliases: set[str]) -> bool:
    parts = tuple(p.lower() for p in PurePosixPath(path).parts)
    for part in parts:
        stem = part.rsplit(".", 1)[0]
        token = _token(stem)
        if token in aliases:
            return True
    mpe_stem = PurePosixPath(path).stem.lower()
    if PurePosixPath(path).suffix.lower() == ".mpe" and any(
        mpe_stem.startswith(alias + "-") for alias in aliases
    ):
        return True
    return False


def _whole_bundle_digest(bundle_path: Path) -> str:
    if not zipfile.is_zipfile(bundle_path):
        return hashlib.sha256(bundle_path.read_bytes()).hexdigest()
    digest = hashlib.sha256()
    with zipfile.ZipFile(bundle_path) as archive:
        for name in sorted(n for n in archive.namelist() if not n.endswith("/")):
            data = archive.read(name)
            if name == "META-INF/MANIFEST.MF":
                # Ignore repack-only version/timestamp changes, but retain the
                # minimum patcher compatibility declaration.
                data = "\n".join(
                    line for line in data.decode("utf-8", "replace").splitlines()
                    if line.startswith("Patcher-Version:")
                ).encode()
            digest.update(name.encode("utf-8"))
            digest.update(b"\0")
            digest.update(hashlib.sha256(data).digest())
    return digest.hexdigest()


def bundle_app_digest(bundle_path: Path, app_name: str, entries: list[dict]) -> str:
    """Hash only this app's patch payload plus shared patch code.

    If a bundle has no recognizable app-scoped payload, conservatively hash the
    whole bundle. That fallback prevents missed rebuilds for unfamiliar formats.
    """
    if not zipfile.is_zipfile(bundle_path):
        return _whole_bundle_digest(bundle_path)

    aliases = _app_aliases(app_name, entries)
    configured = len({e["app_name"] for e in entries})
    try:
        with zipfile.ZipFile(bundle_path) as archive:
            files = [n for n in archive.namelist() if not n.endswith("/")]
            specific = [n for n in files if _is_app_payload(n, aliases)]
            common = [n for n in files if _is_common(n)]
            if not specific or configured == 1:
                return _whole_bundle_digest(bundle_path)
            selected = sorted(set(specific) | set(common))
            digest = hashlib.sha256()
            for name in selected:
                data = archive.read(name)
                digest.update(name.encode("utf-8"))
                digest.update(b"\0")
                digest.update(hashlib.sha256(data).digest())
            return digest.hexdigest()
    except (OSError, zipfile.BadZipFile, KeyError):
        return _whole_bundle_digest(bundle_path)


def _asset_cache_path(asset: dict, cache_dir: Path) -> Path:
    identity = "\0".join(
        str(asset.get(key, ""))
        for key in ("repository", "release_id", "id", "name", "size", "updated_at", "digest")
    )
    key = hashlib.sha256(identity.encode("utf-8")).hexdigest()
    name = Path(asset.get("name", "patches.mpp")).name
    return cache_dir / f"{key}-{name}"


def asset_path(asset: dict, cache_dir: Path | None = None, force_download: bool = False) -> Path | None:
    """Return a cached patch bundle, downloading the current asset when needed."""
    cache_dir = cache_dir or Path(os.getenv("PATCH_BUNDLE_CACHE", "/data/state/patch-bundles"))
    cached = _asset_cache_path(asset, cache_dir)
    expected = str(asset.get("digest") or "").removeprefix("sha256:").lower()
    if cached.is_file():
        if not expected or hashlib.sha256(cached.read_bytes()).hexdigest() == expected:
            return cached
        cached.unlink()

    local = ROOT / Path(asset.get("name", "")).name
    if not force_download and local.is_file():
        if not expected or hashlib.sha256(local.read_bytes()).hexdigest() == expected:
            return local

    url = asset.get("download_url")
    if not url:
        return None
    cache_dir.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": "Morphe-AutoBuilds/1.0"})
    token = os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN")
    if token and "github.com" in url:
        request.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            data = response.read()
        if expected and hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"SHA-256 mismatch for patch asset {asset.get('name')}")
        temporary = cached.with_suffix(cached.suffix + ".tmp")
        temporary.write_bytes(data)
        temporary.replace(cached)
        return cached
    except Exception:
        return None


def app_bundle_digest(
    bundles: list[dict], app_name: str, entries: list[dict], cache_dir: Path | None = None,
    force_download: bool = False,
) -> str | None:
    """Fingerprint all Morphe patch bundles configured for one source/app."""
    parts = []
    for bundle in bundles:
        assets = [a for a in bundle.get("assets", []) if a.get("name", "").endswith(".mpp")]
        for asset in assets:
            asset = {**asset, "repository": bundle.get("repository", ""), "release_id": bundle.get("release_id", "")}
            path = asset_path(asset, cache_dir, force_download=force_download)
            if path is None:
                return None
            parts.append((bundle.get("repository", ""), asset.get("name", ""), bundle_app_digest(path, app_name, entries)))
    if not parts:
        return hashlib.sha256(b"no-mpp-assets").hexdigest()
    return hashlib.sha256(json.dumps(sorted(parts), separators=(",", ":")).encode()).hexdigest()
