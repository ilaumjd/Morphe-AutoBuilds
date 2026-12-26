import json
import logging
import re
import os
import zipfile
from datetime import datetime, timezone
from sys import exit
from pathlib import Path
from os import getenv
import subprocess
import sys
from src import (
    utils,
    downloader
)
from src import patchlog
from src.paths import patched_apk
from src import manifest
from src import notify

KEYSTORE = {
    "path": getenv("KEYSTORE_PATH", "keystore/public.jks"),
    "password": getenv("KEYSTORE_PASSWORD", "public"),
    "alias": getenv("KEYSTORE_ALIAS", "public"),
}
BUILD_DATE = getenv("BUILD_DATE") or datetime.now(timezone.utc).strftime("%Y%m%d")

def _should_retry_with_older_version(output: str | None) -> bool:
    """Detect common patterns that indicate the chosen app version is not
    actually compatible with the selected patches (fingerprint mismatch, etc.)."""
    if not output:
        return False
    t = output.lower()
    return (
        "failed to match the fingerprint" in t
        or "patch.patchexception" in t
        or ("fingerprint" in t and "failed" in t)
        or "patching aborted" in t
    )

def load_patch_rules(app_name: str, source: str) -> list[str]:
    """Translate patches/<app>-<source>.txt into Morphe CLI arguments.

    ``- Patch name`` disables a patch. ``+ Patch name {key=value, ...}``
    enables a patch and sets its options.
    """
    args: list[str] = []
    # An options JSON (patches/<app>-<source>.options.json, git-ignored) sets patch options such
    # as API credentials that can't go in the plain rules file.
    options_path = Path("patches") / f"{app_name}-{source}.options.json"
    if options_path.exists():
        args.append(f"--options-file={options_path}")
        args.append("--options-update")
    patches_path = Path("patches") / f"{app_name}-{source}.txt"
    if not patches_path.exists():
        return args

    for line in patches_path.read_text().splitlines():
        line = line.strip()
        if line.startswith('-'):
            args.extend(["-d", line[1:].strip()])
        elif line.startswith('+'):
            name_opts = line[1:].strip()
            opts: list[str] = []
            if "{" in name_opts and name_opts.endswith("}"):
                name_part, opts_part = name_opts.split("{", 1)
                name_opts = name_part.strip()
                for opt in opts_part.rstrip("}").split(","):
                    opt = opt.strip()
                    if opt:
                        opts.append(f"-O{opt}")
            args.extend(["-e", name_opts, *opts])
    return args

def patch_rule_lines(app_name: str, source: str) -> list[str]:
    """The custom "+ enable" / "- disable" lines from patches/<app>-<source>.txt, for the report."""
    path = Path("patches") / f"{app_name}-{source}.txt"
    if not path.exists():
        return []
    return [line.strip() for line in path.read_text().splitlines() if line.strip().startswith(("+", "-"))]


# Every patch bundle of a source, primary first. A source with several bundles (e.g. a bundle
# plus a clone patch from another bundle) patches with all of them in one CLI run.
SOURCE_BUNDLES: dict[str, list[Path]] = {}

def find_tools(download_files: list[Path]) -> tuple[Path | None, Path | None]:
    """Pick the Morphe CLI jar and patch bundle from the downloaded files."""
    cli = utils.find_file(download_files, ".jar", contains="morphe")
    patches = utils.find_file(download_files, ".mpp")
    return cli, patches

