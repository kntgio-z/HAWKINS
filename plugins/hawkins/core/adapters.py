"""Agent-agnostic target adapters for the HAWKINS workflow.

Generates idiomatic configuration, skills, and subagent files from the single AGENTS.md
source of truth for:
  - universal   (AGENTS.md + .hawkins/workflow.json + .agents/skills/hawkins/*)
  - codex       (AGENTS.md + .codex/agents/*.toml + .agents/skills/hawkins/*)
  - claude      (CLAUDE.md + .claude/agents/*.md + .claude/skills/hawkins-middleman/SKILL.md + .claude/skills/hawkins/*)
  - cursor      (.cursor/rules/hawkins-middleman.mdc + .cursor/rules/hawkins-specialists.mdc + .cursor/agents/*.md + .cursor/skills/hawkins/*)
  - gemini      (GEMINI.md + .gemini/agents/*.md + .gemini/skills/hawkins/*)
  - copilot     (.github/copilot-instructions.md + .github/agents/*.agent.md + .github/skills/hawkins/*)
  - opencode    (AGENTS.md + .opencode/agents/*.md + .opencode/skills/hawkins/*)
  - windsurf    (.windsurf/rules/hawkins.md + .windsurf/skills/hawkins/*)
  - mcp         (.hawkins/workflow.json + .hawkins/mcp_server.py + .hawkins/core/* + .hawkins/mcp-config.example.json)
  - antigravity (.agents/rules/AGENTS.md + .agents/agents/*.md + .agents/skills/hawkins/*)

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

SKILL_ROOTS = {
    "universal": ".agents/skills",
    "codex": ".agents/skills",
    "claude": ".claude/skills",
    "cursor": ".cursor/skills",
    "gemini": ".gemini/skills",
    "copilot": ".github/skills",
    "opencode": ".opencode/skills",
    "windsurf": ".windsurf/skills",
    "antigravity": ".agents/skills",
}


def render_bootstrap_skills(
    targets: list[str], output_mode: str = "adaptive", *, include_guide: bool = True
) -> dict[Path, str]:
    """Render project guidance and only the front-door skill before setup."""
    rendered = render_targets(
        targets,
        output_mode=output_mode,
        include_guide=include_guide,
        include_skills=False,
    )
    agent_roots = (".codex/agents/", ".claude/agents/", ".cursor/agents/", ".gemini/agents/",
                   ".github/agents/", ".opencode/agents/", ".agents/agents/")
    bootstrap = {
        path: content for path, content in rendered.items()
        if not any(path.as_posix().startswith(root) for root in agent_roots)
    }
    for target in dict.fromkeys(list(SUPPORTED_TARGETS) if "all" in targets else targets):
        if target in SKILL_ROOTS:
            bootstrap.update(_render_hawkins_skill(target, output_mode))
            # Keep the root guide stable across init while profiles are absent.
            bootstrap[Path(SKILL_ROOTS[target]) / "hawkins/reference/AGENTS.md"] = _guide_for_mode(output_mode)
    return bootstrap


def _render_role_skills(
    target: str, output_mode: str, agents_path: Path | None = None
) -> dict[Path, str]:
    root = Path(SKILL_ROOTS[target])
    guide = parse_agents_md(agents_path)
    lead = guide["lead"]
    if output_mode == "neutral":
        lead = de_theme_text(lead)
    files = {root / "hopper/SKILL.md": (
        "---\nname: hopper\n"
        f"description: {json.dumps(LEAD_SPEC.neutral_description)}\n---\n\n"
        f"{_voice_banner(output_mode)}Act as the lead and integrator in the main session.\n\n"
        f"{lead}\n\n{guide['shared_rules']}\n"
    )}
    for role_id in SPECIALISTS:
        desc = _role_description(role_id, output_mode)
        body = build_specialist_instructions(role_id, output_mode=output_mode, agents_path=agents_path)
        files[root / role_id / "SKILL.md"] = (
            "---\n"
            f"name: {role_id}\n"
            f"description: {json.dumps(desc)}\n"
            "---\n\n"
            f"{body}\n"
        )
    return files


def _render_hawkins_skill(target: str, output_mode: str = "adaptive") -> dict[Path, str]:
    skill_root = Path(SKILL_ROOTS[target]) / "hawkins"
    skill_src = (ROOT / "skills/hawkins/SKILL.md").read_text(encoding="utf-8")
    setup_src = (ROOT / "skills/hawkins/reference/setup.md").read_text(encoding="utf-8")
    banner = _voice_banner(output_mode)
    if "\n---\n\n" in skill_src:
        head, body = skill_src.split("\n---\n\n", 1)
        skill_text = f"{head}\n---\n\n{banner}{body}"
    else:
        skill_text = banner + skill_src
    return {
        skill_root / "SKILL.md": skill_text,
        skill_root / "reference/setup.md": setup_src,
        skill_root / "reference/companion-review.md": (ROOT / "docs/companion-review.md").read_text(
            encoding="utf-8"
        ).replace("(../skills/hawkins/reference/setup.md#optional-integrations-and-models)", "(setup.md#optional-integrations-and-models)"),
    }


def render_global_skills(targets: list[str], output_mode: str = "adaptive") -> dict[Path, str]:
    """Render self-contained skills relative to the user's home directory."""
    files: dict[Path, str] = {}
    for target in dict.fromkeys(targets):
        if target not in {"codex", "claude"}:
            raise ValueError("Global installation supports codex and claude only")
        files.update(_render_hawkins_skill(target, output_mode))
        skill_root = Path(SKILL_ROOTS[target]) / "hawkins"
        files[skill_root / "reference/AGENTS.md"] = _guide_for_mode(output_mode)
    return files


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
    parsed = {
        "name": name_m.group(1),
        "description": json.loads(f'"{desc_m.group(1)}"'),
        "developer_instructions": body_m.group(1),
    }
    if re.search(r'^sandbox_mode = "read-only"$', toml_text[:body_m.start()], re.M):
        parsed["sandbox_mode"] = "read-only"
    return parsed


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


