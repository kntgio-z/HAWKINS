"""Agent-agnostic target adapters for the HAWKINS plugin.

Generates idiomatic configuration and subagent files from the single AGENTS.md
source of truth for:
  - universal  (AGENTS.md + .hawkins/plugin.json)
  - codex      (AGENTS.md + .codex/agents/*.toml)
  - claude     (CLAUDE.md + .claude/agents/*.md + .claude/skills/hawkins-middleman/SKILL.md + .claude-plugin/plugin.json)
  - cursor     (.cursor/rules/hawkins-middleman.mdc + .cursor/rules/hawkins-specialists.mdc + .cursor/agents/*.md)
  - gemini     (GEMINI.md + .gemini/agents/*.md)
  - copilot    (.github/copilot-instructions.md + .github/agents/*.agent.md)
  - opencode   (AGENTS.md + .opencode/agents/*.md)
  - windsurf   (.windsurf/rules/hawkins.md)
  - mcp        (.hawkins/plugin.json + .hawkins/mcp_server.py + .hawkins/core/* + .hawkins/mcp-config.example.json)

Python 3.10+, standard library only.
"""
from __future__ import annotations

import json
from pathlib import Path
import re

try:
    import tomllib  # Python 3.11+
except ModuleNotFoundError:  # pragma: no cover - Python 3.10 fallback
    tomllib = None

from .schema import (
    LEAD_SPEC,
    PROTOCOLS,
    ROOT,
    SPECIALISTS,
    build_specialist_instructions,
    de_theme_text,
    parse_agents_md,
)

SUPPORTED_TARGETS = (
    "universal",
    "codex",
    "claude",
    "cursor",
    "gemini",
    "copilot",
    "opencode",
    "windsurf",
    "mcp",
    "antigravity",
)


def parse_codex_toml(toml_text: str) -> dict[str, str]:
    """Parse a Codex agent TOML file using tomllib (3.11+) or strict stdlib fallback (3.10)."""
    if tomllib is not None:
        return tomllib.loads(toml_text)
    name_m = re.search(r'^name\s*=\s*"([^"\n]+)"$', toml_text, re.M)
    desc_m = re.search(r'^description\s*=\s*"((?:[^"\\]|\\.)*)"$', toml_text, re.M)
    body_m = re.search(r'^developer_instructions\s*=\s*"""\n(.*?)\n"""\s*$', toml_text, re.M | re.S)
    if not (name_m and desc_m and body_m):
        raise ValueError("Invalid Codex TOML structure")
    if '"""' in body_m.group(1):
        raise ValueError("Unescaped triple quotes inside developer_instructions")
    return {
        "name": name_m.group(1),
        "description": json.loads(f'"{desc_m.group(1)}"'),
        "developer_instructions": body_m.group(1),
    }


def _voice_banner(output_mode: str) -> str:
    if output_mode == "neutral":
        return (
            "<!-- hawkins-plugin: output_mode=neutral -->\n"
            "> **Output Voice Policy (`neutral`):** Keep all Hawkins character names and protocol phrases "
            "strictly internal. Always respond to the user in plain engineering language.\n\n"
        )
    if output_mode == "themed":
        return (
            "<!-- hawkins-plugin: output_mode=themed -->\n"
            "> **Output Voice Policy (`themed`):** Concise Hawkins coordination labels are permitted "
            "in responses, while skipping roleplay and fictional dialogue.\n\n"
        )
    return (
        "<!-- hawkins-plugin: output_mode=adaptive -->\n"
        "> **Output Voice Policy (`adaptive`):** Mirror the user's vocabulary. When a prompt does not "
        "mention Hawkins names or protocols, keep them strictly internal and reply in plain engineering terms.\n\n"
    )


def _guide_for_mode(output_mode: str, agents_path: Path | None = None) -> str:
    base = (agents_path or (ROOT / "AGENTS.md")).read_text(encoding="utf-8")
    if output_mode in {"neutral", "themed"}:
        return _voice_banner(output_mode) + base
    return base


