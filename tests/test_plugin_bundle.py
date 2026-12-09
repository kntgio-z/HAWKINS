"""The installed plugin contains only its declared instructions and runtime."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from scripts.build_plugin import (
    build, ROOT, SOURCES, RUNTIME_ENTRY, RUNTIME_SOURCES, MANIFESTS, LAUNCHER,
)

PLUGIN_FILES = set(SOURCES + RUNTIME_SOURCES + MANIFESTS) | {RUNTIME_ENTRY}


class PluginBundleTests(unittest.TestCase):
    def fixture(self, folder):
        root = Path(folder)
        for rel in set(SOURCES) | set(RUNTIME_SOURCES):
            dest = root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes((ROOT / rel).read_bytes())
        for rel in MANIFESTS:
            dest = root / "plugins/hawkins" / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes((ROOT / "plugins/hawkins" / rel).read_bytes())
        return root

    def test_committed_payload_is_current_and_self_contained(self):
        build(check=True)
        bundle = ROOT / "plugins/hawkins"
        files = {p.relative_to(bundle) for p in bundle.rglob("*") if p.is_file()}
        self.assertEqual(files, PLUGIN_FILES)
        self.assertEqual(len(files), len(PLUGIN_FILES))
        interface = json.loads((bundle / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))["interface"]
        for field in ("logo", "logoDark", "composerIcon"):
            asset = (bundle / interface[field]).resolve()
            self.assertTrue(asset.is_relative_to(bundle.resolve()))
            self.assertEqual(asset.read_bytes(), (ROOT / "assets/hawkins-logo.png").read_bytes())
        for manifest in MANIFESTS:
            self.assertFalse((ROOT / manifest).exists())
        self.assertEqual(
            list(bundle.rglob("SKILL.md")),
            [bundle / "skills/hawkins/SKILL.md"],
        )
        self.assertTrue((bundle / "skills/hawkins/reference/setup.md").is_file())

    def test_built_package_exposes_one_skill_and_can_initialize_a_project(self):
        with TemporaryDirectory() as folder, TemporaryDirectory() as project:
            root = self.fixture(folder)
            build(root)
            bundle = root / "plugins/hawkins"
            for manifest in MANIFESTS:
                data = json.loads((bundle / manifest).read_text(encoding="utf-8"))
                self.assertEqual(list((bundle / data["skills"]).rglob("SKILL.md")),
                                 [bundle / "skills/hawkins/SKILL.md"])
            result = subprocess.run(
                [sys.executable, "-I", str(bundle / RUNTIME_ENTRY),
                 "init", "--yes", "--target", "codex"],
                cwd=project, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            installed = Path(project) / ".agents/skills/hawkins/SKILL.md"
            self.assertTrue(installed.is_file())
            build(root, check=True)

    def test_build_ignores_unrelated_repository_files_and_detects_drift(self):
        with TemporaryDirectory() as folder:
            root = self.fixture(folder)
            for name in ("benchmarks/zero.json", "tests/private.py", "core/internal.py", ".env"):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("not part of plugin", encoding="utf-8")
            build(root)
            build(root, check=True)
            bundle = root / "plugins/hawkins"
            self.assertEqual({p.relative_to(bundle) for p in bundle.rglob("*") if p.is_file()}, PLUGIN_FILES)
            (root / "skills/hawkins/SKILL.md").write_text("changed", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "stale"):
                build(root, check=True)
            build(root)
            build(root, check=True)
            (bundle / "skills/hawkins/SKILL.md").unlink()
            with self.assertRaisesRegex(ValueError, "missing or stale"):
                build(root, check=True)
            build(root)
            build(root, check=True)

    def test_extra_payload_file_aborts_without_deleting_or_syncing(self):
        with TemporaryDirectory() as folder:
            root = self.fixture(folder)
            build(root)
            bundle = root / "plugins/hawkins"
            original = (bundle / "AGENTS.md").read_bytes()
            (root / "AGENTS.md").write_text("changed", encoding="utf-8")
            extra = bundle / "private.txt"
            extra.write_text("keep", encoding="utf-8")
            for check in (False, True):
                with self.subTest(check=check), self.assertRaisesRegex(ValueError, "Unexpected plugin content"):
                    build(root, check=check)
                self.assertEqual(extra.read_text(encoding="utf-8"), "keep")
                self.assertEqual((bundle / "AGENTS.md").read_bytes(), original)

    def test_launcher_accepts_lf_and_crlf_but_rejects_content_drift(self):
        with TemporaryDirectory() as folder:
            root = self.fixture(folder)
            build(root)
            launcher = root / "plugins/hawkins" / RUNTIME_ENTRY
            for newline in (b"\n", b"\r\n"):
                with self.subTest(newline=newline):
                    launcher.write_bytes(LAUNCHER.replace(b"\n", newline))
                    build(root, check=True)
                    launcher.write_bytes(launcher.read_bytes().replace(b"SystemExit", b"RuntimeError"))
                    with self.assertRaisesRegex(ValueError, "missing or stale"):
                        build(root, check=True)

    def test_other_payloads_keep_byte_comparisons(self):
        with TemporaryDirectory() as folder:
            root = self.fixture(folder)
            for rel in (Path("workflow.py"), Path("assets/hawkins-logo.png")):
                with self.subTest(rel=rel):
                    (root / rel).write_bytes(b"synthetic\npayload\n")
                    build(root)
                    (root / "plugins/hawkins" / rel).write_bytes(b"synthetic\r\npayload\r\n")
                    with self.assertRaisesRegex(ValueError, "missing or stale"):
                        build(root, check=True)

    def test_redirected_payload_is_rejected(self):
        with TemporaryDirectory() as folder, TemporaryDirectory() as outside:
            root = self.fixture(folder)
            build(root)
            target = root / "plugins/hawkins/AGENTS.md"
            target.unlink()
            try:
                target.symlink_to(Path(outside) / "AGENTS.md")
            except OSError:
                self.skipTest("Host does not permit symlink creation")
            for check in (False, True):
                with self.subTest(check=check), self.assertRaisesRegex(ValueError, "Redirected path"):
                    build(root, check=check)
            self.assertEqual(list(Path(outside).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
