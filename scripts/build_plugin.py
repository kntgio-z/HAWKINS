"""Sync the allowlisted plugin bundle; --check rejects drift or extra files."""
from __future__ import annotations

import argparse
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = (Path("AGENTS.md"), Path("assets/hawkins-logo.png"), Path("skills/hawkins/SKILL.md"),
           Path("skills/hawkins/reference/setup.md"), Path("docs/companion-review.md"))
RUNTIME_SOURCES = (
    Path("workflow.json"), Path("workflow.py"), Path("hawkins_cli.py"),
    Path("setup_plugin.py"), Path("mcp_server.py"),
    *(Path("core") / name for name in (
        "__init__.py", "adapters.py", "capabilities.py", "config.py", "models.py", "context_sizes.py",
        "context.py", "evidence.py", "redaction.py", "schema.py", "setup_qa.py", "translator.py",
    )),
)
RUNTIME_ENTRY = Path("skills/hawkins/runtime/hawkins_cli.py")
# Keep the documented skill-relative command while sharing the package's data files.
LAUNCHER = b"""from pathlib import Path
import sys

if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
    from hawkins_cli import main
    raise SystemExit(main())
"""
MANIFESTS = (Path(".codex-plugin/plugin.json"), Path(".claude-plugin/plugin.json"))


def safe_path(root: Path, relative: Path) -> Path:
    path = root / relative
    for part in (path, *path.parents):
        if part.is_symlink() or getattr(part, "is_junction", lambda: False)():
            raise ValueError(f"Redirected path is not allowed: {path}")
        if part == root:
            break
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"Path leaves its root: {path}")
    return path


def build(root: Path = ROOT, *, check: bool = False) -> None:
    root = root.resolve()
    bundle = safe_path(root, Path("plugins/hawkins"))
    allowed = set(SOURCES + RUNTIME_SOURCES + MANIFESTS) | {RUNTIME_ENTRY}
    directories = {p for rel in allowed for p in rel.parents if p != Path(".")}
    for current, dirs, files in os.walk(bundle, followlinks=False):
        for name in dirs + files:
            rel = (Path(current) / name).relative_to(bundle)
            path = safe_path(bundle, rel)
            if rel not in (directories if path.is_dir() else allowed):
                raise ValueError(f"Unexpected plugin content; remove or relocate it manually: {rel}")
    for rel in MANIFESTS:
        if not safe_path(bundle, rel).is_file():
            raise ValueError(f"Missing canonical manifest: {rel}")
    contents = {rel: safe_path(root, rel).read_bytes() for rel in SOURCES + RUNTIME_SOURCES}
    contents[RUNTIME_ENTRY] = LAUNCHER
    for rel, content in contents.items():
        destination = safe_path(bundle, rel)
        if check:
            actual = destination.read_bytes() if destination.is_file() else None
            if rel == RUNTIME_ENTRY and actual is not None:
                actual = actual.replace(b"\r\n", b"\n")
            if actual != content:
                raise ValueError(f"Plugin copy is missing or stale: {rel}; run scripts/build_plugin.py")
        else:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(content)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    try:
        build(check=args.check)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")
    print("Plugin payload checked." if args.check else "Plugin payload updated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
