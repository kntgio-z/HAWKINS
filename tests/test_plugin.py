"""Offline test suite for the agent-agnostic HAWKINS plugin and middleman."""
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

from core.adapters import SUPPORTED_TARGETS, parse_codex_toml, render_codex, render_targets
from core.schema import de_theme_text
from core.translator import format_envelope_markdown, translate_prompt
import mcp_server


class TranslatorMiddlemanTests(unittest.TestCase):
    """Verify zero-jargon prompts (no Hawkins words) translate accurately."""

    def test_stale_search_bug_routes_to_root_cause_neutral(self):
        prompt = (
            "When I type 'cat' then 'cats' in search, the slower first response "
            "overwrites newer results on screen. Fix it and add a regression test."
        )
        env = translate_prompt(prompt)
        self.assertFalse(env.user_used_theme)
        self.assertEqual(env.effective_output_voice, "neutral")
        self.assertEqual(env.protocol_id, "the_upside_down")
        self.assertEqual(env.protocol_display_name, "Root-Cause Investigation")
        role_ids = [a.role_id for a in env.assignments]
        self.assertEqual(role_ids[0], "nancy")
        self.assertIn("dustin", role_ids)
        md = format_envelope_markdown(env)
        for name in ("Hopper", "Nancy", "Dustin", "Upside Down"):
            self.assertNotIn(name, md)

    def test_live_incident_enforces_readonly_containment(self):
        prompt = (
            "After today's deploy, live customers are seeing duplicate orders "
            "on checkout. Recommend containment and rollback triggers."
        )
        env = translate_prompt(prompt)
        self.assertFalse(env.user_used_theme)
        self.assertEqual(env.protocol_id, "code_red")
        self.assertEqual(env.execution_posture, "read-only-containment")
        self.assertTrue(all(a.read_only for a in env.assignments))
        role_ids = [a.role_id for a in env.assignments]
        self.assertEqual(role_ids[0], "steve")
        self.assertIn("nancy", role_ids)
        self.assertIn("eleven", role_ids)

    def test_pr_review_enforces_readonly_gate(self):
        prompt = "Review my PR against main before I merge. Don't edit files."
        env = translate_prompt(prompt)
        self.assertFalse(env.user_used_theme)
        self.assertEqual(env.protocol_id, "the_gate")
        self.assertEqual(env.execution_posture, "read-only")
        self.assertTrue(all(a.read_only for a in env.assignments))
        self.assertIn("eleven", [a.role_id for a in env.assignments])

    def test_isolated_experiment_benchmark(self):
        prompt = (
            "Build a small isolated prototype comparing virtualized table rendering "
            "using 5,000 synthetic rows without touching the production path."
        )
        env = translate_prompt(prompt)
        self.assertFalse(env.user_used_theme)
        self.assertEqual(env.protocol_id, "hawkins_lab")
        self.assertEqual(env.execution_posture, "isolated-experiment")
        role_ids = [a.role_id for a in env.assignments]
        self.assertIn("nancy", role_ids)
        self.assertTrue("dustin" in role_ids or "max" in role_ids)

    def test_security_access_leak(self):
        prompt = "Revoked workspace guests can still hit the export endpoint and download CSVs."
        env = translate_prompt(prompt)
        self.assertFalse(env.user_used_theme)
        self.assertEqual(env.request_category, "access_privacy")
        role_ids = [a.role_id for a in env.assignments]
        self.assertEqual(role_ids[0], "eleven")
        self.assertIn("dustin", role_ids)
        self.assertIn("nancy", role_ids)

    def test_ui_accessibility_prompt(self):
        prompt = (
            "The checkout form overflows at 360px on mobile and keyboard focus "
            "gets lost when inline errors appear."
        )
        env = translate_prompt(prompt)
        self.assertFalse(env.user_used_theme)
        self.assertEqual(env.request_category, "ui_accessibility")
        role_ids = [a.role_id for a in env.assignments]
        self.assertEqual(role_ids[0], "max")
        self.assertIn("nancy", role_ids)

    def test_ci_failure_prompt(self):
        prompt = "GitHub Actions build started failing after the lockfile bump."
        env = translate_prompt(prompt)
        self.assertFalse(env.user_used_theme)
        self.assertEqual(env.request_category, "ci_release")
        self.assertEqual(env.assignments[0].role_id, "steve")

    def test_docs_only_solo(self):
        prompt = "Rewrite the local setup instructions in the README for a fresh clone."
        env = translate_prompt(prompt)
        self.assertFalse(env.user_used_theme)
        self.assertEqual(env.request_category, "documentation")
        self.assertEqual(env.crew_size, "solo")
        self.assertEqual([a.role_id for a in env.assignments], ["robin"])

    def test_tests_only_solo(self):
        prompt = "Add regression tests for the webhook retry handler without touching app code."
        env = translate_prompt(prompt)
        self.assertFalse(env.user_used_theme)
        self.assertEqual(env.request_category, "tests_only")
        self.assertEqual(env.crew_size, "solo")
        self.assertEqual([a.role_id for a in env.assignments], ["nancy"])

    def test_requirements_planning_readonly(self):
        prompt = (
            "Turn 'let users share reports' into a one-page brief with permissions "
            "and acceptance criteria. Do not implement yet."
        )
        env = translate_prompt(prompt)
        self.assertFalse(env.user_used_theme)
        self.assertEqual(env.request_category, "requirements_planning")
        self.assertEqual(env.execution_posture, "read-only")
        self.assertEqual(env.assignments[0].role_id, "mike")

    def test_full_cross_cutting_feature_without_theme_words(self):
        prompt = (
            "Build a multi-tenant team billing portal end-to-end with role permissions, "
            "backend API migrations, responsive UI settings, regression tests, CI checks, and docs."
        )
        env = translate_prompt(prompt)
        self.assertFalse(env.user_used_theme)
        self.assertEqual(env.protocol_id, "the_party")
        self.assertEqual(env.crew_size, "focused")
        self.assertEqual([role.role_id for role in env.assignments],
                         ["eleven", "dustin", "max", "nancy", "robin", "steve"])
        self.assertEqual(env.effective_output_voice, "neutral")

    def test_explicit_hawkins_prompt_adaptive_vs_strict_neutral(self):
        prompt = "Hopper, use The Upside Down with Nancy on the login redirect loop."
        adaptive = translate_prompt(prompt, output_mode="adaptive")
        self.assertTrue(adaptive.user_used_theme)
        self.assertEqual(adaptive.effective_output_voice, "themed")
        self.assertEqual(adaptive.protocol_id, "the_upside_down")

        strict_neutral = translate_prompt(prompt, output_mode="neutral")
        self.assertTrue(strict_neutral.user_used_theme)
        self.assertEqual(strict_neutral.effective_output_voice, "neutral")
        self.assertEqual(strict_neutral.protocol_display_name, "Root-Cause Investigation")

    def test_plugin_main_skill_uses_automatic_routing(self):
        for sigil in ("$", "/"):
            for name in ("hawkins", "hawkins:hawkins"):
                with self.subTest(sigil=sigil, name=name):
                    env = translate_prompt(f"{sigil}{name} update README setup documentation")
                    self.assertEqual([a.role_id for a in env.assignments], ["robin"])

    def test_agent_shorthands_override_automatic_routing(self):
        for sigil in ("$", "/"):
            for role in ("hopper", "dustin", "max", "nancy", "robin", "mike", "eleven", "steve"):
                for suffix in ("", " Build backend API migrations and responsive UI end-to-end"):
                    with self.subTest(sigil=sigil, role=role, suffix=suffix):
                        env = translate_prompt(f"{sigil}hawkins:{role}{suffix}")
                        if role == "hopper" and suffix:
                            self.assertEqual({a.role_id for a in env.assignments},
                                             {"dustin", "max", "nancy"})
                            self.assertTrue(env.requires_handoffs)
                            continue
                        self.assertEqual([a.role_id for a in env.assignments], [role])
                        self.assertEqual(env.crew_size, "solo")
                        self.assertFalse(env.requires_handoffs)
                        self.assertEqual(env.assignments[0].read_only, role in {"mike", "eleven"})

    def test_chat_setup_routes_to_context_playbook(self):
        for sigil in ("$", "/"):
            for name in ("hawkins", "HAWKINS", "hawkins:hawkins"):
                for command in ("init", "setup", "teach"):
                    with self.subTest(sigil=sigil, name=name, command=command):
                        env = translate_prompt(f"{sigil}{name} {command}")
                        self.assertEqual(env.request_category, "project_setup")
                        self.assertEqual([a.role_id for a in env.assignments], ["robin"])
                        self.assertIn("reference/setup.md", env.assignments[0].reason)
                        self.assertIn(".hawkins.md", env.assignments[0].reason)

    def test_chat_setup_preserves_scope_and_read_only_requests(self):
        env = translate_prompt("/hawkins init inspect only; do not edit files")
        self.assertEqual(env.request_category, "project_setup")
        self.assertEqual(env.execution_posture, "read-only")
        self.assertTrue(env.assignments[0].read_only)
        for prompt in ("initialize the database", "/hawkins initialize database",
                       "/hawkins init-db", "/hawkins setup_database", "/hawkins:dustin init"):
            with self.subTest(prompt=prompt):
                self.assertNotEqual(translate_prompt(prompt).request_category, "project_setup")
        self.assertEqual(translate_prompt("/hawkins:dustin init").assignments[0].role_id, "dustin")

    def test_chat_setup_through_cli_and_mcp(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "hawkins_cli.py"), "translate", "$hawkins init", "--format", "json"],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["request_category"], "project_setup")
        response = mcp_server.handle_request({
            "jsonrpc": "2.0", "id": 1, "method": "tools/call",
            "params": {"name": "translate_prompt", "arguments": {"prompt": "/hawkins init"}},
        })
        self.assertFalse(response["result"]["isError"])
        payload = json.loads(response["result"]["content"][0]["text"])
        self.assertEqual(payload["request_category"], "project_setup")
        self.assertEqual([a["role_id"] for a in payload["assignments"]], ["robin"])

    def test_agent_shorthands_preserve_posture_and_voice(self):
        env = translate_prompt("$HAWKINS :NANCY review my PR", output_mode="neutral")
        self.assertEqual([a.role_id for a in env.assignments], ["nancy"])
        self.assertTrue(env.assignments[0].read_only)
        self.assertEqual(env.execution_posture, "read-only")
        self.assertEqual(env.assignments[0].display_name, "QA & Debugging Investigator")
        incident = translate_prompt("/hawkins:dustin live customers see duplicate orders after deploy")
        self.assertTrue(incident.assignments[0].read_only)
        self.assertEqual(incident.execution_posture, "read-only-containment")
        experiment = translate_prompt("$hawkins:mike experiment backend latency")
        self.assertTrue(experiment.assignments[0].read_only)
        self.assertEqual(experiment.execution_posture, "read-only")
        for role in ("mike", "eleven"):
            env = translate_prompt(f"/hawkins:{role} implement changes")
            self.assertEqual(env.execution_posture, "read-only")
            self.assertIn("Stay strictly read-only", env.synthesized_brief["safety_guardrails"][0])

    def test_agent_shorthand_cli_routes_selected_role(self):
        result = subprocess.run(
            [sys.executable, "-m", "core.translator", "$hawkins:robin fix stale search results", "--format", "json"],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual([a["role_id"] for a in payload["assignments"]], ["robin"])

    def test_unknown_agent_shorthand_is_rejected(self):
        for prompt in ("$hawkins:unknown fix bug", "/hawkins:", "/hawkins:nancy-extra test"):
            with self.subTest(prompt=prompt), self.assertRaisesRegex(ValueError, "Unknown HAWKINS agent"):
                translate_prompt(prompt)
        result = subprocess.run(
            [sys.executable, "-m", "core.translator", "/hawkins:unknown"],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown HAWKINS agent", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_de_theme_helper(self):
        raw = "Ask Jim Hopper to pass a Walkie-Talkie handoff from Dustin to Max Mayfield and Nancy."
        clean = de_theme_text(raw)
        for token in ("Hopper", "Walkie-Talkie", "Dustin", "Max Mayfield", "Nancy"):
            self.assertNotIn(token, clean)
        self.assertIn("Lead & Integrator", clean)
        self.assertIn("Structured Handoff", clean)


class AdapterAndBundleTests(unittest.TestCase):
    def test_all_targets_render(self):
        for target in SUPPORTED_TARGETS:
            rendered = render_targets([target], output_mode="adaptive")
            self.assertTrue(rendered, f"Target {target} produced no files")

    def test_init_renders_specialist_skills_and_native_agents_together(self):
        expected = {
            "codex": (".agents/skills", ".codex/agents"),
            "claude": (".claude/skills", ".claude/agents"),
            "cursor": (".cursor/skills", ".cursor/agents"),
            "gemini": (".gemini/skills", ".gemini/agents"),
            "copilot": (".github/skills", ".github/agents"),
            "opencode": (".opencode/skills", ".opencode/agents"),
            "antigravity": (".agents/skills", ".agents/agents"),
        }
        expected_skills = {"hawkins", "hopper", "dustin", "max", "nancy", "robin", "mike", "eleven", "steve"}
        expected_agents = {"dustin", "max", "nancy", "robin", "mike", "eleven", "steve"}
        for target, (skill_root, agent_root) in expected.items():
            with self.subTest(target=target):
                rendered = render_targets([target], include_skills=True)
                skills = {path.parent.name for path in rendered if path.as_posix().startswith(skill_root + "/") and path.name == "SKILL.md"}
                agents = {path.stem for path in rendered if path.as_posix().startswith(agent_root + "/")}
                expected_for_target = expected_skills | ({"hawkins-middleman"} if target == "claude" else set())
                self.assertEqual(skills, expected_for_target)
                if target == "copilot":
                    agents = {name.removesuffix(".agent") for name in agents}
                self.assertEqual(agents, expected_agents | ({"hopper"} if target == "antigravity" else set()))

    def test_codex_profiles_match_checked_in_and_valid_toml(self):
        expected = render_codex(output_mode="adaptive", include_guide=False)
        self.assertEqual(len(expected), 7)
        for rel, content in expected.items():
            self.assertEqual((ROOT / rel).read_text(encoding="utf-8"), content)
            parsed = parse_codex_toml(content)
            self.assertEqual(parsed["name"], rel.stem)
            self.assertIn("Do not spawn agents", parsed["developer_instructions"])
            self.assertIn("Ponytail", parsed["developer_instructions"])
            self.assertIn("Impeccable", parsed["developer_instructions"])

    def test_neutral_mode_strips_character_names_from_specialist_profiles(self):
        rendered = render_codex(output_mode="neutral", include_guide=False)
        for rel, content in rendered.items():
            parsed = parse_codex_toml(content)
            body = parsed["developer_instructions"]
            for char_name in (
                "Dustin Henderson",
                "Max Mayfield",
                "Nancy Wheeler",
                "Jim Hopper",
                "Robin Buckley",
                "Mike Wheeler",
                "Steve Harrington",
            ):
                self.assertNotIn(char_name, body, f"Leaked {char_name} in neutral {rel}")


class MCPServerTests(unittest.TestCase):
    def test_initialize_list_and_call_tools(self):
        init = mcp_server.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(init["result"]["serverInfo"]["name"], "hawkins-middleman")

        tools = mcp_server.handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = {t["name"] for t in tools["result"]["tools"]}
        self.assertEqual(
            names,
            {"translate_prompt", "get_specialist_profile", "get_protocol_playbook", "de_theme_text"},
        )

        translated = mcp_server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {
                    "name": "translate_prompt",
                    "arguments": {"prompt": "Fix the flaky login test without changing app code"},
                },
            }
        )
        self.assertFalse(translated["result"]["isError"])
        payload = json.loads(translated["result"]["content"][0]["text"])
        self.assertEqual(payload["effective_output_voice"], "neutral")
        self.assertIn("nancy", [a["role_id"] for a in payload["assignments"]])

        profile = mcp_server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {
                    "name": "get_specialist_profile",
                    "arguments": {"role": "security", "output_mode": "neutral"},
                },
            }
        )
        self.assertFalse(profile["result"]["isError"])
        self.assertIn("Security & Privacy Reviewer", profile["result"]["content"][0]["text"])

        playbook = mcp_server.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {
                    "name": "get_protocol_playbook",
                    "arguments": {"protocol": "incident", "neutral": True},
                },
            }
        )
        self.assertFalse(playbook["result"]["isError"])
        self.assertIn("Incident Containment", playbook["result"]["content"][0]["text"])

    def test_installed_mcp_server_stdio_roundtrip(self):
        with TemporaryDirectory() as tmp:
            project = Path(tmp)
            subprocess.run(
                [sys.executable, str(ROOT / "setup_plugin.py"), str(project), "--target", "mcp", "--apply"],
                check=True,
                capture_output=True,
                text=True,
            )
            messages = "\n".join([
                json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize"}),
                json.dumps({
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {
                        "name": "translate_prompt",
                        "arguments": {"prompt": "Audit the CSV export endpoint for revoked guests"},
                    },
                }),
            ]) + "\n"
            proc = subprocess.run(
                [sys.executable, str(project / ".hawkins/mcp_server.py")],
                input=messages,
                capture_output=True,
                text=True,
                check=True,
            )
            lines = [json.loads(line) for line in proc.stdout.strip().splitlines()]
            self.assertEqual(len(lines), 2)
            result_data = json.loads(lines[1]["result"]["content"][0]["text"])
            self.assertEqual(result_data["request_category"], "access_privacy")
            self.assertEqual(result_data["effective_output_voice"], "neutral")


class InstallerTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name)

    def run_cli(self, script: str, *args: str, ok: bool = True) -> str:
        result = subprocess.run(
            [sys.executable, str(ROOT / script), str(self.project), *args],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return result.stdout

    def test_preview_install_and_idempotent_repeat(self):
        self.run_cli("setup_plugin.py", "--target", "codex,claude,cursor,mcp")
        self.assertFalse(list(self.project.iterdir()))

        self.run_cli("setup_plugin.py", "--target", "codex,claude,cursor,mcp", "--apply")
        self.assertTrue((self.project / "AGENTS.md").is_file())
        self.assertTrue((self.project / "CLAUDE.md").is_file())
        self.assertFalse((self.project / ".claude-plugin/plugin.json").is_file())
        self.assertTrue((self.project / ".cursor/rules/hawkins-middleman.mdc").is_file())
        self.assertTrue((self.project / ".hawkins/mcp_server.py").is_file())
        self.assertEqual(len(list((self.project / ".codex/agents").glob("*.toml"))), 0)
        self.assertEqual(len(list((self.project / ".claude/agents").glob("*.md"))), 0)
        self.assertEqual(
            {p.parent.name for p in (self.project / ".agents/skills").glob("*/SKILL.md")},
            {"hawkins"},
        )

        out = self.run_cli("setup_plugin.py", "--target", "codex,claude,cursor,mcp", "--apply")
        self.assertIn("Created 0 files", out)

    def test_init_adds_harness_agents_after_bootstrap(self):
        self.run_cli("setup_plugin.py", "--target", "codex", "--apply")
        self.assertEqual(len(list((self.project / ".codex/agents").glob("*.toml"))), 0)
        self.run_cli("setup_plugin.py", "--target", "codex", "--init", "--yes", "--apply")
        self.assertEqual(len(list((self.project / ".codex/agents").glob("*.toml"))), 7)
        self.assertEqual(
            {p.parent.name for p in (self.project / ".agents/skills").glob("*/SKILL.md")},
            {"hawkins", "hopper", "dustin", "max", "nancy", "robin", "mike", "eleven", "steve"},
        )

    def test_removed_marketplace_target_rejects_apply_before_writes(self):
        self.run_cli("setup_plugin.py", "--target", "codex-marketplace", "--apply", ok=False)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_backwards_compatible_setup_hawkins_wrapper(self):
        self.run_cli("setup_hawkins.py", "--apply")
        self.assertTrue((self.project / "AGENTS.md").is_file())
        self.assertEqual(len(list((self.project / ".codex/agents").glob("*.toml"))), 0)

    def test_existing_guide_conflict_and_roles_only(self):
        guide = self.project / "AGENTS.md"
        guide.write_text("local guide", encoding="utf-8")
        self.run_cli("setup_plugin.py", "--target", "codex", "--apply", ok=False)
        self.assertFalse((self.project / ".codex").exists())

        self.run_cli("setup_plugin.py", "--target", "codex", "--roles-only", "--apply")
        self.assertEqual(guide.read_text(encoding="utf-8"), "local guide")
        self.assertEqual(len(list((self.project / ".codex/agents").glob("*.toml"))), 0)

    def test_symlink_redirect_rejected(self):
        with TemporaryDirectory() as outside:
            try:
                (self.project / ".codex").symlink_to(outside, target_is_directory=True)
            except OSError:
                self.skipTest("Symlinks unavailable")
            self.run_cli("setup_plugin.py", "--target", "codex", "--init", "--yes", "--apply", ok=False)
            self.assertFalse((self.project / "AGENTS.md").exists())
            self.assertFalse(list(Path(outside).iterdir()))

    def test_install_all_targets(self):
        self.run_cli("setup_plugin.py", "--target", "all", "--output-mode", "neutral", "--init", "--yes", "--apply")
        for expected in (
            "AGENTS.md",
            "CLAUDE.md",
            "GEMINI.md",
            ".github/copilot-instructions.md",
            ".windsurf/rules/hawkins.md",
            ".cursor/rules/hawkins-middleman.mdc",
            ".opencode/agents/dustin.md",
            ".hawkins/mcp_server.py",
        ):
            self.assertTrue((self.project / expected).is_file(), f"Missing {expected}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
