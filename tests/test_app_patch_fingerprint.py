import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from scripts.app_patch_fingerprint import bundle_app_digest


class AppPatchFingerprintTests(unittest.TestCase):
    def _bundle(self, path: Path, gmail: bytes, maps: bytes, shared: bytes, core: bytes) -> None:
        with ZipFile(path, "w") as archive:
            archive.writestr("extensions/gmail.mpe", gmail)
            archive.writestr("extensions/maps.mpe", maps)
            archive.writestr("org/ungoogled/patches/gmail/GmailPatch.class", gmail)
            archive.writestr("org/ungoogled/patches/maps/MapsPatch.class", maps)
            archive.writestr("extensions/extension.mpe", shared)
            # The umbrella dex can change when unrelated modules are rebuilt.
            archive.writestr("classes.dex", core)

    def test_only_changed_app_payload_invalidates_that_app(self) -> None:
        entries = [
            {"app_name": "gmail", "package": "org.ungoogled.android.gm.microg"},
            {"app_name": "maps", "package": "org.ungoogled.android.apps.maps"},
        ]
        with tempfile.TemporaryDirectory() as directory:
            old, new = Path(directory) / "old.mpp", Path(directory) / "new.mpp"
            self._bundle(old, b"gmail-v1", b"maps-v1", b"shared-v1", b"core-v1")
            self._bundle(new, b"gmail-v2", b"maps-v1", b"shared-v1", b"core-v2")
            self.assertNotEqual(
                bundle_app_digest(old, "gmail", entries),
                bundle_app_digest(new, "gmail", entries),
            )
            self.assertEqual(
                bundle_app_digest(old, "maps", entries),
                bundle_app_digest(new, "maps", entries),
            )

    def test_shared_patch_payload_invalidates_both_apps(self) -> None:
        entries = [
            {"app_name": "gmail", "package": "org.ungoogled.android.gm.microg"},
            {"app_name": "maps", "package": "org.ungoogled.android.apps.maps"},
        ]
        with tempfile.TemporaryDirectory() as directory:
            old, new = Path(directory) / "old.mpp", Path(directory) / "new.mpp"
            self._bundle(old, b"gmail-v1", b"maps-v1", b"shared-v1", b"core-v1")
            self._bundle(new, b"gmail-v1", b"maps-v1", b"shared-v2", b"core-v1")
            for app in ("gmail", "maps"):
                self.assertNotEqual(
                    bundle_app_digest(old, app, entries),
                    bundle_app_digest(new, app, entries),
                )

    def test_fallback_ignores_bundle_version_metadata_only(self) -> None:
        entries = [{"app_name": "customapp"}]
        with tempfile.TemporaryDirectory() as directory:
            old, new = Path(directory) / "old.mpp", Path(directory) / "new.mpp"
            for path, version, timestamp in ((old, "1.0", "1"), (new, "1.1", "2")):
                with ZipFile(path, "w") as archive:
                    archive.writestr(
                        "META-INF/MANIFEST.MF",
                        f"Manifest-Version: 1.0\nVersion: {version}\nTimestamp: {timestamp}\nPatcher-Version: 2.0\n",
                    )
                    archive.writestr("patch-body.bin", b"same patch bytes")
            self.assertEqual(
                bundle_app_digest(old, "customapp", entries),
                bundle_app_digest(new, "customapp", entries),
            )

    def test_single_app_unrecognized_bundle_uses_full_hash(self) -> None:
        entries = [{"app_name": "customapp"}]
        with tempfile.TemporaryDirectory() as directory:
            old, new = Path(directory) / "old.mpp", Path(directory) / "new.mpp"
            with ZipFile(old, "w") as archive:
                archive.writestr("anything.bin", b"v1")
            with ZipFile(new, "w") as archive:
                archive.writestr("anything.bin", b"v2")
            self.assertNotEqual(
                bundle_app_digest(old, "customapp", entries),
                bundle_app_digest(new, "customapp", entries),
            )


if __name__ == "__main__":
    unittest.main()