def normalize_input(input_apk: Path) -> Path:
    """Turn a downloaded .apk/.apkm/.xapk/.apks into a single .apk file."""
    if input_apk.suffix == ".apk":
        return input_apk

    # Split bundles contain the base and config splits as nested .apk files.
    is_bundle = False
    try:
        if zipfile.is_zipfile(input_apk):
            with zipfile.ZipFile(input_apk, "r") as z:
                is_bundle = (
                    any(n.endswith(".apk") for n in z.namelist())
                    or input_apk.suffix.lower() in [".apkm", ".xapk", ".apks", ".zip"]
                )
    except Exception as e:
        logging.debug(f"Zip inspection failed for {input_apk}: {e}")

    target_apk = input_apk.with_suffix(".apk")
    target_apk.unlink(missing_ok=True)

    if is_bundle:
        logging.info(f"Input file is a bundle ({input_apk.name}), using APKEditor to merge")
        apk_editor = downloader.download_apkeditor()
        try:
            utils.run_process([
                "java", "-jar", str(apk_editor), "m",
                "-f",
                "-i", str(input_apk),
                "-o", str(target_apk)
            ], silent=True)
            input_apk.unlink(missing_ok=True)
            input_apk = target_apk
        except Exception as e:
            logging.warning(f"APKEditor merge failed ({e}); trying file as a standalone APK")
            os.replace(input_apk, target_apk)
            input_apk = target_apk
    else:
        logging.info(f"Normalizing standalone APK filename to {target_apk.name}")
        os.replace(input_apk, target_apk)
        input_apk = target_apk

    # Remove build numbers like (1575420) and -1575420_. Only strip 6+ digit
    # tokens so legitimate short version segments (e.g. "app-2_0") survive.
    clean_name = re.sub(r'\(\d+\)', '', input_apk.name)
    clean_name = re.sub(r'-\d{6,}_', '_', clean_name)
    if clean_name != input_apk.name:
        clean_apk = input_apk.with_name(clean_name)
        clean_apk.unlink(missing_ok=True)
        os.replace(input_apk, clean_apk)
        input_apk = clean_apk

    logging.info(f"Normalized APK file: {input_apk}")
    return input_apk

def strip_native_libs(input_apk: Path, arch: str) -> None:
    """Drop native libraries the target architecture doesn't need."""
    patterns = ["lib/x86/*", "lib/x86_64/*"]
    if arch == "arm64-v8a":
        patterns.append("lib/armeabi-v7a/*")
    elif arch == "armeabi-v7a":
        patterns.append("lib/arm64-v8a/*")
    logging.info(f"Stripping native libraries for {arch}...")
    utils.strip_zip_entries(input_apk, patterns)

def sign_apk(unsigned_apk: Path, signed_apk: Path) -> None:
    apksigner = utils.find_apksigner()
    if not apksigner:
        raise RuntimeError("apksigner not found")

    utils.run_process([
        str(apksigner), "sign",
        "--ks", KEYSTORE["path"],
        "--ks-pass", f"pass:{KEYSTORE['password']}",
        "--key-pass", f"pass:{KEYSTORE['password']}",
        "--ks-key-alias", KEYSTORE["alias"],
        "--in", str(unsigned_apk), "--out", str(signed_apk)
    ])

def download_apk(
    app_name: str, cli: Path, patches: Path, arch: str,
    cached_only: bool = False, universal_fallback: bool = False,
):
    """Return a usable original APK, optionally using the local cache only.

    ``universal_fallback`` marks the universal retry after an ARM64 attempt
    failed: it requests a universal variant rather than the arch in the app
    config. An entry that is explicitly universal leaves it False.
    """
    for platform in downloader.platforms_for(app_name):
        apk_path, ver, cands = downloader.download_platform(
            app_name, platform, str(cli), str(patches), arch,
            cached_only=cached_only, universal_fallback=universal_fallback,
        )
        if not apk_path:
            continue
        # A corrupt download must never reach the patcher: repair it, and if
        # it is still unusable, discard it and try the next store.
        apk_path = utils.ensure_usable_apk(apk_path, app_name, ver or "")
        if apk_path is None:
            logging.warning(f"Discarding unusable download from {platform}; trying next store")
            continue
        return apk_path, ver, cands, platform
    return None, None, [], None

