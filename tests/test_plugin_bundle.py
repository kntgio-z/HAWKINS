"""The installed plugin contains only its declared instructions and runtime."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.build_plugin import (
    build, ROOT, SOURCES, RUNTIME_ROOT, RUNTIME_SOURCES, MANIFESTS, ROLES,
)

PLUGIN_FILES = set(SOURCES + MANIFESTS) | {RUNTIME_ROOT / rel for rel in RUNTIME_SOURCES}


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
        for role in ROLES:
            skill = bundle / "skills" / role / "SKILL.md"
            canonical = (skill.parent / "../../AGENTS.md").resolve()
            self.assertTrue(canonical.is_file())
            self.assertTrue(canonical.is_relative_to(bundle.resolve()))
        self.assertTrue((bundle / "skills/hawkins/reference/setup.md").is_file())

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
            (root / "skills/nancy/SKILL.md").write_text("changed", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "stale"):
                build(root, check=True)
            build(root)
            build(root, check=True)
            (bundle / "skills/nancy/SKILL.md").unlink()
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