def _role_description(role_id: str, output_mode: str) -> str:
    spec = SPECIALISTS[role_id]
    if output_mode == "neutral":
        return spec.neutral_description
    if output_mode == "themed":
        return spec.description
    return f"{spec.neutral_title} ({spec.character}): {spec.neutral_description}"


def render_codex(
    *, output_mode: str = "adaptive", include_guide: bool = True, agents_path: Path | None = None
) -> dict[Path, str]:
    files: dict[Path, str] = {}
    if include_guide:
        files[Path("AGENTS.md")] = _guide_for_mode(output_mode, agents_path)
    for role_id in SPECIALISTS:
        desc = _role_description(role_id, output_mode)
        body = build_specialist_instructions(role_id, output_mode=output_mode, agents_path=agents_path)
        if '"""' in body:
            raise ValueError(f"Triple quotes not permitted in instructions for {role_id}")
        toml_text = (
            f'name = "{role_id}"\n'
            f'description = {json.dumps(desc)}\n'
            f'developer_instructions = """\n{body}\n"""\n'
        )
        if parse_codex_toml(toml_text)["developer_instructions"].strip() != body:
            raise ValueError(f"Invalid TOML instructions for {role_id}")
        files[Path(".codex/agents") / f"{role_id}.toml"] = toml_text
    return files


def render_claude(
    *, output_mode: str = "adaptive", include_guide: bool = True, agents_path: Path | None = None
) -> dict[Path, str]:
    files: dict[Path, str] = {}
    guide = _guide_for_mode(output_mode, agents_path)
    if include_guide:
        files[Path("CLAUDE.md")] = guide

    for role_id, spec in SPECIALISTS.items():
        desc = _role_description(role_id, output_mode)
        body = build_specialist_instructions(role_id, output_mode=output_mode, agents_path=agents_path)
        tools = ", ".join(spec.claude_tools)
        md = (
            f"---\n"
            f"name: {role_id}\n"
            f"description: {json.dumps(desc)}\n"
            f"tools: {tools}\n"
            f"---\n\n"
            f"{body}\n"
        )
        files[Path(".claude/agents") / f"{role_id}.md"] = md

    parsed = parse_agents_md(agents_path)
    skill_md = (
        "---\n"
        "name: hawkins-middleman\n"
        'description: "Silently translates everyday engineering prompts (with zero Hawkins jargon) into structured team routing, guardrails, and specialist assignments."\n'
        "---\n\n"
        "# Silent Prompt Translator (Middleman)\n\n"
        f"{_voice_banner(output_mode)}"
        f"{parsed['middleman']}\n"
    )
    files[Path(".claude/skills/hawkins-middleman/SKILL.md")] = skill_md

    plugin_manifest = {
        "name": "hawkins-engineering-team",
        "version": "2.0.0",
        "description": "Agent-agnostic 8-role engineering team with a zero-jargon prompt translator middleman.",
        "agents": "./.claude/agents",
        "skills": "./.claude/skills",
    }
    files[Path(".claude-plugin/plugin.json")] = json.dumps(plugin_manifest, indent=2) + "\n"
    return files


def render_cursor(
    *, output_mode: str = "adaptive", include_guide: bool = True, agents_path: Path | None = None
) -> dict[Path, str]:
    files: dict[Path, str] = {}
    parsed = parse_agents_md(agents_path)
    if include_guide:
        middleman_mdc = (
            "---\n"
            'description: "Silent engineering prompt translator and team coordinator (works on plain prompts with zero Hawkins references)."\n'
            "alwaysApply: true\n"
            "---\n\n"
            f"{_voice_banner(output_mode)}"
            "# Engineering Team Coordinator & Silent Prompt Translator\n\n"
            f"{parsed['middleman']}\n\n"
            "## Lead Responsibilities\n\n"
            f"{de_theme_text(parsed['lead']) if output_mode == 'neutral' else parsed['lead']}\n\n"
            "## Shared Rules\n\n"
            f"{parsed['shared_rules']}\n"
        )
        files[Path(".cursor/rules/hawkins-middleman.mdc")] = middleman_mdc

        specialists_mdc = (
            "---\n"
            'description: "Detailed specialist playbooks for Backend, Frontend/UI, QA/Debugging, Docs, Product Spec, Security, and CI/Release."\n'
            "alwaysApply: false\n"
            "---\n\n"
            f"{_guide_for_mode(output_mode, agents_path)}"
        )
        files[Path(".cursor/rules/hawkins-specialists.mdc")] = specialists_mdc

    for role_id in SPECIALISTS:
        desc = _role_description(role_id, output_mode)
        body = build_specialist_instructions(role_id, output_mode=output_mode, agents_path=agents_path)
        files[Path(".cursor/agents") / f"{role_id}.md"] = (
            f"---\nname: {role_id}\ndescription: {json.dumps(desc)}\n---\n\n{body}\n"
        )
    return files