def download_original(
    app_name: str, cli: Path, patches: Path, arch: str, universal_fallback: bool = False,
) -> bool:
    """Fetch and validate an original APK, leaving its persistent cache intact."""
    input_apk, version, _, _ = download_apk(
        app_name, cli, patches, arch, universal_fallback=universal_fallback
    )
    if input_apk is None or not version:
        return False
    input_apk.unlink(missing_ok=True)
    logging.info(f"✅ Original APK cached: {app_name} v{version} ({arch})")
    return True



def release_suffix_enabled(app_name: str, source: str) -> bool:
    """True when the app's patch-config entry sets "release_suffix": the built version is
    <app version>-p<bundle version>, and the APK's own versionName is rewritten to match."""
    cfg = json.loads((Path("patch-config.json")).read_text())
    return any(
        e.get("app_name") == app_name and e.get("source") == source and e.get("release_suffix")
        for e in cfg["patch_list"]
    )

def release_label(app_name: str, source: str) -> str:
    """Optional "release_label" from the app's patch-config entry, appended to the version."""
    cfg = json.loads((Path("patch-config.json")).read_text())
    for e in cfg["patch_list"]:
        if e.get("app_name") == app_name and e.get("source") == source:
            return e.get("release_label", "")
    return ""

def bundle_version(patches: Path) -> str:
    match = re.search(r"-(\d[\w.]*)\.mpp$", Path(patches).name)
    if not match:
        raise RuntimeError(f"cannot read the bundle version from {Path(patches).name}")
    return match.group(1)

