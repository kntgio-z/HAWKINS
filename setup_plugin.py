"""Install the agent-agnostic HAWKINS workflow into an existing project.

Python 3.10+, standard library only. Preview-only by default; pass --apply to write.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path
import shutil
import sys
import tempfile

from core.adapters import SUPPORTED_TARGETS, render_bootstrap_skills, render_global_skills, render_targets
from core.capabilities import probe
from core.context import CONTEXT_FILENAME, context_destination, resolve_context
from core.redaction import DiagnosticParser, sanitize
from core.schema import ROOT, SPECIALISTS
from core.setup_qa import effective_targets, render_hawkins_md, run_interactive_qa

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

# SHA-256 of LF-normalized global files from b386cbf and the 41e0cfa0 adaptive install.
GLOBAL_PREVIOUS = {
    "SKILL.md": {
        "9fd17c5f1f281c5dd36a9587faec875219392204957232445ce17eea5e19f468",
        "d3475821232b892a432109ba01ccf276c5267ffd50ca655a8ddd08a0a0a46f96",
        "1575dc89c15a18bd5ebd514cb1c630a134a02787acf5df5f0c482f6217642fa2",
        "689886726efd4d263adaf4754b09867c0ce43c91473ccc50948c59d8c7a77942",
    },
    "setup.md": {
        "1227bf5c95afbb13867c484eae58e5d873f83bf5b9d53d6e3380935918ea1cbe",
        "4dfa3ffb3e4db4e011cbcfc58cc8eea69e39a8035c1968c93806f26ed289c212",
    },
    "AGENTS.md": {
        "1e690223ebc3df2275f9e0901f38b6a7001183b7d3b99074f06ff01137c112d1",
        "24efb3d616899634565a774d73dccf4587420950d8403af449f46bf5a5b8cbb8",
        "a105dfdd996f32cf11e198a6bfb5848b66140519dfe0e3211809efc8e3dfc5bd",
    },
}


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


def global_file_states(home, targets, output_mode):
    variants = {mode: render_global_skills(targets, mode) for mode in ("adaptive", "neutral", "themed")}
    for rel, content in variants[output_mode].items():
        path = home / rel
        if _is_redirected(home, rel):
            state = "redirected"
        elif any(p.exists() and not p.is_dir() for p in rel_parents(home, rel)):
            state = "blocked"
        elif not path.exists():
            state = "missing"
        elif not path.is_file():
            state = "blocked"
        else:
            try:
                actual = path.read_bytes().replace(b"\r\n", b"\n")
            except OSError:
                yield rel, content, "unreadable"
                continue
            if actual == content.encode("utf-8"):
                state = "current"
            elif any(actual == files[rel].encode("utf-8") for files in variants.values()):
                state = "current (different output mode)"
            elif hashlib.sha256(actual).hexdigest() in GLOBAL_PREVIOUS.get(rel.name, ()):
                state = "upgradeable"
            else:
                state = "modified"
        yield rel, content, state


# npm-based hosts publish their version alongside their launcher. Inspect metadata
# without starting the host or activating its plugins.
CLI_PACKAGES = {"codex": "@openai/codex", "claude": "@anthropic-ai/claude-code",
                "gemini": "@google/gemini-cli", "opencode": "opencode-ai"}


def host_version(target):
    package = CLI_PACKAGES.get(target)
    launcher = shutil.which(target) if package else None
    if launcher:
        binary = Path(launcher).resolve()
        candidates = [binary.parent / "node_modules" / package / "package.json",
                      binary.parent.parent / "package.json",
                      binary.parent.parent / "lib/node_modules" / package / "package.json"]
        for path in candidates:
            try:
                metadata = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(metadata, dict) and metadata.get("name") == package:
                    version = metadata.get("version")
                    if isinstance(version, str) and re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][\w.+-]+)?", version):
                        return version + " detected; confirm adapter support in the host"
            except (OSError, ValueError):
                continue
    return "unavailable; check the version in the host's About screen or CLI"


def repository_health(project):
    try:
        result = subprocess.run(
            ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", "status",
             "--porcelain=v1", "--ignore-submodules=all"], cwd=project,
            env={**os.environ, "LC_ALL": "C"}, capture_output=True, timeout=10,
        )
    except FileNotFoundError:
        return "unavailable; install Git to inspect repository state", False
    except (OSError, subprocess.TimeoutExpired):
        return "failed; check Git access and retry", True
    if result.returncode == 0:
        return ("working tree has changes" if result.stdout else "working tree clean"), False
    if b"not a git repository" in result.stderr:
        return "unavailable; select a Git worktree to inspect changes", False
    return "failed; run git status in the project and check repository access", True


def doctor(project, targets):
    print("Scope: project diagnostics and adapter rendering. Installation integrity, native discovery and delegation are unverified.")
    repo, failed = repository_health(project)
    print("Git:", repo)
    print("Python:", sys.version.split()[0], "(requires 3.10+)")
    try:
        context = resolve_context(project)
    except ValueError as exc:
        print("Context: invalid;", sanitize(str(exc)))
        failed = True
    else:
        print("Context:", f"{context.path} ({context.source})" if context.path else "missing")
    selected = SUPPORTED_TARGETS if "all" in targets else dict.fromkeys(targets)
    for target in selected:
        try:
            render_targets([target])
        except (ValueError, OSError):
            print(target, "adapter failed; restore the manifest and bundled entrypoints")
            failed = True
        else:
            print(target, "adapter validated")
        print("Host version:", host_version(target))
        registry = probe(project, target)
        for name, status in registry["capabilities"].items():
            print(name, status)
        for notice in registry["notices"]:
            print(notice)
    return int(failed)


def main(
    argv: list[str] | None = None,
    *,
    default_target: str = "universal",
    confirm_apply: bool = False,
) -> int:
    try:
        return _install(argv, default_target, confirm_apply=confirm_apply)
    except OSError as exc:
        print(sanitize(str(exc)), file=sys.stderr)
        return 1


def _install(
    argv: list[str] | None,
    default_target: str,
    *,
    confirm_apply: bool = False,
) -> int:
    parser = DiagnosticParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("project", type=Path, nargs="?", help="existing project root (omit with --global)")
    parser.add_argument("--global", dest="global_install", action="store_true",
                        help="manage user-level codex or claude skills; doctor checks both by default")
    parser.add_argument(
        "--target",
        type=parse_target_list,
        default=None,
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
        "--init",
        action="store_true",
        help="run interactive setup Q&A, generate .hawkins.md, and prepare harness files",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="accept detected defaults during --init without prompting",
    )
    parser.add_argument(
        "--answers",
        type=Path,
        help="JSON file of prefilled setup Q&A answers for --init",
    )
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="replace an existing .hawkins.md file during --init (backs up the previous copy)",
    )
    parser.add_argument(
        "--context-dir",
        type=Path,
        help="read/write .hawkins.md in this directory; defaults to HAWKINS_CONTEXT_DIR",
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
        help="back up and replace recognized unmodified project or user-level files",
    )
    parser.add_argument("--doctor", action="store_true", help="report read-only setup diagnostics")
    args = parser.parse_args(argv)
    if args.global_install:
        if args.project is not None or any((args.init, args.yes, args.answers, args.refresh,
                                           args.roles_only, args.context_dir)):
            parser.error("--global cannot be combined with a project or project setup options")
        if args.doctor and args.target is None:
            args.target = ["codex", "claude"]
        if not args.target or any(target not in {"codex", "claude"} for target in args.target):
            parser.error("--global requires --target codex, claude, or codex,claude")
    elif args.project is None:
        parser.error("Specify a project directory, or use --global with --target")
    if args.doctor and (
        args.apply
        or args.upgrade
        or args.roles_only
        or args.init
        or args.yes
        or args.answers
        or args.refresh
    ):
        parser.error("--doctor cannot be combined with install options")

    if (args.yes or args.answers or args.refresh) and not args.init:
        parser.error("--yes, --answers, and --refresh require --init")
    if args.context_dir is not None and not args.init:
        parser.error("--context-dir requires --init")

    if args.upgrade and args.roles_only:
        parser.error("Choose either --upgrade or --roles-only")

    project = (Path.home() if args.global_install else args.project).resolve(strict=True)
    if not project.is_dir():
        parser.error("Choose a directory")
    cli_targets = args.target if args.target is not None else parse_target_list(default_target)
    if args.doctor and not args.global_install:
        return doctor(project, cli_targets)

    selected_targets = cli_targets
    selected_mode = args.output_mode
    hawkins_md: str | None = None
    external_context: Path | None = None
    if args.init:
        preset = None
        if args.answers is not None:
            try:
                raw_answers = json.loads(args.answers.read_text(encoding="utf-8"))
            except (OSError, ValueError) as exc:
                parser.error(f"Cannot read --answers JSON: {exc}")
            if not isinstance(raw_answers, dict):
                parser.error("--answers JSON must contain an object")
            preset = raw_answers
        qa_targets = args.target if args.target is not None else (
            cli_targets if default_target != "universal" else None
        )
        try:
            answers = run_interactive_qa(
                project,
                targets=qa_targets,
                output_mode=args.output_mode,
                accept_defaults=args.yes,
                preset=preset,
            )
        except (ValueError, EOFError) as exc:
            parser.error(f"Setup Q&A aborted: {exc}")
        selected_targets = effective_targets(answers)
        selected_mode = str(answers["output_mode"])
        hawkins_md = render_hawkins_md(answers)
        try:
            external_context = context_destination(project, args.context_dir)
        except ValueError as exc:
            parser.error(str(exc))

    try:
        if args.global_install:
            global_files = list(global_file_states(project, selected_targets, selected_mode))
            if args.doctor:
                for rel, _, state in global_files:
                    print(rel, state)
                return int(any(not state.startswith("current") for _, _, state in global_files))
            files = {}
        elif args.init:
            files = render_targets(
                selected_targets,
                output_mode=selected_mode,
                include_guide=not args.roles_only,
                include_skills=True,
            )
        else:
            files = render_bootstrap_skills(
                selected_targets, selected_mode, include_guide=not args.roles_only
            )
    except (ValueError, OSError) as exc:
        parser.error(f"Cannot render project files: {exc}")

    if hawkins_md is not None and external_context is None:
        files[Path(".hawkins.md")] = hawkins_md

    if args.global_install:
        print("User-level skill destination:", sanitize(str(project)))

    known_variants: dict[Path, list[bytes]] | None = None
    pending: list[tuple[Path, str | bytes]] = []
    replace_rel_paths: list[Path] = []
    external_replace = False
    conflicts: list[Path] = []
    guide = project / "AGENTS.md"
    previous = LEGACY
    if args.upgrade and not args.global_install and guide.is_file() and not guide.is_symlink():
        if hashlib.sha256(guide.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == PREVIOUS["AGENTS.md"]:
            previous = PREVIOUS
    legacy = [Path(key) for key in previous]

    if hawkins_md is not None and external_context is not None:
        expected = hawkins_md.encode("utf-8")
        if external_context.exists():
            if (
                not external_context.is_file()
                or external_context.is_symlink()
                or getattr(external_context, "is_junction", lambda: False)()
            ):
                conflicts.append(external_context)
            elif external_context.read_bytes().replace(b"\r\n", b"\n") != expected:
                if args.refresh:
                    external_replace = True
                    pending.append((external_context, hawkins_md))
                    print("Replace", sanitize(str(external_context)))
                else:
                    conflicts.append(external_context)
            else:
                print("Unchanged", sanitize(str(external_context)))
        elif any(parent.exists() and not parent.is_dir() for parent in external_context.parents):
            conflicts.append(external_context)
        else:
            pending.append((external_context, hawkins_md))
            print("New", sanitize(str(external_context)))

    if args.global_install:
        for rel, content, state in global_files:
            if state == "current":
                print("Unchanged", rel)
            elif state == "missing":
                print("New", rel)
                pending.append((project / rel, content))
            elif args.upgrade and state in ("upgradeable", "current (different output mode)"):
                print("Replace", rel)
                replace_rel_paths.append(rel)
                pending.append((project / rel, content))
            else:
                conflicts.append(rel)
    elif args.upgrade:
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
            replace_rel_paths.append(rel)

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
            actual = path.read_bytes() if path.is_file() else None
            if actual is not None and isinstance(content, str):
                actual = actual.replace(b"\r\n", b"\n")
            if actual != expected:
                is_known_variant = False
                if args.refresh and path.is_file():
                    if rel == Path(".hawkins.md"):
                        is_known_variant = True
                    else:
                        if known_variants is None:
                            known_variants = {}
                            for mode in ("adaptive", "neutral", "themed"):
                                variant_files = render_targets(
                                    selected_targets,
                                    output_mode=mode,
                                    include_guide=not args.roles_only,
                                    include_skills=True,
                                )
                                for v_rel, v_content in variant_files.items():
                                    raw = v_content if isinstance(v_content, bytes) else v_content.encode("utf-8")
                                    known_variants.setdefault(v_rel, []).append(raw)
                        is_known_variant = actual in known_variants.get(rel, ())
                if is_known_variant:
                    replace_rel_paths.append(rel)
                    pending.append((path, content))
                    print("Replace", rel)
                else:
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
        hint = " Pass --refresh with --init to replace .hawkins.md." if (
            args.init and not args.refresh and Path(".hawkins.md") in conflicts
        ) else ""
        parser.error(f"No files written. Review conflicts and merge manually. See README.md.{hint}")

    if not args.apply:
        if not confirm_apply:
            print("Preview only. Add --apply to install.")
            return 0
        if not pending:
            print("Already up to date. Call /hawkins (or $hawkins) in future sessions.")
            return 0
        try:
            reply = input("\nApply these changes now? [Y/n] > ").strip().lower()
        except EOFError:
            reply = "n"
        if reply not in {"", "y", "yes"}:
            print("Aborted. No files written.")
            return 0

    moved: list[tuple[Path, Path]] = []
    created: list[Path] = []
    try:
        if replace_rel_paths or external_replace:
            backup_dir = project if args.global_install else project.parent
            backup = Path(tempfile.mkdtemp(prefix="hawkins-backup-", dir=backup_dir))
            print("Backup", sanitize(str(backup)), flush=True)
            for rel in replace_rel_paths:
                target_backup = backup / rel
                target_backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(project / rel), str(target_backup))
                moved.append((target_backup, project / rel))
            if external_replace and external_context is not None:
                target_backup = backup / "external-context" / CONTEXT_FILENAME
                target_backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(external_context), str(target_backup))
                moved.append((target_backup, external_context))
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
    if args.init:
        print("Setup complete. In future sessions, call /hawkins (or $hawkins) in this project.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
