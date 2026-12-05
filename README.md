<div align="center">

<img src="assets/hawkins-logo.png" alt="HAWKINS plugin logo" width="160">

# HAWKINS

[![GitHub Release](https://img.shields.io/github/v/release/kntgio-z/HAWKINS?style=flat-square&color=991b1b&labelColor=09090b)](https://github.com/kntgio-z/HAWKINS/releases)
[![Tests](https://img.shields.io/github/actions/workflow/status/kntgio-z/HAWKINS/test.yml?style=flat-square&label=tests&labelColor=09090b)](https://github.com/kntgio-z/HAWKINS/actions)
[![License](https://img.shields.io/github/license/kntgio-z/HAWKINS?style=flat-square&color=18181b&labelColor=09090b)](https://github.com/kntgio-z/HAWKINS/blob/main/LICENSE)
[![Last Commit](https://img.shields.io/github/last-commit/kntgio-z/HAWKINS?style=flat-square&color=18181b&labelColor=09090b)](https://github.com/kntgio-z/HAWKINS/commits/main)
[![GitHub Stars](https://img.shields.io/github/stars/kntgio-z/HAWKINS?style=flat-square&color=18181b&labelColor=09090b)](https://github.com/kntgio-z/HAWKINS/stargazers)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-18181b?style=flat-square&logo=python&logoColor=white&labelColor=09090b)](#quick-install)

</div>

An eight-role engineering workflow plugin for coding agents.

## How it works

1. **Silent translation (`Step 0`, `core/translator.py`, `mcp_server.py`)**  
   Plain prompts such as _"old search results overwrite newer ones"_ or _"revoked guests can still export CSVs"_ are mapped internally to a workflow posture, minimal specialist crew, invariants, and verification checks.
2. **Adaptive output mirroring**
   - `adaptive` (default): keeps character and protocol names internal unless the user introduces them; user-facing output uses plain titles (`Backend`, `Frontend & Accessibility`, `QA & Debugging`, `Security`, `CI & Release`, `Product Spec`, `Docs`).
   - `neutral`: hides themed names in all user-facing output.
   - `themed`: allows concise coordination labels without roleplay.
3. **Single source of truth (`AGENTS.md`, `core/schema.py`)**  
   `setup_plugin.py` and `core/adapters.py` compile the canonical role definitions and translator rules into native files for supported agent harnesses.

The repository also includes native Codex and Antigravity plugin entry points. Codex reads `.agents/plugins/marketplace.json`; Antigravity reads `.antigravity-plugin/plugin.json` and the root `agents/` and `rules/` folders.

## Using HAWKINS

After installing the Codex marketplace plugin, type `$` and select the bundled `hawkins` skill. On other hosts, use `/hawkins` as prompt shorthand if the host passes it through to the agent. If the slash picker intercepts it, use the plain language request instead.

| What you want | Codex skill | Other agents (prompt shorthand) |
| --- | --- | --- |
| Route the current task | `$hawkins` | `/hawkins` |
| Start a new task | `$hawkins Investigate the stale search bug` | `/hawkins Investigate the stale search bug` |
| List the agents | `$hawkins list agents` | `/hawkins list agents` |
| Request a specific role | `$hawkins use dustin to trace the API error` | `/hawkins:dustin Trace the API error` |

The `:<role>` suffix is prompt shorthand. If your host uses a command picker, select its HAWKINS entry and put the role in the message, for example “Use dustin to trace the API error.” If the host doesn't offer a HAWKINS command, use the same plain language request with the HAWKINS instructions loaded. See [the role lineup](#roles-and-neutral-titles) for all role IDs.

```mermaid
flowchart TB
    PROMPT["Plain-English Engineering Prompt"]
    MID["Step 0 · Translator (Middleman)<br/>core/translator.py · mcp_server.py"]
    LEAD["Lead & Integrator (hopper)<br/>Scope · Disjoint ownership · Verification"]

    subgraph RO["Read-Only Review"]
        direction LR
        MIKE["Product Spec<br/>mike"]
        ELEVEN["Security & Privacy<br/>eleven"]
    end

    subgraph IMPL["Implementation"]
        direction LR
        DUSTIN["Backend & Arch<br/>dustin"]
        MAX["Frontend & A11y<br/>max"]
    end

    subgraph VERIFY["Verification & Ops"]
        direction LR
        NANCY["QA & Debugging<br/>nancy"]
        STEVE["CI & Release<br/>steve"]
        ROBIN["Docs & DX<br/>robin"]
    end

    VOICE["Output Mirror<br/>adaptive | neutral | themed"]

    PROMPT --> MID --> LEAD
    LEAD --> RO
    LEAD --> IMPL
    LEAD --> VERIFY
    RO -.-> IMPL
    IMPL -.-> VERIFY
    VERIFY --> LEAD --> VOICE

    classDef accent fill:#7f1d1d,stroke:#b91c1c,stroke-width:1.5px,color:#f4f4f5
    classDef dark fill:#18181b,stroke:#52525b,stroke-width:1px,color:#f4f4f5
    classDef muted fill:#27272a,stroke:#52525b,stroke-width:1px,color:#e4e4e7

    class MID,LEAD accent
    class PROMPT,VOICE dark
    class MIKE,ELEVEN,DUSTIN,MAX,NANCY,STEVE,ROBIN muted
```

### Routing examples

| Prompt pattern                         | Neutral protocol | Default posture               | Minimal crew                                                       |
| -------------------------------------- | ---------------- | ----------------------------- | ------------------------------------------------------------------ |
| Live outage or regression after deploy | `incident`       | Read-only containment first   | `steve` → `nancy` → `eleven` → `dustin`/`max` → `robin`            |
| Race condition or flaky bug            | `root_cause`     | Reproduce first, minimal fix  | `nancy` → `dustin`/`max` → `nancy`                                 |
| Pre-merge PR audit                     | `release_review` | Strictly read-only            | `eleven` + `nancy` + `dustin` + `max`                              |
| Benchmark or prototype                 | `experiment`     | Isolated from production path | `dustin`/`max` → `nancy`                                           |
| Cross-cutting feature build            | `full_delivery`  | Staged handoffs across roles  | `mike` + `eleven` → `dustin` + `max` → `nancy` + `steve` + `robin` |

## Roles and neutral titles

| Internal ID | Character (internal) | Neutral title                     | Default access | Primary focus                                                      |
| ----------- | -------------------- | --------------------------------- | -------------- | ------------------------------------------------------------------ |
| `hopper`    | Jim Hopper           | Lead & Integrator                 | Coordinator    | Intent translation, scoping, delegation, integration, final proof  |
| `dustin`    | Dustin Henderson     | Backend & Architecture Engineer   | Read-write     | Business logic, APIs, data access, performance, refactoring        |
| `max`       | Max Mayfield         | Frontend & Accessibility Engineer | Read-write     | UI components, responsive layout, interaction states, a11y         |
| `nancy`     | Nancy Wheeler        | QA & Debugging Investigator       | Read-write     | Minimal repros, root-cause tracing, deterministic regression tests |
| `robin`     | Robin Buckley        | Documentation & DX Curator        | Read-write     | READMEs, onboarding, API references, runbooks, release notes       |
| `mike`      | Mike Wheeler         | Product & Requirements Planner    | Read-only      | User journeys, scope boundaries, acceptance criteria               |
| `eleven`    | Eleven               | Security & Privacy Reviewer       | Read-only      | AuthZ, tenant isolation, PII/log exposure, trust boundaries        |
| `steve`     | Steve Harrington     | CI & Release Reliability Engineer | Read-write     | Pipelines, build drift, rollout health, incident recovery          |

## Supported targets

```mermaid
flowchart LR
    SRC["Canonical Source<br/>AGENTS.md<br/>core/schema.py<br/>core/translator.py"]
    BUILD["setup_plugin.py<br/>core/adapters.py"]

    MD["Instruction-File Hosts<br/>universal · opencode · windsurf"]
    AGENTS["Subagent-Capable Hosts<br/>codex · claude · cursor · gemini · copilot"]
    MCP["MCP Stdio Server<br/>mcp (.hawkins/mcp_server.py)"]

    SRC --> BUILD
    BUILD --> MD
    BUILD --> AGENTS
    BUILD --> MCP

    classDef accent fill:#7f1d1d,stroke:#b91c1c,stroke-width:1.5px,color:#f4f4f5
    classDef dark fill:#18181b,stroke:#52525b,stroke-width:1px,color:#f4f4f5
    classDef muted fill:#27272a,stroke:#52525b,stroke-width:1px,color:#e4e4e7

    class BUILD accent
    class SRC dark
    class MD,AGENTS,MCP muted
```

| Target              | Generated files                                                                                               |
| ------------------- | ------------------------------------------------------------------------------------------------------------- |
| `universal`         | `AGENTS.md`, `.hawkins/plugin.json`                                                                           |
| `codex`             | `AGENTS.md`, `.codex/agents/*.toml`                                                                           |
| `claude`            | `CLAUDE.md`, `.claude/agents/*.md`, `.claude/skills/hawkins-middleman/SKILL.md`, `.claude-plugin/plugin.json` |
| `cursor`            | `.cursor/rules/hawkins-middleman.mdc`, `.cursor/rules/hawkins-specialists.mdc`, `.cursor/agents/*.md`         |
| `gemini`            | `GEMINI.md`, `.gemini/agents/*.md`                                                                            |
| `copilot`           | `.github/copilot-instructions.md`, `.github/agents/*.agent.md`                                                |
| `opencode`          | `AGENTS.md`, `.opencode/agents/*.md`                                                                          |
| `windsurf`          | `.windsurf/rules/hawkins.md`                                                                                  |
| `mcp`               | `.hawkins/mcp_server.py`, `.hawkins/mcp-config.example.json`                                                  |
| `antigravity`       | `.antigravity-plugin/plugin.json`, `agents/*.md`, `rules/AGENTS.md`                                           |

## Quick install

Requires Python 3.10+ (standard library only). Extract the plugin outside your target repository. Commands default to dry-run preview; pass `--apply` to write files.

```sh
# Universal (AGENTS.md + manifest)
python3 setup_plugin.py ~/projects/my-app --apply

# Claude Code
python3 setup_plugin.py ~/projects/my-app --target claude --apply

# Codex CLI
python3 setup_plugin.py ~/projects/my-app --target codex --apply

# Multiple harnesses at once
python3 setup_plugin.py ~/projects/my-app --target codex,claude,cursor,mcp --apply

# All targets in strict neutral mode
python3 setup_plugin.py ~/projects/my-app --target all --output-mode neutral --apply
```

On Windows PowerShell, substitute `py -3` for `python3`.

### Codex wrapper and upgrades

Existing scripts calling `setup_hawkins.py` remain supported and default to `--target codex`:

```sh
python3 setup_hawkins.py ~/projects/my-app --upgrade
python3 setup_hawkins.py ~/projects/my-app --upgrade --apply
```

### Install this repository as a plugin

**Codex:** add this repository as a marketplace source (Codex CLI: `codex plugin marketplace add kntgio-z/HAWKINS`), then install `hawkins-engineering-team` from the `hawkins` marketplace. For a local checkout, add the repository folder as a local marketplace source in Codex. The included `.agents/plugins/marketplace.json` catalogs this repository root as the plugin.

**Claude Code:** add the GitHub repository as a marketplace with `/plugin marketplace add kntgio-z/HAWKINS`, then install `hawkins-engineering-team`. Claude's marketplace format is also recognized from this repository's `.agents/plugins/marketplace.json`; the generated Claude-specific files remain available through `python3 setup_plugin.py <project> --target claude --apply`.

**Antigravity:** install from the repository URL or local checkout with `agy plugin install <path-or-repository>`. Validate with `agy plugin validate .`. Its manifest is `.antigravity-plugin/plugin.json`; plugin instructions and agents are in `rules/` and `agents/`.

The same repo includes setup adapters for Cursor, Gemini CLI, GitHub Copilot, OpenCode, Windsurf and MCP. Use the command below to generate their native files in a target project.

### Existing instruction files

If your repository already has an `AGENTS.md`, `CLAUDE.md`, or `GEMINI.md`, the installer exits without writing. Merge the desired sections manually, then run with `--roles-only --apply`.

## CLI and MCP usage

### CLI preview

Inspect how a plain-English prompt is classified and routed:

```sh
python3 -m core.translator "The checkout button double-submits on mobile at 360px"
python3 -m core.translator "Review my PR against main without editing files" --format json
```

### MCP server

Install with `--target mcp --apply`, then register `.hawkins/mcp_server.py` in your MCP client (see `.hawkins/mcp-config.example.json`):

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

Exposed tools:

- `translate_prompt` — classifies a plain-English prompt and generates a routing brief
- `get_specialist_profile` — loads a role by internal ID (`dustin`) or neutral alias (`backend`)
- `get_protocol_playbook` — loads checklists by neutral name (`incident`, `root_cause`, `release_review`, `experiment`, `full_delivery`) or internal ID
- `de_theme_text` — replaces Hawkins references with plain engineering titles

## Optional integrations

Shared rules 1 and 2 work standalone and do not bundle or require external tools:

- **Code structure (Rule 1):** compatible with [Ponytail](https://github.com/DietrichGebert/ponytail).
- **Frontend & UI quality (Rule 2):** compatible with [Impeccable](https://github.com/pbakaus/impeccable).

## Verification

Run the offline test suite (uses temporary directories, no network access):

```sh
python3 -m unittest discover -s tests -v
```

---

<div align="center">

```text
───────────────────────  (( ◉ ))  OVER AND OUT  ───────────────────────
```

</div>