def render_gemini(
    *, output_mode: str = "adaptive", include_guide: bool = True, agents_path: Path | None = None
) -> dict[Path, str]:
    files: dict[Path, str] = {}
    if include_guide:
        files[Path("GEMINI.md")] = _guide_for_mode(output_mode, agents_path)
    for role_id in SPECIALISTS:
        desc = _role_description(role_id, output_mode)
        body = build_specialist_instructions(role_id, output_mode=output_mode, agents_path=agents_path)
        files[Path(".gemini/agents") / f"{role_id}.md"] = (
            f"---\nname: {role_id}\ndescription: {json.dumps(desc)}\n---\n\n{body}\n"
        )
    return files


def render_copilot(
    *, output_mode: str = "adaptive", include_guide: bool = True, agents_path: Path | None = None
) -> dict[Path, str]:
    files: dict[Path, str] = {}
    if include_guide:
        files[Path(".github/copilot-instructions.md")] = _guide_for_mode(output_mode, agents_path)
    for role_id in SPECIALISTS:
        desc = _role_description(role_id, output_mode)
        body = build_specialist_instructions(role_id, output_mode=output_mode, agents_path=agents_path)
        files[Path(".github/agents") / f"{role_id}.agent.md"] = (
            f"---\nname: {role_id}\ndescription: {json.dumps(desc)}\n---\n\n{body}\n"
        )
    return files


def render_opencode(
    *, output_mode: str = "adaptive", include_guide: bool = True, agents_path: Path | None = None
) -> dict[Path, str]:
    files: dict[Path, str] = {}
    if include_guide:
        files[Path("AGENTS.md")] = _guide_for_mode(output_mode, agents_path)
    for role_id, spec in SPECIALISTS.items():
        desc = _role_description(role_id, output_mode)
        body = build_specialist_instructions(role_id, output_mode=output_mode, agents_path=agents_path)
        permission_block = (
            "permission:\n  edit: deny\n  write: deny\n"
            if spec.read_only_default
            else ""
        )
        files[Path(".opencode/agents") / f"{role_id}.md"] = (
            f"---\ndescription: {json.dumps(desc)}\nmode: subagent\n{permission_block}---\n\n{body}\n"
        )
    return files


def render_windsurf(
    *, output_mode: str = "adaptive", include_guide: bool = True, agents_path: Path | None = None
) -> dict[Path, str]:
    files: dict[Path, str] = {}
    if include_guide:
        files[Path(".windsurf/rules/hawkins.md")] = (
            "---\ntrigger: always_on\n---\n\n"
            f"{_guide_for_mode(output_mode, agents_path)}"
        )
    return files


