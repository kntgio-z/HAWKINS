"""Compare each compact guide and its generated profiles to the canonical text."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from core.adapters import SKILL_ROOTS, SUPPORTED_TARGETS, render_bootstrap_skills, render_global_skills, render_targets
from core.context import context_destination, resolve_context
from core.context_sizes import GUIDES
from core.schema import ROOT, build_specialist_instructions, de_theme_text, parse_agents_md


class ContextTests(unittest.TestCase):
    def test_context_command_rediscovers_external_setup_in_a_later_process(self):
        cli = [sys.executable, str(Path(__file__).resolve().parents[1] / "hawkins_cli.py")]
        with TemporaryDirectory() as tmp:
            project = Path(tmp) / "app"
            project.mkdir()
            external = Path(tmp) / "private context"
            env = os.environ.copy()
            env.pop("HAWKINS_CONTEXT_DIR", None)
            subprocess.run(
                [*cli, "--init", "--yes", "--target", "universal", "--context-dir", str(external)],
                cwd=project, env=env, capture_output=True, text=True, check=True,
            )

            missing = subprocess.run([*cli, "context"], cwd=project, env=env, capture_output=True, text=True)
            self.assertEqual(missing.returncode, 1, missing.stderr)
            self.assertEqual(missing.stdout, "")
            self.assertIn("No project context found", missing.stderr)

            env["HAWKINS_CONTEXT_DIR"] = str(external)
            found = subprocess.run(
                [*cli, "context"], cwd=project, env=env, capture_output=True, text=True, check=True,
            )
            saved, = external.rglob(".hawkins.md")
            self.assertEqual(Path(found.stdout.strip()), saved.resolve())

    def test_context_resolution_prefers_project_and_parent_before_external_fallback(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            project = root / "app" / "src"
            project.mkdir(parents=True)
            external = root / "shared"
            external.mkdir()
            with patch.dict("os.environ", {"HAWKINS_CONTEXT_DIR": str(external)}):
                destination = context_destination(project)
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_text("external", encoding="utf-8")
                self.assertEqual(resolve_context(project).source, "external")
                self.assertEqual(resolve_context(project).path, destination)

                (root / ".hawkins.md").write_text("parent", encoding="utf-8")
                self.assertEqual(resolve_context(project).path, (root / ".hawkins.md").resolve())

                (project / ".hawkins.md").write_text("project", encoding="utf-8")
                self.assertEqual(resolve_context(project).path, (project / ".hawkins.md").resolve())

    def test_context_destination_supports_relative_external_directory(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            external = project.parent / "shared-context"
            destination = context_destination(project, Path("..") / "shared-context")
            self.assertEqual(destination, context_destination(project, external))
            self.assertTrue(destination.is_relative_to(external.resolve()))
            self.assertEqual(destination.name, ".hawkins.md")

    def test_shared_directory_isolates_same_named_projects_and_ignores_flat_file(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            external = root / "contexts"
            external.mkdir()
            legacy = external / ".hawkins.md"
            legacy.write_text("unassigned", encoding="utf-8")
            projects = [root / owner / "app" for owner in ("one", "two")]
            for project in projects:
                project.mkdir(parents=True)
                self.assertEqual(resolve_context(project, external).source, "missing")
                destination = context_destination(project, external)
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_text(project.parent.name, encoding="utf-8")

            for project in projects:
                resolved = resolve_context(project, external)
                self.assertEqual(resolved.source, "external")
                self.assertEqual(resolved.path.read_text(encoding="utf-8"), project.parent.name)
            self.assertEqual(legacy.read_text(encoding="utf-8"), "unassigned")

    def test_every_deferred_body_is_recoverable_from_the_referenced_file(self):
        parsed = parse_agents_md()
        for mode in ("adaptive", "neutral", "themed"):
            canonical = render_targets(["universal"], output_mode=mode)[Path("AGENTS.md")]
            for target in ("codex", "claude", "gemini", "copilot", "opencode", "antigravity"):
                with self.subTest(mode=mode, target=target):
                    files = render_targets([target], output_mode=mode)
                    guide = files[Path(GUIDES[target])]
                    self.assertLess(len(guide), len(canonical))
                    for role, section in parsed["specialists"].items():
                        prefix = f"Select the `{role}` specialist or read `"
                        path = guide.split(prefix, 1)[1].split("`", 1)[0]
                        body = section["body"]
                        self.assertIn(de_theme_text(body) if mode == "neutral" else body, files[Path(path)])
                        guide = guide.replace(prefix + path + "` from the project root.", body, 1)
                    self.assertEqual(guide, canonical)

    def test_shared_guide_remains_self_contained_for_mixed_hosts(self):
        canonical = parse_agents_md()["full_text"]
        for targets in (["all"], ["codex", "universal"], ["codex", "opencode"]):
            self.assertEqual(render_targets(targets)[Path("AGENTS.md")], canonical)
        self.assertEqual(set(SUPPORTED_TARGETS), set(GUIDES))

    def test_companion_detail_is_reachable_without_loading_it_by_default(self):
        source = (ROOT / "docs/companion-review.md").read_text(encoding="utf-8")
        expected = source.replace("(../skills/hawkins/reference/setup.md#optional-integrations-and-models)",
                                  "(setup.md#optional-integrations-and-models)")
        for target, root in SKILL_ROOTS.items():
            reference = Path(root) / "hawkins/reference/companion-review.md"
            for render in (render_targets, render_bootstrap_skills):
                with self.subTest(target=target, renderer=render.__name__):
                    files = render([target])
                    self.assertEqual(files[reference], expected)
                    self.assertIn(reference.with_name("setup.md"), files)
                    self.assertNotIn("| Role | Ponytail responsibility |", files[Path(GUIDES[target])])
        for target in ("codex", "claude"):
            files = render_global_skills([target])
            self.assertEqual(files[Path(SKILL_ROOTS[target]) / "hawkins/reference/companion-review.md"], expected)
        for target in ("universal", "mcp"):
            files = render_targets([target])
            self.assertEqual(files[Path(".hawkins/reference/companion-review.md")], expected)

    def test_essential_rules_remain_in_guides_and_specialist_instructions(self):
        for mode in ("adaptive", "neutral", "themed"):
            for target, guide_path in GUIDES.items():
                if guide_path:
                    guide = render_targets([target], output_mode=mode)[Path(guide_path)]
                    with self.subTest(mode=mode, target=target):
                        for rule in ("explicit authorization", "Preserve freshness", "call self-review self-review",
                                     "redact sensitive output", "unresolved blocker", "read-only"):
                            self.assertIn(rule, guide)
            for role in parse_agents_md()["specialists"]:
                instructions = build_specialist_instructions(role, output_mode=mode)
                self.assertIn("Do not spawn agents", instructions)
                self.assertIn("interrupted-command recovery", instructions)
                self.assertIn("human merge/release controls", instructions)
