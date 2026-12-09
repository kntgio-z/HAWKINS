import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from core.capabilities import probe, task_reviews, guidance
from workflow import check_reviews, review_gaps


class CapabilityTests(unittest.TestCase):
    def state(self, availability):
        return dict(phase="Review", work=["code"], reviews=[], boundaries=[], evidence=[],
                    previous_evidence=[], registry={"capabilities": {"impeccable": availability,
                    "ponytail": availability}, "tools": {"ponytail-review": availability,
                    "ponytail-debt": availability}})

    def test_metadata_does_not_change_selection_and_debt_is_request_driven(self):
        for availability in ("available", "unavailable", "unknown"):
            with self.subTest(availability=availability):
                state = self.state(availability)
                self.assertEqual(task_reviews(state), {})
                self.assertNotIn("/ponytail-debt", str(guidance(state, Path("."))))
                state["reviews"] = ["review"]
                self.assertEqual(task_reviews(state), {"review": availability})
                state["reviews"].append("debt")
                self.assertEqual(task_reviews(state), {"debt": availability, "review": availability})

    def test_blocker_survives_deselection_missing_metadata_and_reverification(self):
        state = self.state("unavailable")
        state["previous_evidence"] = [dict(source="ui", outstanding=["missing focus"])]
        self.assertEqual(task_reviews(state), {"ui": "unavailable"})
        for phase in ("Verify", "Handoff"):
            with self.assertRaisesRegex(ValueError, "Resolve blocking ui"):
                check_reviews(state, phase)

    def test_actual_report_takes_precedence_over_missing_metadata(self):
        state = self.state("unknown")
        state["reviews"] = ["review"]
        state["evidence"] = [dict(kind="observation", source="review", status="reviewed",
                                  outstanding=[], deferred=[], revisions=[])]
        self.assertEqual(list(review_gaps(state)), [])
        check_reviews(state, "Review")
        state["evidence"][-1].update(status="unavailable", summary="Host command disabled")
        self.assertEqual(list(review_gaps(state)), ["Companion review unavailable: Host command disabled"])
        state["evidence"][-1]["revisions"] = ["old inputs"]
        with self.assertRaisesRegex(ValueError, "current verified inputs"):
            check_reviews(state, "Review")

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
