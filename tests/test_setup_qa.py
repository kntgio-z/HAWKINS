"""Tests for HAWKINS Q&A setup (`.hawkins.md`) and `/hawkins` skill distribution."""
from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.adapters import SKILL_ROOTS, render_targets
from core.capabilities import _LAYOUTS, _status
from core.setup_qa import inspect_project, render_hawkins_md, run_interactive_qa


class SetupQATests(unittest.TestCase):
    def test_saved_harness_choice_replaces_detected_workflow_default(self):
        with TemporaryDirectory() as tmp:
            answers = run_interactive_qa(Path(tmp), accept_defaults=True, preset={"targets": ["codex"]})
            self.assertFalse(answers["include_workflow"])
            with self.assertRaisesRegex(ValueError, "Missing setup answers"):
                run_interactive_qa(Path(tmp), preset={"targets": ["codex"]})
            for preset in ({"include_workflow": "maybe"}, {"target": "codex"}, {"targets": 1}):
                with self.subTest(preset=preset), self.assertRaises(ValueError):
                    run_interactive_qa(Path(tmp), accept_defaults=True, preset=preset)

    def test_inspect_project_detects_harnesses_stack_and_commands(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / ".claude").mkdir()
            (project / "package.json").write_text(
                json.dumps({"name": "web-app", "scripts": {"test": "vitest", "build": "vite build"}}),
                encoding="utf-8",
            )
            (project / "pnpm-lock.yaml").write_text("", encoding="utf-8")
            (project / "PRODUCT.md").write_text("# Product\n", encoding="utf-8")

            info = inspect_project(project)
            self.assertIn("claude", info["detected_harnesses"])
            self.assertIn("Node.js (package.json)", info["stacks"])
            self.assertIn("pnpm test", info["suggested_commands"])
            self.assertIn("pnpm build", info["suggested_commands"])
            self.assertIn("PRODUCT.md", info["context_files"])
            self.assertFalse(info["has_hawkins_md"])

    def test_inspect_project_prefers_pytest_when_configured(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "tests").mkdir()
            (project / "pyproject.toml").write_text(
                "[tool.pytest.ini_options]\ntestpaths = ['tests']\n",
                encoding="utf-8",
            )
            info = inspect_project(project)
            self.assertIn("pytest", info["suggested_commands"])
            self.assertNotIn("python -m unittest discover -s tests -v", info["suggested_commands"])

    def test_interactive_qa_records_custom_answers_and_renders_hawkins_md(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "pyproject.toml").write_text("[project]\nname='api'\n", encoding="utf-8")
            (project / "tests").mkdir()

            prompts = []
            responses = iter([
                "Internal billing API for finance operators.",
                "Never break webhook idempotency or tenant isolation; never touch live keys.",
            ])
            printed: list[str] = []
            def answer(prompt):
                prompts.append(prompt)
                return next(responses)
            answers = run_interactive_qa(
                project, targets=["claude", "codex"], output_mode="neutral",
                input_fn=answer, output_fn=printed.append,
            )
            self.assertEqual(len(prompts), 2)
            self.assertEqual(answers["targets"], ["claude", "codex"])
            self.assertEqual(answers["output_mode"], "neutral")
            self.assertFalse(answers["include_workflow"])
            self.assertIn("do not mutate production", answers["boundaries"])
            self.assertIn("authorization checks", answers["invariants"])
            self.assertIn("Suggested checks:", "\n".join(printed))
            self.assertIn("--answers", "\n".join(printed))

            md = render_hawkins_md(answers)
            self.assertIn("# HAWKINS Project Setup", md)
            self.assertNotIn("## Setup Q&A", md)
            self.assertEqual(md.count("Internal billing API for finance operators."), 1)
            self.assertIn("Never break webhook idempotency or tenant isolation", md)
            self.assertIn("`python -m unittest discover -s tests -v`", md)
            self.assertIn("claude, codex", md)

            md_universal = render_hawkins_md({"targets": ["universal"], "include_workflow": False})
            self.assertIn("Local workflow & MCP:** enabled", md_universal)

    def test_empty_project_asks_only_four_questions_and_keeps_safeguards(self):
        with TemporaryDirectory() as tmp:
            prompts = []
            responses = iter(["", "", "", "python -m unittest"])
            def answer(prompt):
                prompts.append(prompt)
                return next(responses)
            answers = run_interactive_qa(Path(tmp), input_fn=answer, output_fn=lambda _: None)
            self.assertEqual(len(prompts), 4)
            self.assertEqual(answers["targets"], ["universal"])
            self.assertEqual(answers["output_mode"], "adaptive")
            self.assertEqual(answers["verification"], "python -m unittest")
            self.assertIn("authorization checks", answers["invariants"])
            self.assertIn("explicit approval", answers["boundaries"])

    def test_setup_reference_covers_all_harness_interfaces_and_questions(self):
        reference = (ROOT / "skills/hawkins/reference/setup.md").read_text(encoding="utf-8")
        for target in ("codex", "claude", "cursor", "gemini", "copilot", "opencode",
                       "windsurf", "antigravity", "universal", "mcp"):
            self.assertIn(target, reference)
        for question in ("selected harnesses", "project purpose and users",
                         "project-specific constraints", "verification commands"):
            self.assertIn(question, reference)
        self.assertIn("same four setup questions", reference)

    def test_interactive_harness_selection_overrides_detection(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / ".claude").mkdir()
            for selection in ("codex,cursor", "all"):
                with self.subTest(selection=selection):
                    responses = iter([selection, "", "", ""])
                    printed = []
                    answers = run_interactive_qa(project, input_fn=lambda _: next(responses), output_fn=printed.append)
                    self.assertEqual(answers["targets"], selection.split(","))
                    self.assertEqual(answers["include_workflow"], selection == "all")
                    self.assertIn("Options: universal, codex, claude", "\n".join(printed))
            with self.assertRaisesRegex(ValueError, "Unknown target"):
                run_interactive_qa(project, input_fn=lambda _: "invalid-host", output_fn=lambda _: None)

    def test_cli_init_preview_apply_idempotent_and_conflict(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            project = root / "app"
            project.mkdir()
            (project / ".cursor").mkdir()
            answers_file = root / "answers.json"
            answers_file.write_text(
                json.dumps({
                    "targets": ["cursor"],
                    "output_mode": "adaptive",
                    "project_summary": "Customer portal",
                    "invariants": "Keep session cookies HttpOnly",
                    "verification": "npm test",
                    "boundaries": "Do not run prod migrations",
                    "include_workflow": True,
                }),
                encoding="utf-8",
            )

            preview = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "setup_plugin.py"),
                    str(project),
                    "--init",
                    "--answers",
                    str(answers_file),
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Preview only", preview.stdout)
            self.assertFalse((project / ".hawkins.md").exists())
            self.assertFalse((project / ".cursor/skills/hawkins/SKILL.md").exists())

            applied = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "setup_plugin.py"),
                    str(project),
                    "--init",
                    "--answers",
                    str(answers_file),
                    "--apply",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Setup complete", applied.stdout)
            self.assertTrue((project / ".hawkins.md").is_file())
            self.assertTrue((project / ".cursor/skills/hawkins/SKILL.md").is_file())
            self.assertTrue((project / ".cursor/skills/hawkins/reference/setup.md").is_file())
            self.assertTrue((project / ".hawkins/mcp_server.py").is_file())

            repeat = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "setup_plugin.py"),
                    str(project),
                    "--init",
                    "--answers",
                    str(answers_file),
                    "--apply",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Created 0 files", repeat.stdout)

            (project / ".hawkins.md").write_text("# Custom edits\n", encoding="utf-8")
            conflict = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "setup_plugin.py"),
                    str(project),
                    "--init",
                    "--answers",
                    str(answers_file),
                    "--apply",
                ],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(conflict.returncode, 0)
            self.assertIn("Conflict .hawkins.md", conflict.stdout)
            self.assertEqual((project / ".hawkins.md").read_text(encoding="utf-8"), "# Custom edits\n")

    def test_cli_init_yes_with_detected_defaults_and_flag_validation(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / ".claude").mkdir()
            result = subprocess.run(
                [sys.executable, str(ROOT / "setup_plugin.py"), str(project), "--init", "--yes", "--apply"],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Setup complete", result.stdout)
            self.assertTrue((project / ".hawkins.md").is_file())
            self.assertTrue((project / ".claude/skills/hawkins/SKILL.md").is_file())

    def test_cli_init_can_keep_context_outside_the_project(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            project = root / "app"
            external = root / "private-context"
            project.mkdir()
            result = subprocess.run(
                [
                    sys.executable, str(ROOT / "setup_plugin.py"), str(project),
                    "--init", "--yes", "--context-dir", str(external), "--apply",
                ], capture_output=True, text=True, check=True,
            )
            self.assertIn("Setup complete", result.stdout)
            self.assertFalse((project / ".hawkins.md").exists())
            context, = external.glob("*/.hawkins.md")
            other = root / "other"
            other.mkdir()
            subprocess.run(
                [sys.executable, str(ROOT / "setup_plugin.py"), str(other),
                 "--init", "--yes", "--context-dir", str(external), "--apply"],
                capture_output=True, text=True, check=True,
            )
            other_context, = set(external.glob("*/.hawkins.md")) - {context}
            other_bytes = other_context.read_bytes()

            context.write_text("custom context\n", encoding="utf-8")
            conflict = subprocess.run(
                [
                    sys.executable, str(ROOT / "setup_plugin.py"), str(project),
                    "--init", "--yes", "--context-dir", str(external), "--apply",
                ], capture_output=True, text=True,
            )
            self.assertNotEqual(conflict.returncode, 0)
            self.assertIn("Conflict", conflict.stdout)
            self.assertEqual(context.read_text(encoding="utf-8"), "custom context\n")

            refreshed = subprocess.run(
                [
                    sys.executable, str(ROOT / "setup_plugin.py"), str(project),
                    "--init", "--yes", "--context-dir", str(external), "--refresh", "--apply",
                ], capture_output=True, text=True, check=True,
            )
            self.assertIn("Backup", refreshed.stdout)
            self.assertNotEqual(context.read_text(encoding="utf-8"), "custom context\n")
            backup, = root.glob("hawkins-backup-*/external-context/.hawkins.md")
            self.assertEqual(backup.read_text(encoding="utf-8"), "custom context\n")
            self.assertEqual(other_context.read_bytes(), other_bytes)

            bad_doctor = subprocess.run(
                [sys.executable, str(ROOT / "setup_plugin.py"), str(project), "--doctor", "--init"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(bad_doctor.returncode, 0)

            bad_yes = subprocess.run(
                [sys.executable, str(ROOT / "setup_plugin.py"), str(project), "--yes"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(bad_yes.returncode, 0)

            bad_refresh = subprocess.run(
                [sys.executable, str(ROOT / "setup_plugin.py"), str(project), "--refresh"],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(bad_refresh.returncode, 0)

    def test_cli_init_stdin_qa_roles_only_and_refresh_backup(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            project = root / "app"
            project.mkdir()
            custom_guide = "# Custom Project Guide\nKeep this intact.\n"
            (project / "AGENTS.md").write_text(custom_guide, encoding="utf-8")

            invalid = subprocess.run(
                [sys.executable, str(ROOT / "setup_plugin.py"), str(project), "--init", "--apply"],
                input="",
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(invalid.returncode, 0)
            self.assertFalse((project / ".hawkins.md").exists())

            stdin_answers = "\n".join([
                "Order tracking service for merchants.",
                "Preserve idempotent order webhooks; never touch billing keys.",
                "pytest -q",
            ]) + "\n"
            applied = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "setup_plugin.py"),
                    str(project),
                    "--init",
                    "--roles-only",
                    "--target", "codex",
                    "--apply",
                ],
                input=stdin_answers,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Setup complete", applied.stdout)
            self.assertEqual((project / "AGENTS.md").read_text(encoding="utf-8"), custom_guide)
            self.assertTrue((project / ".agents/skills/hawkins/SKILL.md").is_file())
            self.assertEqual(len(list((project / ".codex/agents").glob("*.toml"))), 7)
            hawkins_md = (project / ".hawkins.md").read_text(encoding="utf-8")
            self.assertIn("Order tracking service for merchants.", hawkins_md)
            self.assertIn("`pytest -q`", hawkins_md)

            updated_answers = "\n".join([
                "Order tracking service v2.",
                "Preserve idempotent order webhooks and SLA; never touch billing keys.",
                "pytest -q",
            ]) + "\n"
            preview_refresh = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "setup_plugin.py"),
                    str(project),
                    "--init",
                    "--roles-only",
                    "--target", "codex",
                    "--refresh",
                    "--output-mode", "neutral",
                ],
                input=updated_answers,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Replace .hawkins.md", preview_refresh.stdout)
            self.assertIn("Order tracking service for merchants.", (project / ".hawkins.md").read_text(encoding="utf-8"))

            refreshed = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "setup_plugin.py"),
                    str(project),
                    "--init",
                    "--roles-only",
                    "--target", "codex",
                    "--refresh",
                    "--output-mode", "neutral",
                    "--apply",
                ],
                input=updated_answers,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Backup ", refreshed.stdout)
            self.assertIn("Order tracking service v2.", (project / ".hawkins.md").read_text(encoding="utf-8"))
            self.assertIn("Output voice:** `neutral`", (project / ".hawkins.md").read_text(encoding="utf-8"))

            (project / ".codex/agents/dustin.toml").write_text("# user override\n", encoding="utf-8")
            blocked = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "setup_plugin.py"),
                    str(project),
                    "--init",
                    "--roles-only",
                    "--target", "codex",
                    "--refresh",
                    "--output-mode", "neutral",
                    "--apply",
                ],
                input=updated_answers,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(blocked.returncode, 0)
            self.assertIn("Conflict", blocked.stdout)
            self.assertEqual((project / ".codex/agents/dustin.toml").read_text(encoding="utf-8"), "# user override\n")

    def test_setup_hawkins_wrapper_init_defaults_to_codex(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            result = subprocess.run(
                [sys.executable, str(ROOT / "setup_hawkins.py"), str(project), "--init", "--yes", "--apply"],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Setup complete", result.stdout)
            self.assertTrue((project / ".hawkins.md").is_file())
            self.assertTrue((project / ".agents/skills/hawkins/SKILL.md").is_file())
            self.assertEqual(len(list((project / ".codex/agents").glob("*.toml"))), 7)
            self.assertIn("Harnesses:** codex", (project / ".hawkins.md").read_text(encoding="utf-8"))

    def test_plugin_runtime_can_init_without_external_cli(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            runtime = ROOT / "plugins/hawkins/skills/hawkins/runtime/hawkins_cli.py"
            result = subprocess.run(
                [sys.executable, "-B", str(runtime), "init", "--yes"],
                cwd=project, capture_output=True, text=True, check=True,
            )
            self.assertIn("Setup complete", result.stdout)
            self.assertTrue((project / ".hawkins.md").is_file())
            self.assertTrue((project / ".agents/skills/hawkins/SKILL.md").is_file())

    def test_docs_and_skill_setup_files_align(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        setup_doc = (ROOT / "SETUP.md").read_text(encoding="utf-8")
        skill_md = (ROOT / "skills/hawkins/SKILL.md").read_text(encoding="utf-8")
        setup_ref = (ROOT / "skills/hawkins/reference/setup.md").read_text(encoding="utf-8")
        for token in (
            "SETUP.md",
            ".hawkins.md",
            "hawkins --init",
            "/hawkins",
            "pip install -e",
        ):
            self.assertIn(token, readme)
        for role_id in ("hopper", "dustin", "max", "nancy", "robin", "mike", "eleven", "steve"):
            self.assertIn(f"`{role_id}`", readme)
            self.assertIn(f"`{role_id}`", skill_md)
        self.assertIn("--refresh", setup_doc)
        self.assertIn("hawkins --init", setup_doc)
        self.assertIn(".hawkins.md", setup_doc)
        self.assertIn(".hawkins.md", skill_md)
        self.assertIn("reference/setup.md", skill_md)
        self.assertIn("Verification", setup_ref)
        self.assertIn("in this app/project", setup_ref)
        self.assertIn("outside the app", setup_ref)
        self.assertIn("CLI/setup engine", setup_ref)
        self.assertIn("hawkins --global --target", setup_ref)

    def test_hawkins_cli_bin_init_dry_run_abort_confirm_and_subcommands(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / ".claude").mkdir()

            help_out = subprocess.run(
                [sys.executable, str(ROOT / "hawkins_cli.py"), "--help"],
                cwd=project,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("hawkins --init", help_out.stdout)

            dry = subprocess.run(
                [sys.executable, str(ROOT / "hawkins_cli.py"), "--init", "--yes", "--dry-run"],
                cwd=project,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Preview only", dry.stdout)
            self.assertFalse((project / ".hawkins.md").exists())

            qa_and_abort = "\n".join([
                "",
                "Frontend workspace.",
                "Keep keyboard nav working; no prod deploys.",
                "npm test",
                "n",
            ]) + "\n"
            aborted = subprocess.run(
                [sys.executable, str(ROOT / "hawkins_cli.py"), "--init"],
                cwd=project,
                input=qa_and_abort,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Aborted. No files written.", aborted.stdout)
            self.assertFalse((project / ".hawkins.md").exists())

            qa_and_confirm = "\n".join([
                "",
                "Frontend workspace.",
                "Keep keyboard nav working; no prod deploys.",
                "npm test",
                "y",
            ]) + "\n"
            confirmed = subprocess.run(
                [sys.executable, str(ROOT / "hawkins_cli.py"), "--init"],
                cwd=project,
                input=qa_and_confirm,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Setup complete", confirmed.stdout)
            self.assertTrue((project / ".hawkins.md").is_file())
            self.assertTrue((project / ".claude/skills/hawkins/SKILL.md").is_file())

            # Re-running `hawkins init` with identical answers recognizes it is up to date.
            again = subprocess.run(
                [sys.executable, str(ROOT / "hawkins_cli.py"), "init"],
                cwd=project,
                input="\n".join([
                    "",
                    "Frontend workspace.",
                    "Keep keyboard nav working; no prod deploys.",
                    "npm test",
                ]) + "\n",
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("Already up to date", again.stdout)

            doc = subprocess.run(
                [sys.executable, str(ROOT / "hawkins_cli.py"), "doctor", "--target", "claude"],
                cwd=project,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("claude adapter validated", doc.stdout)

            tr = subprocess.run(
                [sys.executable, str(ROOT / "hawkins_cli.py"), "translate", "Revoked guests can export CSVs", "--format", "json"],
                cwd=project,
                capture_output=True,
                text=True,
                check=True,
            )
            payload = json.loads(tr.stdout)
            self.assertEqual(payload["request_category"], "access_privacy")

    def test_every_skill_target_installs_discoverable_hawkins_skill(self):
        for target, skill_root in SKILL_ROOTS.items():
            with self.subTest(target=target):
                files = render_targets([target], output_mode="adaptive")
                skill_rel = Path(skill_root) / "hawkins/SKILL.md"
                ref_rel = Path(skill_root) / "hawkins/reference/setup.md"
                self.assertIn(skill_rel, files)
                self.assertIn(ref_rel, files)
                for shorthand in ("$hawkins:<agent>", "/hawkins:<agent>", "$hawkins init", "/hawkins init"):
                    self.assertIn(shorthand, files[skill_rel])
                self.assertIn(skill_root, _LAYOUTS[target])
                with TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    for rel, content in files.items():
                        dest = root / rel
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        dest.write_text(content, encoding="utf-8") if isinstance(content, str) else dest.write_bytes(content)
                    self.assertEqual(
                        _status([root / layout for layout in _LAYOUTS[target]], "hawkins", True),
                        "available",
                    )


if __name__ == "__main__":
    unittest.main(verbosity=2)