def run_build(
    app_name: str, source: str, arch: str, cli: Path, patches: Path, name: str,
    cached_only: bool = False, universal_fallback: bool = False,
) -> str | None:
    """Patch and sign one app. The patch stage can be restricted to cached originals."""
    input_apk, version, candidates, platform = download_apk(
        app_name, cli, patches, arch,
        cached_only=cached_only, universal_fallback=universal_fallback,
    )
    if input_apk is None or not version:
        location = "cache" if cached_only else "stores"
        logging.error(f"❌ Failed to obtain APK for {app_name} from {location}")
        return None

    # Try the downloaded version first, then older compatible versions from
    # the patch set, so one overstated compatibility entry can't break the build.
    versions_to_try: list[str] = [version]
    if candidates and version in candidates:
        versions_to_try += [v for v in candidates if v != version]

    patch_args = load_patch_rules(app_name, source)

    for attempt_idx, ver in enumerate(versions_to_try):
        if attempt_idx > 0:
            logging.warning(
                f"Retrying {app_name}/{source}/{arch} with older version {ver} due to patch failure..."
            )
            input_apk, _, _ = downloader.download_platform(
                app_name, platform, str(cli), str(patches), arch,
                override_version=ver, cached_only=cached_only,
                universal_fallback=universal_fallback,
            )
            if input_apk is None:
                continue
            input_apk = utils.ensure_usable_apk(input_apk, app_name, ver)
            if input_apk is None:
                logging.warning(f"Re-downloaded APK for {ver} is unusable; trying next version")
                continue
            version = ver

        input_apk = normalize_input(input_apk)
        strip_native_libs(input_apk, arch)

        # Safety net: bundle merging / lib stripping can corrupt the file.
        logging.info("Checking APK integrity...")
        input_apk = utils.ensure_usable_apk(input_apk, app_name, version)
        if input_apk is None:
            logging.error(f"APK for {app_name} v{version} is corrupt and could not be repaired; trying next version")
            continue

        output_apk = Path(f"{app_name}-{arch}-patch-v{version}.apk")

        try:
            bundles = SOURCE_BUNDLES.get(source, [patches])
            if len(bundles) > 1:
                # Each bundle gets the same rules; the CLI applies the names it knows and skips the rest.
                groups = [arg for b in bundles for arg in ("-p", str(b), *patch_args)]
                patch_cmd = ["patch", *groups, "--out", str(output_apk), str(input_apk)]
            else:
                patch_cmd = ["patch", "--patches", str(patches), "--out", str(output_apk), str(input_apk), *patch_args]
            patch_output = utils.run_process(["java", "-jar", str(cli), *patch_cmd], capture=True)
        except subprocess.CalledProcessError as e:
            # Remove temp files; we'll re-download if retrying.
            input_apk.unlink(missing_ok=True)
            output_apk.unlink(missing_ok=True)

            if attempt_idx < len(versions_to_try) - 1 and _should_retry_with_older_version(e.output):
                continue
            raise

        input_apk.unlink(missing_ok=True)

        release_version = version
        if release_suffix_enabled(app_name, source):
            release_version = f"{version}-p{bundle_version(patches)}"
            label = release_label(app_name, source)
            if label:
                # Two builds of one app version need different names (e.g. with and without a patch).
                release_version = f"{release_version}-{label}"
        signed_apk = patched_apk(app_name, arch, name, release_version, BUILD_DATE)
        signed_apk.parent.mkdir(parents=True, exist_ok=True)
        sign_input = output_apk
        if release_version != version:
            sign_input = output_apk.with_name(output_apk.stem + "-named.apk")
            manifest.set_version_name(output_apk, sign_input, release_version)
        sign_apk(sign_input, signed_apk)
        if sign_input != output_apk:
            logging.info(f"named before signing: misaligned={manifest._misaligned(sign_input) or 'none'}")
            sign_input.unlink(missing_ok=True)
        bad_align = manifest._misaligned(signed_apk)
        if bad_align:
            signed_apk.unlink(missing_ok=True)
            raise RuntimeError(f"native libraries misaligned after signing: {sorted(bad_align)[:3]}")
        output_apk.unlink(missing_ok=True)

        # Keep a record of what was applied and what was left off, to review later.
        report = patchlog.parse(patch_output, patch_rule_lines(app_name, source))
        report["aligned"] = True  # the check above failed the build otherwise
        print(f"✅ aligned: {signed_apk.name}")
        if report.get("package"):
            patchlog.enrich(report, patchlog.describe(cli, patches, report["package"]), Path(patches).name, Path(cli).name)
        patchlog.save(signed_apk, report)
        print(f"📋 Patches for {signed_apk.name}: {patchlog.summary(report)}")
        if not report.get("applied"):
            # A build with no patches applied is not a usable Morphe build; never publish it.
            signed_apk.unlink(missing_ok=True)
            raise RuntimeError(f"no patches applied to {signed_apk.name}; not publishing it")
        print(f"✅ APK built: {signed_apk.name}")
        return str(signed_apk)

    # Every candidate version failed.
    return None

def load_entries() -> list[dict]:
    """Return the build entries, optionally filtered by APP_NAME/SOURCE/ARCH."""
    with open("patch-config.json") as f:
        entries = json.load(f)["patch_list"]

    app_name, source, arch = getenv("APP_NAME"), getenv("SOURCE"), getenv("ARCH")
    if app_name:
        entries = [e for e in entries if e["app_name"] == app_name]
        if not entries:
            # Allow ad-hoc local builds of apps that aren't in the config yet.
            entries = [{"app_name": app_name, "source": source}]
    if source:
        entries = [e for e in entries if e["source"] == source]
    configured_sources = {
        item for item in getenv("SOURCES_TO_BUILD", "").split(",") if item
    }
    if configured_sources:
        entries = [entry for entry in entries if entry["source"] in configured_sources]
    configured_apps = {
        item for item in getenv("APPS_TO_BUILD", "").split(",") if item
    }
    if configured_apps:
        entries = [entry for entry in entries if entry["app_name"] in configured_apps]
    if arch:
        entries = [{**e, "arches": [arch]} for e in entries]
    return entries

