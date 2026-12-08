"""Compare each compact guide and its generated profiles to the canonical text."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from core.adapters import SUPPORTED_TARGETS, render_targets
from core.context import context_destination, resolve_context
from core.context_sizes import GUIDES
from core.schema import de_theme_text, parse_agents_md


class ContextTests(unittest.TestCase):
    def test_context_resolution_prefers_project_and_parent_before_external_fallback(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            project = root / "app" / "src"
            project.mkdir(parents=True)
            external = root / "shared"
            external.mkdir()
            (external / ".hawkins.md").write_text("external", encoding="utf-8")

            with patch.dict("os.environ", {"HAWKINS_CONTEXT_DIR": str(external)}):
                self.assertEqual(resolve_context(project).source, "external")
                self.assertEqual(resolve_context(project).path, external / ".hawkins.md")

                (root / ".hawkins.md").write_text("parent", encoding="utf-8")
                self.assertEqual(resolve_context(project).path, root / ".hawkins.md")

                (project / ".hawkins.md").write_text("project", encoding="utf-8")
                self.assertEqual(resolve_context(project).path, project / ".hawkins.md")

    def test_context_destination_supports_relative_external_directory(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            self.assertEqual(
                context_destination(project, "..\\shared-context"),
                project.parent / "shared-context" / ".hawkins.md",
            )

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
