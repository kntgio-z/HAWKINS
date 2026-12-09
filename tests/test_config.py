"""Optional integration choices preserve core safety and honest capability reports."""
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from core.capabilities import probe, task_reviews
from core.config import load_config, validate_config
from core.translator import translate_prompt


class ConfigTests(unittest.TestCase):
    def action(self, result, companion, feature):
        return next(row for row in result.integrations["features"]
                    if (row["companion"], row["feature"]) == (companion, feature))

    def test_missing_config_defaults_and_false_are_preserved(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertTrue(load_config(root)["enabled"])
            (root / ".hawkins").mkdir()
            (root / ".hawkins/config.json").write_text(json.dumps({"enabled": False}), encoding="utf-8")
            self.assertFalse(load_config(root)["enabled"])
            result = translate_prompt("Add an end-to-end test for the API response parser")
            self.assertEqual([row.role_id for row in result.assignments], ["nancy"])
            self.assertTrue(self.action(result, "ponytail", "code")["selected"])
            self.assertFalse(self.action(result, "ponytail", "debt")["selected"])

    def test_disable_hierarchy_and_restore(self):
        prompt = "ponytail review this API change"
        configs = [
            {"enabled": False, "companions": {"ponytail": {"features": {"review": True}}}},
            {"cases": {"review_audit": False}},
            {"companions": {"ponytail": {"enabled": False}}},
            {"companions": {"ponytail": {"features": {"review": False}}}},
            {"companions": {"ponytail": {"level": "off"}}},
        ]
        for settings in configs:
            with self.subTest(settings=settings):
                result = translate_prompt(prompt, config=settings)
                self.assertFalse(self.action(result, "ponytail", "review")["selected"])
                self.assertIn("disabled" if "level" not in str(settings) else "off",
                              self.action(result, "ponytail", "review")["reason"])
                self.assertTrue(all(row.read_only for row in result.assignments))
        self.assertTrue(self.action(translate_prompt(prompt), "ponytail", "review")["selected"])

    def test_per_case_off_does_not_disable_other_case(self):
        config = {"cases": {"tests_only": False}}
        tests = translate_prompt("Add an end-to-end test for the API response parser", config=config)
        self.assertEqual([row.role_id for row in tests.assignments], ["hopper"])
        feature = translate_prompt("Build an API feature", config=config)
        self.assertTrue(self.action(feature, "ponytail", "code")["selected"])

    def test_invalid_keys_and_types_have_actionable_errors(self):
        for value, error in (
            ([], "config must be an object"), ({"enabled": "false"}, "enabled must be true or false"),
            ({"cases": {"typo": False}}, "Unknown cases setting: typo"),
            ({"companions": {"ponytail": {"features": {"revue": True}}}}, "revue"),
            ({"companions": {"ponytail": {"level": "cheap"}}}, "lite, full, ultra or off"),
            ({"models": {"task": ""}}, "nonempty model name"),
            ({"models": {"subtasks": {"unknown": "a"}}}, "models.subtasks"),
        ):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, error):
                validate_config(value)

    def test_bad_json_does_not_leak_contents(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".hawkins").mkdir()
            (root / ".hawkins/config.json").write_text('private malformed', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "JSON at line 1, column 1") as failure:
                load_config(root)
            self.assertNotIn("private", str(failure.exception))
            (root / ".hawkins/config.json").write_text("null", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "config must be an object"):
                load_config(root)
            self.assertTrue(validate_config(None)["enabled"])

    def test_redirected_config_rejected_without_native_junction_helper(self):
        with TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            project, outside = base / "project", base / "outside"
            project.mkdir()
            outside.mkdir()
            (outside / "config.json").write_text('{"enabled": false}', encoding="utf-8")
            # Both an external target and an internal redirect violate the ordinary-file policy.
            for target in (outside, project / "settings"):
                if target != outside:
                    target.mkdir()
                    (target / "config.json").write_text('{"enabled": false}', encoding="utf-8")
                link = project / ".hawkins"
                if os.name == "nt":
                    subprocess.run(["cmd", "/d", "/c", "mklink", "/J", str(link), str(target)],
                                   check=True, capture_output=True)
                else:
                    link.symlink_to(target, target_is_directory=True)
                try:
                    self.assertEqual(link.resolve(), target)
                    with self.subTest(target=target), patch.object(Path, "is_junction", return_value=False, create=True):
                        with self.assertRaisesRegex(ValueError, "config path"):
                            load_config(project)
                finally:
                    if os.name == "nt":
                        link.rmdir()
                    else:
                        link.unlink()

    def test_symlinked_config_file_is_rejected(self):
        if os.name == "nt":
            self.skipTest("Directory junction fallback is exercised separately on Windows")
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / ".hawkins").mkdir()
            target = root / "settings.json"
            target.write_text('{"enabled": false}', encoding="utf-8")
            (root / ".hawkins/config.json").symlink_to(target)
            with self.assertRaisesRegex(ValueError, "config path"):
                load_config(root)

    def test_ordinary_ui_assessments_and_cross_functional_work(self):
        for prompt, feature in (("Critique the checkout UI", "critique"),
                                ("Review the checkout UI", "critique"),
                                ("Audit accessibility of checkout form", "audit"),
                                ("Plan how to improve checkout UI", "shape")):
            with self.subTest(prompt=prompt):
                result = translate_prompt(prompt)
                action = self.action(result, "impeccable", feature)
                self.assertTrue(action["selected"])
                self.assertEqual(action["permission"], "read-only")
                self.assertFalse(self.action(result, "impeccable", "polish")["selected"])
                self.assertFalse(self.action(result, "ponytail", "review")["selected"])
        result = translate_prompt("Build end-to-end API UI auth feature")
        self.assertTrue(self.action(result, "impeccable", "new-work")["selected"])
        result = translate_prompt("Build API UI feature with security review")
        self.assertTrue(self.action(result, "impeccable", "new-work")["selected"])
        self.assertFalse(self.action(result, "impeccable", "critique")["selected"])
        for prompt in ("Add integration tests for API auth and UI", "Update docs only for API UI"):
            result = translate_prompt(prompt)
            self.assertFalse(any(row["selected"] for row in result.integrations["features"]
                                 if row["companion"] == "impeccable"))
        result = translate_prompt("Critique the checkout UI", config={
            "companions": {"impeccable": {"features": {"critique": False}}}})
        self.assertFalse(self.action(result, "impeccable", "critique")["selected"])
        self.assertFalse(self.action(result, "impeccable", "polish")["selected"])

    def test_dynamic_inventory_respects_installed_version_and_aliases(self):
        with TemporaryDirectory() as tmp, patch.dict(os.environ, {}, clear=True):
            root = Path(tmp)
            with patch.object(Path, "home", return_value=root / "user"):
                directory = root / ".claude/skills/impeccable"
                directory.mkdir(parents=True)
                (directory / "SKILL.md").write_text(
                    "---\nname: impeccable\n---\n## Commands\n"
                    "| `init` | Build | text |\n| `audit [target]` | Evaluate | text |\n"
                    "| `craft [feature]` | Build | Deprecated alias |\n"
                    "| `future-command [target]` | Refine | text |\n"
                    "`teach` aliases `init`. Read [new work](reference/new-work.md).\n", encoding="utf-8")
                registry = probe(root, "claude")
                features = registry["inventory"]["impeccable"]["features"]
                self.assertEqual(set(features), {"init", "audit", "future-command", "teach", "craft", "new-work"})
                self.assertEqual(registry["inventory"]["impeccable"]["aliases"], {"teach": "init", "craft": "new-work"})
                result = translate_prompt("impeccable generate UI variants", registry=registry)
                self.assertEqual(self.action(result, "impeccable", "generate")["availability"], "unavailable")
                self.assertFalse(self.action(result, "impeccable", "generate")["executed"])
                settings = {"companions": {"impeccable": {"features": {"future-command": False}}}}
                result = translate_prompt("impeccable future-command UI", config=settings, registry=registry)
                self.assertFalse(self.action(result, "impeccable", "future-command")["selected"])

    def test_read_only_cannot_select_mutating_ui_action(self):
        result = translate_prompt("impeccable polish UI, read-only")
        action = self.action(result, "impeccable", "polish")
        self.assertFalse(action["selected"])
        self.assertIn("read-only", action["reason"])
        self.assertTrue(all(row.read_only for row in result.assignments))

    def test_explicit_ponytail_levels_and_owners(self):
        for level in ("lite", "full", "ultra", "off"):
            with self.subTest(level=level):
                result = translate_prompt(f"$ponytail:ponytail {level} Add a test for API")
                action = self.action(result, "ponytail", "code")
                self.assertEqual(action["level"], level)
                self.assertEqual(action["requested_level"], level)
                self.assertEqual(action["selected"], level != "off")
                self.assertEqual(action["owner"], "nancy")
                self.assertFalse(action["executed"])
        result = translate_prompt("/ponytail full Build API", config={"enabled": False})
        self.assertFalse(self.action(result, "ponytail", "code")["selected"])
        for feature, owner in (("review", "nancy"), ("audit", "nancy"), ("debt", "nancy"),
                               ("help", "robin"), ("gain", "hopper")):
            result = translate_prompt("/ponytail-" + feature)
            self.assertEqual(self.action(result, "ponytail", feature)["owner"], owner)
            self.assertTrue(all(role.read_only for role in result.assignments))
            self.assertEqual([role.role_id for role in result.assignments], [owner])
            self.assertEqual([(row["companion"], row["feature"]) for row in result.integrations["features"]
                              if row["selected"]], [("ponytail", feature)])
        for feature, owner in (("audit", "nancy"), ("critique", "hopper"), ("shape", "mike")):
            result = translate_prompt("/impeccable " + feature)
            self.assertTrue(all(role.read_only for role in result.assignments))
            self.assertEqual([role.role_id for role in result.assignments], [owner])
            self.assertFalse(self.action(result, "ponytail", "review")["selected"])
        self.assertTrue(all(role.read_only for role in translate_prompt("/ponytail").assignments))
        result = translate_prompt("/hawkins:dustin ponytail help")
        self.assertEqual([role.role_id for role in result.assignments], ["dustin"])

    def test_alias_does_not_bypass_disabled_action(self):
        result = translate_prompt("impeccable teach capture product context", config={
            "companions": {"impeccable": {"features": {"init": False, "teach": True}}}})
        self.assertFalse(self.action(result, "impeccable", "teach")["selected"])
        result = translate_prompt("impeccable craft Build checkout UI", config={
            "companions": {"impeccable": {"features": {"new-work": False, "craft": True}}}})
        self.assertFalse(self.action(result, "impeccable", "craft")["selected"])

    def test_each_protocol_and_category_keeps_safety_with_global_off(self):
        cases = (
            ("Build an end-to-end API UI auth feature", "the_party", "feature"),
            ("Trace stale state in API", "the_upside_down", "application_bug"),
            ("Production outage in API", "code_red", "incident"),
            ("Review this PR for API auth", "the_gate", "review_audit"),
            ("Benchmark API using synthetic data", "hawkins_lab", "experiment"),
            ("Prepare a structured handoff between backend and QA", "walkie_talkie", "feature"),
            ("Fix responsive UI", "focused_delivery", "ui_accessibility"),
            ("Update docs only", "focused_delivery", "documentation"),
            ("Refactor API", "focused_delivery", "refactor_performance"),
            ("Plan how to add API", "focused_delivery", "requirements_planning"),
            ("Fix authorization checks", "focused_delivery", "access_privacy"),
            ("Fix CI pipeline", "focused_delivery", "ci_release"),
        )
        for prompt, protocol, category in cases:
            with self.subTest(prompt=prompt):
                regular = translate_prompt(prompt)
                result = translate_prompt(prompt, config={"enabled": False})
                self.assertEqual((regular.protocol_id, regular.request_category), (protocol, category))
                self.assertEqual(result.execution_posture, regular.execution_posture)
                self.assertEqual([row.role_id for row in result.assignments], ["hopper"])
                self.assertFalse(any(row["selected"] for row in result.integrations["features"]))

    def test_disabling_reports_never_erases_blockers(self):
        state = {"config": {"enabled": False}, "reviews": ["ui", "review", "debt"],
                 "evidence": [], "previous_evidence": [],
                 "registry": {"capabilities": {"impeccable": "available", "ponytail": "available"}, "tools": {}}}
        self.assertEqual(task_reviews(state), {})
        state["previous_evidence"] = [{"source": "review", "outstanding": ["leaks tenant data"]}]
        self.assertEqual(task_reviews(state), {"review": "available"})

    def test_polite_ui_assessments_share_read_only_intent(self):
        for prompt in ("Could you please critique the checkout UI?", "Please do a UX review of the checkout UI"):
            with self.subTest(prompt=prompt):
                result = translate_prompt(prompt)
                self.assertTrue(all(role.read_only for role in result.assignments))
                self.assertEqual(result.execution_posture, "read-only")
                self.assertTrue(self.action(result, "impeccable", "critique")["selected"])
                self.assertFalse(self.action(result, "ponytail", "code")["selected"])
        result = translate_prompt("Build API UI feature with security review")
        self.assertTrue(self.action(result, "impeccable", "new-work")["selected"])
        self.assertNotEqual(result.execution_posture, "read-only")


if __name__ == "__main__":
    unittest.main()
