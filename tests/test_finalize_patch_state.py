import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class FinalizePatchStateTests(unittest.TestCase):
    def test_advances_only_successful_changed_apps(self) -> None:
        old_gmail = {"source": "bearinmindcat", "config_sha256": "c1", "patch_sha256": "p1", "bundles_sha256": "b1"}
        old_maps = {"source": "bearinmindcat", "config_sha256": "c2", "patch_sha256": "p2", "bundles_sha256": "b1"}
        new_gmail = {"source": "bearinmindcat", "config_sha256": "c1", "patch_sha256": "p1-new", "bundles_sha256": "b2"}
        new_maps = {"source": "bearinmindcat", "config_sha256": "c2", "patch_sha256": "p2-new", "bundles_sha256": "b2"}
        with tempfile.TemporaryDirectory() as directory:
            previous = Path(directory) / "previous.json"
            candidate = Path(directory) / "candidate.json"
            results = Path(directory) / "results.json"
            previous.write_text(json.dumps({"sources": {}, "apps": {"gmail": old_gmail, "maps": old_maps}}))
            candidate.write_text(json.dumps({
                "sources": {"bearinmindcat": {}},
                "apps": {"gmail": new_gmail, "maps": new_maps},
                "apps_to_build": ["gmail", "maps"],
                "baseline_apps": {"gmail": old_gmail, "maps": old_maps},
            }))
            results.write_text(json.dumps({"successful_apps": ["gmail"]}))
            subprocess.run([
                sys.executable, str(ROOT / "scripts" / "finalize_patch_state.py"),
                "--previous", str(previous), "--candidate", str(candidate), "--results", str(results),
            ], check=True, capture_output=True, text=True)
            final = json.loads(candidate.read_text())
            self.assertEqual(final["apps"]["gmail"], new_gmail)
            self.assertEqual(final["apps"]["maps"], old_maps)
            self.assertEqual(final["apps_to_build"], ["gmail", "maps"])


if __name__ == "__main__":
    unittest.main()
