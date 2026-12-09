"""Exercise host-reported observations through the real CLI with disposable metadata."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "workflow.py"
LEDGER = "Skipped / Not Checked / Known Risks"


class CompanionWorkflowTests(unittest.TestCase):
    def setUp(self):
        fixture = TemporaryDirectory()
        self.addCleanup(fixture.cleanup)
        self.root = Path(fixture.name)
        self.env = dict(os.environ, HAWKINS_SKILLS_DIR=fixture.name, HOME=fixture.name, USERPROFILE=fixture.name)
        (self.root / "page.html").write_text("<button>Save</button>", encoding="utf-8")

    def run_cli(self, *args, code=0):
        proc = subprocess.run([sys.executable, str(SCRIPT), "test", *args], cwd=self.root,
                              env=self.env, capture_output=True, text=True, timeout=20)
        self.assertEqual(proc.returncode, code, (proc.stdout, proc.stderr))
        return json.loads(proc.stdout)

    def begin(self, *markers, work=True, reviews=()):
        for name in markers:
            marker = self.root / name / "SKILL.md"
            marker.parent.mkdir()
            body = "\n| `audit [target]` | Evaluate | Technical checks |\n" if name == "impeccable" else ""
            marker.write_text(f"---\nname: {name}\n---\n{body}", encoding="utf-8")
        self.run_cli("start", "--goal", "Improve save button")
        self.run_cli("advance", "Discover", "Read the page")
        return self.run_cli("advance", "Plan", "Check the page", "--boundary", "filesystem",
                            *(("--work", "ui") if work else ()),
                            *(arg for source in reviews for arg in ("--review", source)))

    def check_page(self):
        return self.run_cli("check", "--file", "page.html", "--boundary", "filesystem", "--",
                            sys.executable, "-c", "from pathlib import Path; assert 'Save' in Path('page.html').read_text()")

    def test_detected_companions_gate_review_and_preserve_outstanding_items_across_retry(self):
        (self.root / "DESIGN.md").write_text("Responsive buttons")
        state = self.begin("impeccable", "ponytail-review", "ponytail-debt",
                           reviews=("ui", "review", "debt"))
        self.assertIn("DESIGN.md", str(state["guidance"]))
        self.assertIn("shared rule 1", str(state["guidance"]))
        self.run_cli("advance", "Execute", "Updated button")
        self.check_page()
        self.run_cli("companion", "ui", "reviewed", "Host hook found missing focus", "--open", "missing focus")
        blocked = self.run_cli("advance", "Verify", "Unchecked finding", code=1)
        self.assertIn("Resolve blocking ui", blocked["blocked"]["reason"])
        self.run_cli("retry", "Inspected focus handling")
        self.check_page()
        state = self.run_cli("companion", "ui", "unavailable", "Host offline")
        self.assertEqual(state["evidence"][-1]["outstanding"], ["missing focus"])
        self.run_cli("companion", "ui", "reviewed", "Captured focus ring", "--resolved", "missing focus")
        state = self.run_cli("advance", "Verify", "Checked page and hook")
        self.assertIn("/ponytail-review", str(state["guidance"]))
        self.assertIn("/ponytail-debt", str(state["guidance"]))
        self.run_cli("companion", "review", "reviewed", "Reviewed flow", "--open", "double submit")
        self.run_cli("companion", "debt", "reviewed", "Read shortcut markers", "--deferred", "page.html:1 follow-up")
        blocked = self.run_cli("advance", "Review", "Inspected diff", code=1)
        self.assertIn("Resolve blocking review", blocked["blocked"]["reason"])
        self.run_cli("retry", "Investigated the report")
        self.run_cli("companion", "review", "reviewed", "Confirmed duplicate guard", "--resolved", "double submit")
        self.run_cli("advance", "Review", "Reviewed flow")
        self.run_cli("advance", "Handoff", "Report attached")
        state = self.run_cli("status")
        self.assertIn("Deferred debt: page.html:1 follow-up", state[LEDGER])
        self.assertEqual(state["phase"], "Complete")
        self.assertIn("Captured focus ring", str(state["evidence"]))

    def test_metadata_without_host_execution_qualifies_completion(self):
        state = self.begin("impeccable", reviews=("ui",))
        self.assertIn("/impeccable init", str(state["guidance"]))
        self.run_cli("advance", "Execute", "Read page")
        self.check_page()
        blocked = self.run_cli("advance", "Verify", "No hook result", code=1)
        self.assertIn("Record a companion ui", blocked["blocked"]["reason"])
        self.run_cli("retry", "Confirmed hook unavailable")
        self.check_page()
        self.run_cli("companion", "ui", "unavailable", "Host did not deliver a hook")
        self.run_cli("advance", "Verify", "File checked")
        self.run_cli("advance", "Review", "Manual review")
        state = self.run_cli("advance", "Handoff", "Qualified report")
        self.assertIn("Host did not deliver a hook", str(state[LEDGER]))
        self.assertNotIn("debt metadata", str(state[LEDGER]))

    def test_verified_ui_file_activates_fallback_without_explicit_scope(self):
        state = self.begin(work=False)
        self.assertFalse(state["guidance"])
        self.run_cli("advance", "Execute", "Inspected page")
        state = self.check_page()
        self.assertIn("keyboard", str(state["guidance"]))
        self.run_cli("advance", "Verify", "File checked")
        self.run_cli("advance", "Review", "Read changes")
        state = self.run_cli("advance", "Handoff", "Manual checks")
        self.assertFalse(state[LEDGER])

    def test_installed_metadata_does_not_select_reports(self):
        self.begin("impeccable", "ponytail-review", "ponytail-debt")
        self.run_cli("advance", "Execute", "Inspected page")
        self.check_page()
        self.run_cli("advance", "Verify", "File checked")
        self.run_cli("advance", "Review", "Self-reviewed flow and callers")
        state = self.run_cli("advance", "Handoff", "Relevant checks complete")
        self.assertEqual(state["phase"], "Complete")
        self.assertFalse(state[LEDGER])
        self.assertFalse(any(record.get("source") for record in state["evidence"]))

    def test_selected_unavailable_debt_reports_gap_without_unrelated_ui_gap(self):
        self.begin(reviews=("debt",))
        self.run_cli("advance", "Execute", "Read markers")
        self.check_page()
        self.run_cli("advance", "Verify", "Checked page")
        self.run_cli("companion", "debt", "unavailable", "Inventory tool absent; inspected markers directly")
        self.run_cli("advance", "Review", "Built-in inventory")
        state = self.run_cli("advance", "Handoff", "Qualified inventory")
        self.assertIn("Inventory tool absent", str(state[LEDGER]))
        self.assertNotIn("ui metadata", str(state[LEDGER]))

    def test_selected_review_requires_report_against_current_inputs(self):
        self.begin("ponytail-review", reviews=("review",))
        self.run_cli("advance", "Execute", "Read page")
        self.check_page()
        self.run_cli("advance", "Verify", "Checked file")
        self.run_cli("companion", "review", "reviewed", "Self-review of initial inputs")
        self.run_cli("reverify")
        (self.root / "page.html").write_text("<button>Save changes</button>", encoding="utf-8")
        self.check_page()
        self.run_cli("advance", "Verify", "Checked new inputs")
        state = self.run_cli("advance", "Review", "Old report", code=1)
        self.assertIn("Record a companion review", state["blocked"]["reason"])
        self.run_cli("retry", "Inspected current inputs")
        self.run_cli("companion", "review", "reviewed", "Self-reviewed new inputs")
        self.run_cli("advance", "Review", "Current report")
