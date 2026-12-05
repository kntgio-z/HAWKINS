"""Backwards-compatible Codex installer wrapper for HAWKINS.

Delegates to setup_plugin.py with --target codex by default.
"""
from __future__ import annotations

from core.adapters import render_codex
from core.schema import ROOT, SPECIALISTS
from setup_plugin import LEGACY, PREVIOUS, main as plugin_main

ROLES = {k: v.description for k, v in SPECIALISTS.items()}


def render(output_mode: str = "adaptive"):
    """Yield (Path, toml_content) pairs for the 7 Codex specialist profiles."""
    files = render_codex(output_mode=output_mode, include_guide=False)
    for path, content in files.items():
        yield path, content


def main(argv: list[str] | None = None) -> int:
    return plugin_main(argv, default_target="codex")


if __name__ == "__main__":
    raise SystemExit(main())
