# HAWKINS · Agent-Agnostic Engineering Team Plugin

An eight-role engineering workflow plugin that runs across any major coding agent and includes a **zero-jargon prompt translator (middleman)**—so users can type completely normal engineering prompts without ever mentioning Hawkins characters, locations, objects, or protocol names.

## What changed in this plugin architecture

1. **Zero-Jargon Translator / Middleman (`Step 0` + `core/translator.py` + `mcp_server.py`)**
   - Intercepts ordinary prompts like *"old search results overwrite newer ones"* or *"revoked guests can still export CSVs"* and silently maps them to the right workflow posture, smallest specialist crew, implicit invariants, and verification checks.
   - **Adaptive Output Mirroring (default):** If the user's prompt does not mention Hawkins terms, all character and protocol names stay strictly internal—user-facing responses use clean engineering titles (`Backend`, `Frontend & Accessibility`, `QA & Debugging`, `Security`, `CI & Release`, `Product Spec`, `Docs`). If the user explicitly uses Hawkins names, concise coordination labels are allowed (still with zero roleplay).
   - Configurable voice modes: `--output-mode adaptive` (default), `--output-mode neutral` (never expose theme terms), or `--output-mode themed`.
2. **True Agent-Agnostic Adapters (`setup_plugin.py` + `core/adapters.py`)**
   - Single canonical source of truth (`AGENTS.md` + `core/schema.py`) rendered into native formats for **9 targets**:
     - `universal` — `AGENTS.md` + `.hawkins/plugin.json`
     - `codex` — `AGENTS.md` + `.codex/agents/*.toml`
     - `claude` — `CLAUDE.md` + `.claude/agents/*.md` + `.claude/skills/hawkins-middleman/SKILL.md` + `.claude-plugin/plugin.json`
     - `cursor` — `.cursor/rules/hawkins-middleman.mdc` + `.cursor/rules/hawkins-specialists.mdc` + `.cursor/agents/*.md`
     - `gemini` — `GEMINI.md` + `.gemini/agents/*.md`
     - `copilot` — `.github/copilot-instructions.md` + `.github/agents/*.agent.md`
     - `opencode` — `AGENTS.md` + `.opencode/agents/*.md`
     - `windsurf` — `.windsurf/rules/hawkins.md`
     - `mcp` — `.hawkins/mcp_server.py` (zero-dependency Python stdlib JSON-RPC 2.0 MCP server) + `.hawkins/mcp-config.example.json`

## Internal roles & neutral equivalents

| Internal ID | Character (internal) | Neutral engineering title | Primary focus |
| --- | --- | --- | --- |
| `hopper` | Jim Hopper | Lead & Integrator | Intent translation, scoping, delegation, integration, final proof |
| `dustin` | Dustin Henderson | Backend & Architecture Engineer | Business logic, APIs, data access, performance, refactoring |
| `max` | Max Mayfield | Frontend & Accessibility Engineer | UI components, responsive layout, interaction states, a11y |
| `nancy` | Nancy Wheeler | QA & Debugging Investigator | Minimal repros, root-cause tracing, deterministic regression tests |
| `robin` | Robin Buckley | Documentation & DX Curator | READMEs, onboarding, API references, runbooks, release notes |
| `mike` | Mike Wheeler | Product & Requirements Planner | User journeys, scope boundaries, acceptance criteria (read-only default) |
| `eleven` | Eleven | Security & Privacy Reviewer | AuthZ, tenant isolation, PII/log exposure, trust boundaries (read-only default) |
| `steve` | Steve Harrington | CI & Release Reliability Engineer | Pipelines, build drift, rollout health, incident recovery |

## Quick install (Python 3.10+, stdlib only)

Extract the plugin outside your target repository. Every install command defaults to **dry-run preview**; add `--apply` to write files.

### Install for one or more harnesses

```sh
# Universal (AGENTS.md + manifest)
python3 setup_plugin.py ~/projects/my-app --apply

# Claude Code (CLAUDE.md + subagents + middleman skill + plugin manifest)
python3 setup_plugin.py ~/projects/my-app --target claude --apply

# Codex CLI (AGENTS.md + .codex/agents/*.toml)
python3 setup_plugin.py ~/projects/my-app --target codex --apply

# Multiple harnesses at once (e.g. Codex + Claude + Cursor + MCP server)
python3 setup_plugin.py ~/projects/my-app --target codex,claude,cursor,mcp --apply

# Strict neutral mode (never surface Hawkins labels even if referenced internally)
python3 setup_plugin.py ~/projects/my-app --target all --output-mode neutral --apply
```

On Windows PowerShell, substitute `py -3` for `python3`.

### Backwards-compatible Codex wrapper & upgrade

Existing scripts calling `setup_hawkins.py` continue to work unchanged (defaulting to `--target codex`):

```sh
python3 setup_hawkins.py ~/projects/my-app --upgrade
python3 setup_hawkins.py ~/projects/my-app --upgrade --apply
```

### Existing project instructions

If your repository already has an `AGENTS.md`, `CLAUDE.md`, or `GEMINI.md`, the installer stops before writing any files. Merge the relevant sections manually and rerun with `--roles-only --apply`.

## Using the Middleman via CLI or MCP

### CLI preview

Test how any plain-English prompt is classified and routed:

```sh
python3 -m core.translator "The checkout button double-submits on mobile at 360px"
python3 -m core.translator "Review my PR against main without editing files" --format json
```

### MCP server (works with any MCP-capable host)

Install with `--target mcp --apply`, then register `.hawkins/mcp_server.py` in your host's MCP config (see `.hawkins/mcp-config.example.json`):

```json
{
  "mcpServers": {
    "hawkins-middleman": {
      "command": "python3",
      "args": [".hawkins/mcp_server.py", "--output-mode", "adaptive"]
    }
  }
}
```

Exposed MCP tools:
- `translate_prompt` — Middleman classifier & brief generator for plain-English prompts
- `get_specialist_profile` — Loads any specialist profile by internal id (`dustin`) or neutral alias (`backend`)
- `get_protocol_playbook` — Loads workflow checklists by neutral name (`incident`, `root_cause`, `release_review`, `experiment`, `full_delivery`) or internal id
- `de_theme_text` — Neutralizes any Hawkins references into plain engineering titles

## Optional supervisor integrations

Shared rules 1 and 2 remain standalone and optional:
- **Code structure (Rule 1):** Works standalone or alongside [Ponytail](https://github.com/DietrichGebert/ponytail).
- **Frontend & UI quality (Rule 2):** Works standalone or alongside [Impeccable](https://github.com/pbakaus/impeccable).
- Neither tool is bundled, silently installed, or required.

## Verify the plugin

Run the offline test suite (uses temporary directories, zero network calls):

```sh
python3 -m unittest discover -s tests -v
```