def build_plugin_manifest(output_mode: str = "adaptive") -> str:
    manifest = {
        "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
        "version": "2.0.0",
        "description": "Agent-agnostic 8-role engineering team plugin with a zero-jargon prompt translator (middleman) optimized for ordinary prompts.",
        "author": {"name": "HAWKINS contributors", "url": "https://github.com/kntgio-z/HAWKINS"},
        "extensions": {
            "com.openai": {
                "interface": {
                    "displayName": "HAWKINS",
                    "shortDescription": "Engineering team workflows",
                    "longDescription": "Route engineering work to focused specialist instructions with practical guardrails and verification guidance.",
                    "developerName": "HAWKINS contributors",
                    "category": "Developer Tools",
                    "capabilities": [],
                    "logo": "./assets/hawkins-logo.png",
                    "composerIcon": "./assets/hawkins-logo.png",
                }
            }
        },
        "name": "hawkins-engineering-team",
        "agent_agnostic": True,
        "output_mode": output_mode,
        "lead": {
            "id": LEAD_SPEC.id,
            "character": LEAD_SPEC.character,
            "neutral_title": LEAD_SPEC.neutral_title,
        },
        "specialists": [
            {
                "id": s.id,
                "character": s.character,
                "neutral_title": s.neutral_title,
                "read_only_default": s.read_only_default,
                "domain_tags": list(s.domain_tags),
            }
            for s in SPECIALISTS.values()
        ],
        "protocols": [
            {
                "id": p.id,
                "internal_name": p.hawkins_name,
                "neutral_name": p.neutral_name,
                "default_posture": p.default_posture,
                "default_crew": list(p.default_crew),
            }
            for p in PROTOCOLS.values()
        ],
        "supported_targets": list(SUPPORTED_TARGETS),
        "middleman": {
            "entrypoint": "core/translator.py",
            "mcp_server": "mcp_server.py",
            "zero_jargon_optimized": True,
            "voice_modes": ["adaptive", "neutral", "themed"],
        },
    }
    return json.dumps(manifest, indent=2) + "\n"


def render_universal(
    *, output_mode: str = "adaptive", include_guide: bool = True, agents_path: Path | None = None
) -> dict[Path, str]:
    files: dict[Path, str] = {}
    if include_guide:
        files[Path("AGENTS.md")] = _guide_for_mode(output_mode, agents_path)
    files[Path(".hawkins/plugin.json")] = build_plugin_manifest(output_mode)
    return files