def _guide_for_mode(output_mode: str, agents_path: Path | None = None, profile_path: str = "") -> str:
    base = (agents_path or (ROOT / "AGENTS.md")).read_text(encoding="utf-8")
    if profile_path:
        roles = parse_agents_md(agents_path)["specialists"]
        for role, section in roles.items():
            heading = f"### {section['character']} · {role}\n\n"
            reference = profile_path.format(role=role)
            base = base.replace(heading + section["body"], heading +
                                f"Select the `{role}` specialist or read `{reference}` from the project root.", 1)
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
    *,
    output_mode: str = "adaptive",
    include_guide: bool = True,
    include_skills: bool | None = None,
    agents_path: Path | None = None,
) -> dict[Path, str]:
    files: dict[Path, str] = {}
    if include_guide:
        files[Path("AGENTS.md")] = _guide_for_mode(output_mode, agents_path, ".codex/agents/{role}.toml")
    if include_guide if include_skills is None else include_skills:
        files.update(_render_hawkins_skill("codex", output_mode))
    for role_id in SPECIALISTS:
        desc = _role_description(role_id, output_mode)
        body = build_specialist_instructions(role_id, output_mode=output_mode, agents_path=agents_path)
        if '"""' in body:
            raise ValueError(f"Triple quotes not permitted in instructions for {role_id}")
        sandbox = 'sandbox_mode = "read-only"\n' if SPECIALISTS[role_id].read_only_default else ""
        toml_text = (
            f'name = "{role_id}"\n'
            f'description = {json.dumps(desc)}\n{sandbox}'
            f'developer_instructions = """\n{body}\n"""\n'
        )
        if parse_codex_toml(toml_text)["developer_instructions"].strip() != body:
            raise ValueError(f"Invalid TOML instructions for {role_id}")
        files[Path(".codex/agents") / f"{role_id}.toml"] = toml_text
    return files


