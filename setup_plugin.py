"""Install the agent-agnostic HAWKINS plugin into an existing project.

Python 3.10+, standard library only. Preview-only by default; pass --apply to write.
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import shutil
import tempfile

from core.adapters import SUPPORTED_TARGETS, render_targets
from core.schema import ROOT, SPECIALISTS

LEGACY = {
    "AGENTS.md": "2f115b784f8bffc63b03854a320e548f123448722f902c8f03b80534b83e7d7e",
    ".codex/agents/edna_mode.toml": "406462e8715d7845083ca236c2fa2af602c2b426e23bd9c807bcbdd463cd4759",
    ".codex/agents/hiro_hamada.toml": "dc833fc000fec807e4ff4a2a9167b6c8c0f6ef3fd774c48068edfe0d2f24e838",
    ".codex/agents/velma_dinkley.toml": "f6c1f1e6ae2bb04ed9ceeab5a973e9b0ebe4d81e72f58d953e0060072a38167d",
    ".codex/agents/wall_e.toml": "826e8ed887acd5fe50646cecc0413b1118ff35ee091e74615661d05ec314da2a",
}

PREVIOUS = {
    "AGENTS.md": "055e7a099c37d9690b0a374d4f7ffa46eba1983e5b3d4724390aa6f0640668b6",
    ".codex/agents/dustin.toml": "33dd25d1b9b75af809bb160379f336e9458fce7a7b5f9a4fc850801851593d78",
    ".codex/agents/max.toml": "2f9b700fc84047e340a50620af5bc0044fd0d06aa8a90e3b9fe4f7f752e901c2",
    ".codex/agents/nancy.toml": "9bdab19498d22bc4357e871e8b4add836174fb93c968f5e9c2ffc0f0ce4c7764",
    ".codex/agents/robin.toml": "d72bbeabf69b03dccd6cd6aed38ef514e2a8a226423bd9358b8ced6878050b4e",
}

ROLES = {k: v.description for k, v in SPECIALISTS.items()}


def rel_parents(project: Path, rel: Path) -> list[Path]:
    return [project / p for p in rel.parents if p != Path(".")]


def _is_redirected(project: Path, rel: Path) -> bool:
    path = project / rel
    if any(
        p.is_symlink() or getattr(p, "is_junction", lambda: False)()
        for p in [path, *rel_parents(project, rel)]
    ):
        return True
    try:
        return not path.resolve().is_relative_to(project)
    except OSError:
        return True


def parse_target_list(raw: str) -> list[str]:
    items = [item.strip().lower() for item in raw.split(",") if item.strip()]
    if not items:
        raise argparse.ArgumentTypeError("Specify at least one target.")
    valid = set(SUPPORTED_TARGETS) | {"all"}
    for item in items:
        if item not in valid:
            raise argparse.ArgumentTypeError(
                f"Unknown target '{item}'. Choose from: {', '.join(SUPPORTED_TARGETS)}, all"
            )
    return items


def main(argv: list[str] | None = None, *, default_target: str = "universal") -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="existing project root")
    parser.add_argument(
        "--target",
        type=parse_target_list,
        default=parse_target_list(default_target),
        help=(
            "comma-separated target harnesses: "
            f"{', '.join(SUPPORTED_TARGETS)}, all (default: {default_target})"
        ),
    )
    parser.add_argument(
        "--output-mode",
        choices=("adaptive", "neutral", "themed"),
        default="adaptive",
        help="output voice policy for prompts without Hawkins references (default: adaptive)",
    )
    parser.add_argument(
        "--apply", action="store_true", help="create missing files after checking conflicts"
    )
    parser.add_argument(
        "--roles-only",
        action="store_true",
        help="skip root instruction guide (AGENTS.md / CLAUDE.md / GEMINI.md / etc.) after a manual merge",
    )
    parser.add_argument(
        "--upgrade",
        action="store_true",
        help="back up and replace an unchanged original HAWKINS or Storyboard Crew installation",
    )
    args = parser.parse_args(argv)

    if args.upgrade and args.roles_only:
        parser.error("Choose either --upgrade or --roles-only")

    project = args.project.resolve(strict=True)
    if not project.is_dir():
        parser.error("Choose a directory")

    files = render_targets(
        args.target,
        output_mode=args.output_mode,
        include_guide=not args.roles_only,
    )

    pending: list[tuple[Path, str | bytes]] = []
    conflicts: list[Path] = []
    guide = project / "AGENTS.md"
    previous = LEGACY
    if args.upgrade and guide.is_file() and not guide.is_symlink():
        if hashlib.sha256(guide.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == PREVIOUS["AGENTS.md"]:
            previous = PREVIOUS
    legacy = [Path(key) for key in previous]

    if args.upgrade:
        for rel in legacy:
            old = project / rel
            if (
                _is_redirected(project, rel)
                or not old.is_file()
                or hashlib.sha256(old.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != previous[rel.as_posix()]
            ):
                parser.error(
                    f"Legacy file missing, redirected or modified: {rel}. Merge manually. No writes."
                )
            print("Back up", rel)

    for rel, content in files.items():
        if args.upgrade and rel in legacy:
            pending.append((project / rel, content))
            print("Replace", rel)
            continue
        path = project / rel
        if _is_redirected(project, rel):
            conflicts.append(rel)
        elif path.exists():
            expected = content if isinstance(content, bytes) else content.encode("utf-8")
            if not path.is_file() or path.read_bytes().replace(b"\r\n", b"\n") != expected:
                conflicts.append(rel)
            else:
                print("Unchanged", rel)
        elif any(p.exists() and not p.is_dir() for p in rel_parents(project, rel)):
            conflicts.append(rel)
        else:
            pending.append((path, content))
            print("New", rel)

    if conflicts:
        for rel in conflicts:
            print("Conflict", rel)
        parser.error("No files written. Review conflicts and merge manually. See README.md.")

    if not args.apply:
        print("Preview only. Add --apply to install.")
        return 0

    moved: list[tuple[Path, Path]] = []
    created: list[Path] = []
    try:
        if args.upgrade:
            backup = Path(tempfile.mkdtemp(prefix="hawkins-backup-", dir=project.parent))
            print("Backup", backup, flush=True)
            for rel in legacy:
                target_backup = backup / rel
                target_backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(project / rel), str(target_backup))
                moved.append((target_backup, project / rel))
        for path, content in pending:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb" if isinstance(content, bytes) else "x", **({} if isinstance(content, bytes) else {"encoding": "utf-8", "newline": "\n"})) as stream:
                created.append(path)
                stream.write(content)
    except (OSError, KeyboardInterrupt):
        for path in reversed(created):
            path.unlink(missing_ok=True)
        for saved, original in reversed(moved):
            if not original.exists() and not original.is_symlink():
                shutil.move(str(saved), str(original))
        raise

    print("Created", len(pending), "files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