def main(stage: str = "all"):
    if stage not in {"all", "download", "patch"}:
        logging.error("Usage: python -m src [download|patch]")
        exit(2)
    entries = load_entries()
    if not entries or any(not e.get("source") for e in entries):
        logging.error("No matching entries in patch-config.json (set SOURCE for ad-hoc builds)")
        exit(1)

    tools: dict[str, tuple[Path, Path, str]] = {}
    built, failed = [], []
    source_results: dict[str, list[bool]] = {}
    app_results: dict[str, list[bool]] = {}

    for entry in entries:
        app_name, source = entry["app_name"], entry["source"]
        for arch in entry.get("arches") or ["universal"]:
            label = f"{app_name}/{source}/{arch}"
            action = "Downloading" if stage == "download" else "Patching"
            logging.info(f"🔨 {action} {label}...")
            try:
                if source not in tools:
                    download_files, name = downloader.download_required(source)
                    cli, patches = find_tools(download_files)
                    if not cli or not patches:
                        raise RuntimeError(
                            f"Morphe CLI or patches missing for {source}: {[f.name for f in download_files]}"
                        )
                    logging.info(f"✅ Using CLI: {cli.name}")
                    logging.info(f"✅ Using patches: {patches.name}")
                    SOURCE_BUNDLES[source] = [f for f in download_files if f.suffix == ".mpp"]
                    tools[source] = (cli, patches, name)

                # An app can pin its own CLI version ("cli" in patch-config.json).
                pinned_tool = tools[source]
                if entry.get("cli"):
                    pinned_tool = (downloader.pinned_cli(entry["cli"]), tools[source][1], tools[source][2])
                    logging.info(f"Using pinned CLI {entry['cli']} for {label}")

                if stage == "download":
                    apk_path = download_original(app_name, *pinned_tool[:2], arch)
                else:
                    apk_path = run_build(
                        app_name, source, arch, *pinned_tool, cached_only=stage == "patch"
                    )
            except Exception as e:
                logging.error(f"❌ {label} failed: {e}")
                apk_path = None
                notify.alert(
                    f"Morphe: {app_name} needs a new APK",
                    f"{label} failed at the {action.lower()} stage:\n{e}",
                )

            if not apk_path and arch == "arm64-v8a":
                fallback_label = f"{app_name}/{source}/universal"
                logging.warning(f"ARM64 {action.lower()} unavailable; retrying {fallback_label}...")
                try:
                    if stage == "download":
                        apk_path = download_original(
                            app_name, *pinned_tool[:2], "universal", universal_fallback=True
                        )
                    else:
                        apk_path = run_build(
                            app_name, source, "universal", *pinned_tool,
                            cached_only=stage == "patch", universal_fallback=True,
                        )
                except Exception as e:
                    logging.error(f"❌ {fallback_label} failed: {e}")
                    notify.alert(
                        f"Morphe: {app_name} needs a new APK",
                        f"{fallback_label} failed at the {action.lower()} stage:\n{e}",
                    )

            source_results.setdefault(source, []).append(bool(apk_path))
            app_results.setdefault(app_name, []).append(bool(apk_path))
            result = label if stage == "download" else apk_path
            (built if apk_path else failed).append(result or label)

    successful_sources = [
        source for source, results in source_results.items() if all(results)
    ]
    successful_apps = [
        app for app, results in app_results.items() if all(results)
    ]
    Path(getenv("BUILD_RESULTS_PATH", "build-results.json")).write_text(
        json.dumps(
            {
                "built": built,
                "failed": failed,
                "successful_sources": successful_sources,
                "successful_apps": successful_apps,
            },
            indent=2,
        )
        + "\n"
    )

    noun = "original APK(s)" if stage == "download" else "APK(s)"
    print(f"\n🎯 Completed {len(built)} {noun}:")
    for result in built:
        print(f"  📱 {result}")
    if failed:
        print(f"❌ Failed: {', '.join(failed)}")
        exit(1)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) == 2 else "all")