def render_claude(
    *,
    output_mode: str = "adaptive",
    include_guide: bool = True,
    include_skills: bool | None = None,
    agents_path: Path | None = None,
) -> dict[Path, str]:
    files: dict[Path, str] = {}
    if include_guide:
        files[Path("CLAUDE.md")] = _guide_for_mode(output_mode, agents_path, ".claude/agents/{role}.md")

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
    if include_skills is not False:
        files[Path(".claude/skills/hawkins-middleman/SKILL.md")] = skill_md
    if include_guide if include_skills is None else include_skills:
        files.update(_render_hawkins_skill("claude", output_mode))

    return files


def render_cursor(
    *,
    output_mode: str = "adaptive",
    include_guide: bool = True,
    include_skills: bool | None = None,
    agents_path: Path | None = None,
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
    if include_guide if include_skills is None else include_skills:
        files.update(_render_hawkins_skill("cursor", output_mode))

    for role_id in SPECIALISTS:
        desc = _role_description(role_id, output_mode)
        body = build_specialist_instructions(role_id, output_mode=output_mode, agents_path=agents_path)
        files[Path(".cursor/agents") / f"{role_id}.md"] = (
            f"---\nname: {role_id}\ndescription: {json.dumps(desc)}\n---\n\n{body}\n"
        )
    return files


def render_gemini(
    *,
    output_mode: str = "adaptive",
    include_guide: bool = True,
    include_skills: bool | None = None,
    agents_path: Path | None = None,
) -> dict[Path, str]:
    files: dict[Path, str] = {}
    if include_guide:
        files[Path("GEMINI.md")] = _guide_for_mode(output_mode, agents_path, ".gemini/agents/{role}.md")
    if include_guide if include_skills is None else include_skills:
        files.update(_render_hawkins_skill("gemini", output_mode))
    for role_id in SPECIALISTS:
        desc = _role_description(role_id, output_mode)
        body = build_specialist_instructions(role_id, output_mode=output_mode, agents_path=agents_path)
        files[Path(".gemini/agents") / f"{role_id}.md"] = (
            f"---\nname: {role_id}\ndescription: {json.dumps(desc)}\n---\n\n{body}\n"
        )
    return files


def render_copilot(
    *,
    output_mode: str = "adaptive",
    include_guide: bool = True,
    include_skills: bool | None = None,
    agents_path: Path | None = None,
) -> dict[Path, str]:
    files: dict[Path, str] = {}
    if include_guide:
        files[Path(".github/copilot-instructions.md")] = _guide_for_mode(output_mode, agents_path, ".github/agents/{role}.agent.md")
    if include_guide if include_skills is None else include_skills:
        files.update(_render_hawkins_skill("copilot", output_mode))
    for role_id in SPECIALISTS:
        desc = _role_description(role_id, output_mode)
        body = build_specialist_instructions(role_id, output_mode=output_mode, agents_path=agents_path)
        files[Path(".github/agents") / f"{role_id}.agent.md"] = (
            f"---\nname: {role_id}\ndescription: {json.dumps(desc)}\n---\n\n{body}\n"
        )
    return files


def render_opencode(
    *,
    output_mode: str = "adaptive",
    include_guide: bool = True,
    include_skills: bool | None = None,
    agents_path: Path | None = None,
) -> dict[Path, str]:
    files: dict[Path, str] = {}
    if include_guide:
        files[Path("AGENTS.md")] = _guide_for_mode(output_mode, agents_path, ".opencode/agents/{role}.md")
    if include_guide if include_skills is None else include_skills:
        files.update(_render_hawkins_skill("opencode", output_mode))
    for role_id, spec in SPECIALISTS.items():
        desc = _role_description(role_id, output_mode)
        body = build_specialist_instructions(role_id, output_mode=output_mode, agents_path=agents_path)
        permission_block = "permission:\n  external_directory: deny\n  task: deny\n"
        if spec.read_only_default:
            permission_block += "  edit: deny\n  write: deny\n  bash: deny\n"
        files[Path(".opencode/agents") / f"{role_id}.md"] = (
            f"---\ndescription: {json.dumps(desc)}\nmode: subagent\n{permission_block}---\n\n{body}\n"
        )
    return files


def render_windsurf(
    *,
    output_mode: str = "adaptive",
    include_guide: bool = True,
    include_skills: bool | None = None,
    agents_path: Path | None = None,
) -> dict[Path, str]:
    files: dict[Path, str] = {}
    if include_guide:
        files[Path(".windsurf/rules/hawkins.md")] = (
            "---\ntrigger: always_on\n---\n\n"
            f"{_guide_for_mode(output_mode, agents_path)}"
        )
    if include_guide if include_skills is None else include_skills:
        files.update(_render_hawkins_skill("windsurf", output_mode))
    return files


def load_manifest() -> dict:
    """Reject incompatible source metadata before rendering any installer output."""
    manifest = json.loads((ROOT / "workflow.json").read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or manifest.get("schema_version") != "1.0":
        raise ValueError("workflow.json requires schema_version 1.0")
    for key in ("name", "version", "description"):
        if not isinstance(manifest.get(key), str) or not manifest[key].strip():
            raise ValueError(f"workflow.json requires a nonempty {key}")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:[-+][0-9A-Za-z.+-]+)?", manifest["version"]):
        raise ValueError("workflow.json version must be a semantic version")
    if manifest.get("supported_targets") != list(SUPPORTED_TARGETS):
        raise ValueError("workflow.json supported_targets must match installer targets")
    if manifest.get("agent_agnostic") is not True or manifest.get("output_mode") != "adaptive":
        raise ValueError("workflow.json requires adaptive agent-agnostic defaults")
    try:
        lead = {key: getattr(LEAD_SPEC, key) for key in ("id", "character", "neutral_title")}
        if manifest["lead"] != lead:
            raise ValueError("workflow.json lead differs from the routing schema")
        specialists = [
            {"id": role.id, "character": role.character, "neutral_title": role.neutral_title,
             "read_only_default": role.read_only_default, "domain_tags": list(role.domain_tags)}
            for role in SPECIALISTS.values()
        ]
        protocols = [
            {"id": protocol.id, "internal_name": protocol.hawkins_name,
             "neutral_name": protocol.neutral_name, "default_posture": protocol.default_posture,
             "default_crew": list(protocol.default_crew)}
            for protocol in PROTOCOLS.values()
        ]
        if manifest["specialists"] != specialists or manifest["protocols"] != protocols:
            raise ValueError("workflow.json specialists or protocols differ from the routing schema")
        middleman = manifest["middleman"]
        if middleman["voice_modes"] != ["adaptive", "neutral", "themed"]:
            raise ValueError("workflow.json middleman voice_modes are unsupported")
        for key, path in (("entrypoint", "core/translator.py"), ("mcp_server", "mcp_server.py")):
            if middleman[key] != path or not (ROOT / path).is_file():
                raise ValueError(f"workflow.json middleman.{key} must reference {path}")
        if not all(isinstance(manifest["author"][key], str) and manifest["author"][key].strip()
                   for key in ("name", "url")):
            raise ValueError("workflow.json requires author name and url")
    except (KeyError, TypeError) as exc:
        raise ValueError("workflow.json has incomplete routing or author metadata") from exc
    return manifest


def build_workflow_manifest(output_mode: str = "adaptive") -> str:
    manifest = load_manifest()
    if output_mode not in manifest["middleman"]["voice_modes"]:
        raise ValueError("Unknown manifest output mode")
    manifest["output_mode"] = output_mode
    return json.dumps(manifest, indent=2) + "\n"


def render_universal(
    *,
    output_mode: str = "adaptive",
    include_guide: bool = True,
    include_skills: bool | None = None,
    agents_path: Path | None = None,
) -> dict[Path, str | bytes]:
    files: dict[Path, str | bytes] = {}
    if include_guide:
        files[Path("AGENTS.md")] = _guide_for_mode(output_mode, agents_path)
    if include_guide if include_skills is None else include_skills:
        files.update(_render_hawkins_skill("universal", output_mode))
    files[Path(".hawkins/workflow.json")] = build_workflow_manifest(output_mode)
    files[Path(".hawkins/AGENTS.md")] = _guide_for_mode(output_mode, agents_path)
    files[Path(".hawkins/reference/setup.md")] = (ROOT / "skills/hawkins/reference/setup.md").read_text(encoding="utf-8")
    files[Path(".hawkins/reference/companion-review.md")] = (ROOT / "docs/companion-review.md").read_text(
        encoding="utf-8"
    ).replace("(../skills/hawkins/reference/setup.md#optional-integrations-and-models)", "(setup.md#optional-integrations-and-models)")
    for rel in ("core/__init__.py", "core/schema.py", "core/translator.py", "core/evidence.py", "core/config.py", "core/models.py",
                "core/redaction.py", "core/capabilities.py", "mcp_server.py", "workflow.py"):
        files[Path(".hawkins") / rel] = (ROOT / rel).read_text(encoding="utf-8")
    return files


def render_antigravity(
    *,
    output_mode: str = "adaptive",
    include_guide: bool = True,
    include_skills: bool | None = None,
    agents_path: Path | None = None,
) -> dict[Path, str | bytes]:
    """Render Antigravity project rules and agent profiles."""
    files: dict[Path, str | bytes] = {}
    parsed = parse_agents_md(agents_path)
    if include_guide:
        files[Path(".agents/rules/AGENTS.md")] = _guide_for_mode(output_mode, agents_path, ".agents/agents/{role}.md")
    if include_guide if include_skills is None else include_skills:
        files.update(_render_hawkins_skill("antigravity", output_mode))
    files[Path(".agents/agents/hopper.md")] = f'---\nname: hopper\ndescription: "Lead & Integrator: scopes and coordinates engineering work."\n---\n\n{parsed["lead"]}\n'
    for role_id in SPECIALISTS:
        desc = _role_description(role_id, output_mode)
        body = build_specialist_instructions(role_id, output_mode=output_mode, agents_path=agents_path)
        files[Path(".agents/agents") / f"{role_id}.md"] = f"---\nname: {role_id}\ndescription: {json.dumps(desc)}\nsubagent: true\n---\n\n{body}\n"
    return files


def render_mcp(
    *,
    output_mode: str = "adaptive",
    include_guide: bool = True,
    include_skills: bool | None = None,
    agents_path: Path | None = None,
) -> dict[Path, str | bytes]:
    files = render_universal(
        output_mode=output_mode,
        include_guide=False,
        include_skills=False,
        agents_path=agents_path,
    )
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
}


def render_targets(
    targets: list[str],
    *,
    output_mode: str = "adaptive",
    include_guide: bool = True,
    include_skills: bool | None = None,
    agents_path: Path | None = None,
) -> dict[Path, str | bytes]:
    """Render one or more targets into a merged relative-path -> content map."""
    load_manifest()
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
            include_skills=include_skills,
            agents_path=agents_path,
        )
        merged.update(rendered)
    # A shared root guide must work for every selected host, including instruction-only hosts.
    if include_guide and len({"universal", "codex", "opencode"}.intersection(expanded)) > 1:
        merged[Path("AGENTS.md")] = _guide_for_mode(output_mode, agents_path)
    if include_skills:
        for target in dict.fromkeys(expanded):
            if target in SKILL_ROOTS:
                merged.update(_render_role_skills(target, output_mode, agents_path))
    return merged
