#!/usr/bin/env python3
"""Zero-dependency MCP stdio server for the HAWKINS Middleman Plugin.

Works with any MCP-compatible coding agent (Claude Code, Cursor, Windsurf,
Codex, Gemini CLI, Zed, Cline, etc.) using only the Python 3.10+ stdlib.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from core.redaction import DiagnosticParser, RedactionError, sanitize
from core.schema import (  # noqa: E402
    PROTOCOLS,
    SPECIALISTS,
    build_specialist_instructions,
    de_theme_text,
)
from core.translator import format_envelope_markdown, translate_prompt  # noqa: E402
from core.capabilities import probe
from core.config import load_config

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "hawkins-middleman", "version": "2.0.0"}

TOOLS = [
    {
        "name": "translate_prompt",
        "description": (
            "Middleman translator: analyzes any ordinary engineering prompt (with no Hawkins "
            "character, place, or protocol references) and returns the optimal protocol, "
            "crew order, posture, guardrails, and output-voice directive."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {
                    "type": "string",
                    "description": "The raw user prompt in plain language.",
                },
                "output_mode": {
                    "type": "string",
                    "enum": ["adaptive", "neutral", "themed"],
                    "description": "Optional voice override (defaults to server output mode).",
                },
                "format": {
                    "type": "string",
                    "enum": ["json", "markdown"],
                    "default": "json",
                },
            },
            "required": ["prompt"],
        },
    },
    {
        "name": "get_specialist_profile",
        "description": (
            "Return full role instructions and shared engineering rules for a specialist "
            "(accepts either internal id like 'dustin'/'nancy' or neutral alias like 'backend'/'qa')."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "role": {
                    "type": "string",
                    "description": "Specialist id (dustin, max, nancy, robin, mike, eleven, steve) or neutral alias (backend, frontend, qa, docs, product, security, release).",
                },
                "output_mode": {
                    "type": "string",
                    "enum": ["adaptive", "neutral", "themed"],
                },
            },
            "required": ["role"],
        },
    },
    {
        "name": "get_protocol_playbook",
        "description": "Return a workflow playbook by neutral name (e.g. 'incident', 'root_cause', 'release_review', 'experiment', 'full_delivery') or internal id.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "protocol": {"type": "string"},
                "neutral": {"type": "boolean", "default": True},
            },
            "required": ["protocol"],
        },
    },
    {
        "name": "de_theme_text",
        "description": "Replace Hawkins character and protocol names in text with neutral engineering titles.",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string"}},
            "required": ["text"],
        },
    },
]

# The host supplies observations; this server only renders plans and never selects a model itself.
TOOLS[0]["inputSchema"]["properties"].update({
    "project": {"type": "string", "description": "Project root for .hawkins/config.json; defaults to server cwd."},
    "host": {"type": "string", "description": "Host skill layout; defaults to universal."},
    "model": {"type": ["string", "null"], "description": "Task model override; null restores session inheritance."},
    "subtask_models": {"type": "object", "additionalProperties": {"type": ["string", "null"]}},
    "host_models": {"type": "object", "additionalProperties": False, "properties": {
        "selection_supported": {"type": "boolean"},
        "available_models": {"type": ["array", "null"], "items": {"type": "string"}},
        "active_model": {"type": ["string", "null"]},
    }},
})

ROLE_ALIASES = {
    "backend": "dustin",
    "architecture": "dustin",
    "api": "dustin",
    "frontend": "max",
    "ui": "max",
    "accessibility": "max",
    "ux": "max",
    "qa": "nancy",
    "debug": "nancy",
    "debugging": "nancy",
    "testing": "nancy",
    "docs": "robin",
    "documentation": "robin",
    "dx": "robin",
    "product": "mike",
    "spec": "mike",
    "planning": "mike",
    "requirements": "mike",
    "security": "eleven",
    "privacy": "eleven",
    "auth": "eleven",
    "ci": "steve",
    "release": "steve",
    "ops": "steve",
    "infra": "steve",
}

PROTOCOL_ALIASES = {
    "full_delivery": "the_party",
    "cross_functional": "the_party",
    "root_cause": "the_upside_down",
    "investigation": "the_upside_down",
    "debugging": "the_upside_down",
    "incident": "code_red",
    "containment": "code_red",
    "release_review": "the_gate",
    "pr_review": "the_gate",
    "review": "the_gate",
    "experiment": "hawkins_lab",
    "spike": "hawkins_lab",
    "benchmark": "hawkins_lab",
    "handoff": "walkie_talkie",
    "focused": "focused_delivery",
}


def resolve_role(raw: str) -> str:
    key = raw.strip().lower().replace("-", "_").replace(" ", "_")
    if key in SPECIALISTS:
        return key
    if key in ROLE_ALIASES:
        return ROLE_ALIASES[key]
    raise ValueError(f"Unknown role '{raw}'. Valid ids: {', '.join(SPECIALISTS)}")


def resolve_protocol(raw: str) -> str:
    key = raw.strip().lower().replace("-", "_").replace(" ", "_")
    if key in PROTOCOLS:
        return key
    if key in PROTOCOL_ALIASES:
        return PROTOCOL_ALIASES[key]
    raise ValueError(f"Unknown protocol '{raw}'. Valid ids: {', '.join(PROTOCOLS)}")


def handle_request(
    msg: dict[str, Any], *, default_output_mode: str = "adaptive", agents_path: Path | None = None,
    project_root: Path | None = None,
) -> dict[str, Any] | None:
    if not isinstance(msg, dict) or not isinstance(msg.get("method"), str):
        return {"jsonrpc": "2.0", "id": None,
                "error": {"code": -32600, "message": "Invalid request: expected an object with a method."}}
    method = msg.get("method")
    req_id = msg.get("id")
    params = msg.get("params", {})
    if not isinstance(params, dict):
        return {"jsonrpc": "2.0", "id": req_id,
                "error": {"code": -32602, "message": "Invalid params: expected an object."}}

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}

    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        extra_content = []
        try:
            if name == "translate_prompt":
                mode = args.get("output_mode") or default_output_mode
                project = Path(args.get("project", project_root or Path.cwd())).resolve()
                registry = probe(project, args.get("host", "universal"))
                selection = {key: args[key] for key in ("model", "subtask_models", "host_models") if key in args}
                env = translate_prompt(args["prompt"], output_mode=mode,
                                       config=load_config(project, registry=registry), registry=registry, **selection)
                fmt = args.get("format", "json")
                text = (
                    sanitize(format_envelope_markdown(env))
                    if fmt == "markdown"
                    else json.dumps(sanitize(env.to_dict()), indent=2)
                )
                if env.request_category == "project_setup":
                    playbook = HERE / "reference/setup.md"
                    if not playbook.is_file():
                        playbook = HERE / "skills/hawkins/reference/setup.md"
                    extra_content.append({"type": "text", "text": sanitize(playbook.read_text(encoding="utf-8"))})
            elif name == "get_specialist_profile":
                role_id = resolve_role(args["role"])
                mode = args.get("output_mode") or default_output_mode
                text = sanitize(build_specialist_instructions(
                    role_id, output_mode=mode, agents_path=agents_path
                ))
            elif name == "get_protocol_playbook":
                proto_id = resolve_protocol(args["protocol"])
                p = PROTOCOLS[proto_id]
                neutral = bool(args.get("neutral", True))
                payload = {
                    "id": p.id,
                    "name": p.neutral_name if neutral else p.hawkins_name,
                    "default_posture": p.default_posture,
                    "summary": p.summary,
                    "deliverable": p.deliverable,
                    "default_crew": [
                        SPECIALISTS[r].neutral_title if neutral else SPECIALISTS[r].character
                        for r in p.default_crew
                    ],
                }
                text = json.dumps(sanitize(payload), indent=2)
            elif name == "de_theme_text":
                text = sanitize(de_theme_text(args["text"]))
            else:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": sanitize(f"Unknown tool: {name}")},
                }
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": text}, *extra_content], "isError": False},
            }
        except Exception as exc:
            try:
                message = sanitize(f"Error: {exc}")
            except RedactionError as failure:
                message = str(failure)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": message}], "isError": True},
            }

    if req_id is None:
        return None
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": sanitize(f"Method not found: {method}")},
    }


def main(argv: list[str] | None = None) -> int:
    parser = DiagnosticParser(description="HAWKINS Middleman MCP stdio server.")
    parser.add_argument(
        "--output-mode",
        choices=("adaptive", "neutral", "themed"),
        default="adaptive",
    )
    args = parser.parse_args(argv)
    agents_path = HERE / "AGENTS.md"
    if not agents_path.is_file():
        agents_path = None

    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as exc:
            resp = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
            continue

        resp = handle_request(msg, default_output_mode=args.output_mode, agents_path=agents_path)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