def render_codex_marketplace() -> dict[Path, str]:
    """Expose this repository's root as a Codex local marketplace plugin."""
    marketplace = {
        "name": "hawkins",
        "interface": {"displayName": "HAWKINS"},
        "plugins": [
            {
                "name": "hawkins-engineering-team",
                "source": {"source": "local", "path": "./"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": "Developer tools",
            }
        ],
    }
    return {
        Path(".agents/plugins/marketplace.json"): json.dumps(marketplace, indent=2) + "\n",
        Path(".codex-plugin/plugin.json"): json.dumps(
            {
                "name": "hawkins-engineering-team",
                "version": "2.0.0",
                "description": "An eight-role engineering workflow plugin for coding agents.",
                "skills": "./skills/",
                "author": {"name": "HAWKINS contributors", "url": "https://github.com/kntgio-z/HAWKINS"},
                "interface": {
                    "displayName": "HAWKINS",
                    "shortDescription": "Engineering team workflows",
                    "longDescription": "Route engineering work to focused specialist instructions with practical guardrails and verification guidance.",
                    "developerName": "HAWKINS contributors",
                    "category": "Developer Tools",
                    "capabilities": [],
                    "logo": "./assets/hawkins-logo.png",
                    "composerIcon": "./assets/hawkins-logo.png",
                },
            },
            indent=2,
        ) + "\n",
        Path("assets/hawkins-logo.png"): (ROOT / "assets/hawkins-logo.png").read_bytes(),
        Path("skills/hawkins/SKILL.md"): (ROOT / "skills/hawkins/SKILL.md").read_text(encoding="utf-8"),
    }


def render_antigravity(*, output_mode: str = "adaptive", include_guide: bool = True, agents_path: Path | None = None) -> dict[Path, str | bytes]:
    """Render a native Antigravity plugin bundle at the repository root."""
    files: dict[Path, str] = {}
    manifest = {
        "$schema": "https://antigravity.google/schemas/v1/plugin.json",
        "name": "hawkins-engineering-team",
        "displayName": "HAWKINS",
        "version": "2.0.0",
        "description": "An eight-role engineering workflow with prompt routing, specialist agents, and practical guardrails.",
        "logo": "assets/hawkins-logo.png",
        "suggestedPrompts": ["Help me plan and implement a cross-cutting feature", "Investigate this bug and verify the fix", "Review this change for release readiness"],
        "author": {"name": "HAWKINS contributors", "url": "https://github.com/kntgio-z/HAWKINS"},
        "repository": "https://github.com/kntgio-z/HAWKINS",
        "license": "MIT",
        "keywords": ["engineering", "agents", "workflow", "code-review"],
    }
    files[Path(".antigravity-plugin/plugin.json")] = json.dumps(manifest, indent=2) + "\n"
    parsed = parse_agents_md(agents_path)
    if include_guide:
        files[Path("rules/AGENTS.md")] = _guide_for_mode(output_mode, agents_path)
    files[Path("agents/hopper.md")] = f"---\nname: hopper\ndescription: Lead & Integrator: scopes and coordinates engineering work.\n---\n\n{parsed['lead']}\n"
    for role_id in SPECIALISTS:
        spec = SPECIALISTS[role_id]
        desc = _role_description(role_id, output_mode)
        body = build_specialist_instructions(role_id, output_mode=output_mode, agents_path=agents_path)
        files[Path("agents") / f"{role_id}.md"] = f"---\nname: {role_id}\ndescription: {desc}\n---\n\n{body}\n"
    return files


def render_mcp(
    *, output_mode: str = "adaptive", include_guide: bool = True, agents_path: Path | None = None
) -> dict[Path, str]:
    files: dict[Path, str] = {}
    files[Path(".hawkins/plugin.json")] = build_plugin_manifest(output_mode)
    files[Path(".hawkins/AGENTS.md")] = _guide_for_mode(output_mode, agents_path)
    files[Path(".hawkins/core/__init__.py")] = (ROOT / "core/__init__.py").read_text(encoding="utf-8")
    files[Path(".hawkins/core/schema.py")] = (ROOT / "core/schema.py").read_text(encoding="utf-8")
    files[Path(".hawkins/core/translator.py")] = (ROOT / "core/translator.py").read_text(encoding="utf-8")
    files[Path(".hawkins/mcp_server.py")] = (ROOT / "mcp_server.py").read_text(encoding="utf-8")
    mcp_cfg = {
        "mcpServers": {
            "hawkins-middleman": {
                "command": "python3",
                "args": [".hawkins/mcp_server.py", "--output-mode", output_mode],
            }
        }
    }
    files[Path(".hawkins/mcp-config.example.json")] = json.dumps(mcp_cfg, indent=2) + "\n"
    return files


RENDERERS = {
    "universal": render_universal,
    "codex": render_codex,
    "claude": render_claude,
    "cursor": render_cursor,
    "gemini": render_gemini,
    "copilot": render_copilot,
    "opencode": render_opencode,
    "windsurf": render_windsurf,
    "mcp": render_mcp,
    "antigravity": render_antigravity,
    "codex-marketplace": lambda **_: render_codex_marketplace(),
}


def render_targets(
    targets: list[str],
    *,
    output_mode: str = "adaptive",
    include_guide: bool = True,
    agents_path: Path | None = None,
) -> dict[Path, str | bytes]:
    """Render one or more targets into a merged relative-path -> content map."""
    expanded: list[str] = []
    for t in targets:
        if t == "all":
            expanded.extend(SUPPORTED_TARGETS)
        elif t in RENDERERS:
            expanded.append(t)
        else:
            raise ValueError(f"Unknown target '{t}'. Choose from: {', '.join(SUPPORTED_TARGETS)}, all")

    merged: dict[Path, str | bytes] = {}
    for target in dict.fromkeys(expanded):
        rendered = RENDERERS[target](
            output_mode=output_mode,
            include_guide=include_guide,
            agents_path=agents_path,
        )
        merged.update(rendered)
    if len(set(expanded)) == 1 and "antigravity" in expanded:
        merged[Path("assets/hawkins-logo.png")] = (ROOT / "assets/hawkins-logo.png").read_bytes()
    return merged
