import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from core.capabilities import probe


class CapabilityTests(unittest.TestCase):
    def test_host_specific_markers_and_single_notice(self):
        with TemporaryDirectory() as tmp, patch.dict(os.environ, {}, clear=True):
            root = Path(tmp)
            with patch.object(Path, "home", return_value=root / "user"):
                for name, actual in (("impeccable", "impeccable"), ("ponytail", "unrelated")):
                    marker = root / ".claude/skills" / name / "SKILL.md"
                    marker.parent.mkdir(parents=True)
                    marker.write_text(f"---\nname: {actual}\n---\nfixture", encoding="utf-8")
                report = probe(root, "claude")
                self.assertEqual(report["capabilities"], {"impeccable": "available", "ponytail": "unavailable"})
                self.assertEqual(len(report["notices"]), 1)
                self.assertEqual(set(probe(root, "codex")["capabilities"].values()), {"unavailable"})
                self.assertEqual(set(probe(root, "mcp")["capabilities"].values()), {"unknown"})

    def test_unreadable_is_unknown_and_safe(self):
        with patch.object(Path, "stat", side_effect=PermissionError("private diagnostic")):
            result = probe(Path("."), "claude")
        self.assertEqual(set(result["capabilities"].values()), {"unknown"})
        self.assertEqual(len(result["notices"]), 1)
        self.assertNotIn("private diagnostic", str(result))
