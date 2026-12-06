"""Exercise the published benchmark CLI with disposable synthetic scoring records."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPT = Path(__file__).resolve().with_name("benchmark.py")


class ProtocolTests(unittest.TestCase):
    def test_prepared_slots_and_scoring(self):
        with TemporaryDirectory() as temp:
            root = Path(temp) / "runs"
            subprocess.run([sys.executable, str(SCRIPT), "prepare", str(root)], check=True)
            records = root / "records"

            def score():
                return json.loads(subprocess.check_output(
                    [sys.executable, str(SCRIPT), "score", str(records)]))

            empty = score()
            self.assertFalse(empty["recorded_controls_match"])
            for arm in empty["arms"].values():
                self.assertEqual(arm["runs"], 0)
                self.assertIsNone(arm["metrics"]["loc"]["median"])

            paths = sorted(records.glob("*/run.json"))
            self.assertEqual(len(paths), 9)
            for record in paths:
                run = json.loads(record.read_text(encoding="utf-8"))
                workspace = root / record.parent.name
                self.assertEqual(hashlib.sha256((workspace / "CONTRACT.md").read_bytes()).hexdigest(),
                                 run["controls"]["prompt_sha256"])
                tree = subprocess.check_output(["git", "-C", str(workspace), "rev-parse", "HEAD^{tree}"])
                self.assertEqual(tree.decode().strip(), run["controls"]["fixture_tree"])
                for key, value in run["controls"].items():
                    if value is None:
                        run["controls"][key] = "synthetic"
                run["condition_evidence"] = "sample.txt"
                run["claims"] = [{"text": "supported example", "verified": True, "evidence": "sample.txt"},
                                 {"text": "unsupported example", "verified": False}]
                run["measurements"]["loc"] = run["repeat"] * 2
                run["measurement_evidence"]["loc"] = "sample.txt"
                (record.parent / "sample.txt").write_text("Synthetic scoring input only.")
                record.write_text(json.dumps(run), encoding="utf-8")

            complete = score()
            self.assertTrue(complete["recorded_controls_match"])
            for arm in complete["arms"].values():
                self.assertEqual(arm["runs"], 3)
                self.assertEqual(arm["metrics"]["claims_pct"]["median"], 50)
                self.assertEqual(arm["metrics"]["loc"], {"observed": 3, "median": 4, "range": [2, 6]})
                self.assertEqual(arm["metrics"]["minutes"]["observed"], 0)

            run["controls"]["temperature"] = None
            record.write_text(json.dumps(run), encoding="utf-8")
            self.assertFalse(score()["recorded_controls_match"])


if __name__ == "__main__":
    unittest.main()
