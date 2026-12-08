"""CLI entrypoint (`hawkins` bin) for HAWKINS setup, diagnostics, and prompt routing.

Python 3.10+, standard library only.
"""
from __future__ import annotations

import sys

from core.schema import ROOT
from core.translator import main as translator_main
import setup_plugin


def _ensure_bundle_root() -> None:
    if not (ROOT / "workflow.json").is_file() or not (ROOT / "AGENTS.md").is_file():
        raise SystemExit(
            "HAWKINS workflow assets were not found alongside the installed package. "
            "Install from a cloned checkout in editable mode: pip install -e /path/to/HAWKINS"
        )


def _has_project_arg(args: list[str]) -> bool:
    skip_next = False
    for arg in args:
        if skip_next:
            skip_next = False
            continue
        if arg in {"--target", "--output-mode", "--answers", "--context-dir"}:
            skip_next = True
            continue
        if arg.startswith("-"):
            continue
        return True
    return False


def _print_help() -> int:
    print(
        "usage: hawkins [project] [--init] [--yes] [--refresh] [--apply | --dry-run] [options]\n"
        "       hawkins init [options]\n"
        "       hawkins --global --target codex,claude [--apply]\n"
        "       hawkins doctor [--target TARGETS]\n"
        '       hawkins translate "<prompt>" [--format json|markdown]\n\n'
        "Examples:\n"
        "  hawkins --init                  Run interactive setup Q&A in current directory\n"
        "  hawkins --init --yes            Quick setup with detected defaults\n"
        "  hawkins --init --refresh        Update an existing .hawkins.md via Q&A\n"
        "  hawkins --init --context-dir DIR  Keep context outside the project\n"
        "  hawkins --doctor --target all   Inspect setup health without writing\n\n"
        "Run `hawkins --setup-help` for all setup flags."
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    raw = list(sys.argv[1:] if argv is None else argv)
    _ensure_bundle_root()

    if not raw or raw in (["-h"], ["--help"], ["help"]):
        return _print_help()
    if raw == ["--setup-help"]:
        return setup_plugin.main(["--help"])
    if raw[0] == "translate":
        return translator_main(raw[1:])
    if raw[0] == "init":
        raw = ["--init", *raw[1:]]
    elif raw[0] == "doctor":
        raw = ["--doctor", *raw[1:]]

    dry_run = "--dry-run" in raw
    if dry_run and "--apply" in raw:
        print("error: --dry-run and --apply cannot be used together", file=sys.stderr)
        return 2
    filtered = [item for item in raw if item != "--dry-run"]
    if not _has_project_arg(filtered) and "--global" not in filtered:
        filtered = [".", *filtered]

    is_init = "--init" in filtered
    if is_init and "--yes" in filtered and not dry_run and "--apply" not in filtered:
        filtered = [*filtered, "--apply"]

    confirm_apply = is_init and not dry_run and "--apply" not in filtered and "--doctor" not in filtered
    return setup_plugin.main(filtered, confirm_apply=confirm_apply)


if __name__ == "__main__":
    raise SystemExit(main())
