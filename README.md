<div align="center">

<img src="assets/hawkins-logo.png" alt="HAWKINS plugin logo" width="160">

# HAWKINS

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
   - `neutral`: instructs the agent to use neutral titles in its replies.
   - `themed`: allows concise coordination labels without roleplay.
3. **Single source of truth (`AGENTS.md`, `core/schema.py`)**  
   `setup_plugin.py` and `core/adapters.py` compile the canonical role definitions and translator rules into native files for supported agent harnesses.

The installer generates project instructions and specialist profiles for the targets below. The Python translator is a standalone CLI and MCP tool. An agent reading a generated guide can apply the routing instructions directly. Delegation and permission enforcement depend on the host.

## Using HAWKINS

In a project with the generated guide, describe the outcome in ordinary language. For example, ask the agent to investigate stale search results, list the engineering roles, or use the backend specialist to trace an API error. In Codex the repository's marketplace entry provides the `$hawkins` shortcut. Use `$hawkins list agents` or `$hawkins use dustin` with the task. A generated `codex-marketplace` bundle also contains individual role shortcuts such as `$hawkins-dustin`.

The CLI and MCP return routing data. Their diagnostic output can include internal role and protocol identifiers in every voice mode. The voice setting governs the agent's intended user-facing prose.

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

| Example prompt | Protocol alias | Assigned roles in order |
| --- | --- | --- |
| Live customers are seeing duplicate orders after deploy | `incident` | steve, nancy, eleven, dustin, robin |
| Investigate stale search results: the old response overwrites newer results | `root_cause` | nancy, dustin |
| Review my PR for layout regressions | `release_review` | eleven, nancy, dustin, max |
| Benchmark backend latency with synthetic data | `experiment` | dustin, nancy |
| Build a multi-tenant dashboard end-to-end | `full_delivery` | mike, eleven, dustin, max, nancy, steve, robin |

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

    MD["Project Guides<br/>universal · windsurf"]
    AGENTS["Generated Agent Profiles<br/>codex · claude · cursor · gemini · copilot · opencode · antigravity"]
    CAT["Marketplace Catalog and Skills<br/>codex-marketplace"]
    MCP["MCP Stdio Server<br/>mcp (.hawkins/mcp_server.py)"]

    SRC --> BUILD
    BUILD --> MD
    BUILD --> AGENTS
    BUILD --> CAT
    BUILD --> MCP

    classDef accent fill:#7f1d1d,stroke:#b91c1c,stroke-width:1.5px,color:#f4f4f5
    classDef dark fill:#18181b,stroke:#52525b,stroke-width:1px,color:#f4f4f5
    classDef muted fill:#27272a,stroke:#52525b,stroke-width:1px,color:#e4e4e7

    class BUILD accent
    class SRC dark
    class MD,AGENTS,MCP muted
```

| Target              | Main generated files                                                                                               |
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
| `codex-marketplace` | `.agents/plugins/marketplace.json`, `.codex-plugin/plugin.json`, logo and role skills |

The [context measurements](docs/context-size.md) list guide sizes and explain how each adapter makes the full specialist instructions available.

## Quick install

Requires Python 3.10+ and uses the standard library. Choose one example and run it from the HAWKINS checkout against an existing project directory. Omit `--apply` for a preview.

```sh
# Universal (AGENTS.md + manifest)
python3 setup_plugin.py ~/projects/my-app --apply

# Claude Code
python3 setup_plugin.py ~/projects/my-app --target claude --apply

# Codex CLI
python3 setup_plugin.py ~/projects/my-app --target codex --apply

# Multiple harnesses at once
python3 setup_plugin.py ~/projects/my-app --target codex,claude,cursor,mcp --apply

# Request neutral voice for configurable guides and specialist profiles
python3 setup_plugin.py ~/projects/my-app --target all --output-mode neutral --apply
```

On Windows PowerShell, substitute `py -3` for `python3`.

Marketplace role shortcuts use adaptive instructions. The standalone Antigravity lead profile uses the canonical lead instructions.

### Setup health check

Run `python -B setup_plugin.py . --doctor --target codex` from the checkout, substituting the project directory for `.` when checking another workspace. The command reports Git working-tree state, Python version, adapter validation, discoverable host version and companion metadata. It leaves project files alone. Use `--target all` to inspect every supported adapter.

Exit code 1 indicates a failed check. An unavailable optional check is reported separately. Host version detection reads recognized npm package metadata. For desktop or standalone installs, check the version in the host. The repository declares no per-host minimum version, so adapter validation alone cannot establish live client compatibility.

### Codex wrapper and upgrades

`setup_hawkins.py` defaults to the Codex target. Use `--upgrade` for a recognized legacy installation with all original files intact. The preview checks their hashes. Applying the upgrade backs up those files beside the project directory.

```sh
python3 setup_hawkins.py ~/projects/my-app --upgrade
python3 setup_hawkins.py ~/projects/my-app --upgrade --apply
```

### Install this repository as a plugin

**Codex.** The repository includes a local marketplace catalog at `.agents/plugins/marketplace.json`. To generate a separate marketplace directory with the lead and seven specialist shortcuts, use the installer with `--target codex-marketplace --apply` and select that directory in a host that supports local marketplace sources.

**Claude Code and Antigravity.** Generate the project files with `--target claude --apply` or `--target antigravity --apply`. The Antigravity adapter writes the manifest, logo, `rules/AGENTS.md` and agent profiles together. The offline suite verifies generated files. Live client loading requires a separate check in the intended host.

### Existing instruction files

The installer compares the files selected by the target. It preserves matching files and reports conflicts before writing. To keep an existing project guide, merge the instructions you need and run the same target with `--roles-only --apply`. Review any remaining conflicts in the other generated files.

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
- `get_protocol_playbook` — returns the protocol summary, posture, default crew and deliverable by alias (`incident`, `root_cause`, `release_review`, `experiment`, `full_delivery`) or internal ID
- `de_theme_text` — replaces Hawkins references with plain engineering titles

## Resuming a task and recording evidence

After the [quick install](#quick-install) with the universal or MCP target, run the workflow CLI from the project root. With another target, substitute the absolute path to the checkout's `workflow.py`. The [architecture](#how-it-works) describes routing. The local CLI persists phase outputs, evidence, failures and the handoff ledger in `.hawkins-workflow.sqlite3`. Keep this file local. Instruction-only hosts use the same fields in a written handoff and disclose that persistence and automatic gates are unavailable. See [generated host controls](production-readiness/host-controls.md).

Try this in a disposable workspace containing the universal bundle and a `result.txt` file whose exact contents are the two bytes `42`. Each invocation resumes the same task.

```sh
python .hawkins/workflow.py sample start --goal "Verify the saved result" --host universal
python .hawkins/workflow.py sample advance Discover "The stored result should be 42"
python .hawkins/workflow.py sample advance Plan "Read the real file" --boundary filesystem
python .hawkins/workflow.py sample advance Execute "Prepared result.txt"
python .hawkins/workflow.py sample check --file result.txt --boundary filesystem -- python -c "from pathlib import Path; assert Path('result.txt').read_bytes() == b'42'"
python .hawkins/workflow.py sample advance Verify "The persisted bytes match"
python .hawkins/workflow.py sample advance Review "Reviewed the assertion and its inputs"
python .hawkins/workflow.py sample advance Handoff "Delivered the verified result"
python .hawkins/workflow.py sample status
```

An Evidence Block captured by that check is shown below. The revision fingerprints the contents and names of all declared files. Repeat `--file` for each relevant source, test and configuration file, including paths whose deletion matters. Use multiple checks for separate claims. Record a manual observation with `observe "description"`. Observations can add context but cannot satisfy verification.

```json
{
  "kind": "command",
  "command": ["python", "-c", "from pathlib import Path; assert Path('result.txt').read_bytes() == b'42'"],
  "files": ["result.txt"],
  "revision": "e2e96737a4126a80ba4661780a39f36d9e68fc0dbc242f7aa4be666e10cd64cb",
  "boundary": "filesystem",
  "exit_code": 0,
  "summary": "(no command output)",
  "skipped": false,
  "mocked_subject": false,
  "changed_during_check": false
}
```

An invalid claim such as `{"kind":"command","summary":"tests passed"}` lacks the command, exit code and fingerprint. A nonzero exit, stale inputs, declared mock of the subject or skipped assertions also block the gate. Review the actual assertions, command and file scope. Pass `--skipped` or `--mocked-subject` where applicable. The runner also recognizes common skip summaries. It cannot infer whether a command exercises the claimed behavior.

| Change | Evidence to plan |
| --- | --- |
| API or authorization | `http` against a local endpoint, including the denied case when relevant |
| Persistence or migration | `storage` against a disposable database |
| UI | `rendering` from an actual renderer |
| CLI or installation | `process` for the command or `filesystem` for its written output |
| No relevant or safe boundary | `--no-boundary "reason"` in Plan records the gap in the ledger |

Repeat `--boundary` in Plan for multiple required checks. Use the default `unit` label for isolated checks. A reviewer confirms that each labeled command actually crosses its stated boundary. Add unrun work with `--gap "description"` on a phase advance. Render the final **Skipped / Not Checked / Known Risks** section from the ledger, writing **None** for an empty list.

### Recovering from a blocked workflow

- Run `status` with the original task ID and working directory. A blocked task returns exit code 1 and records the step, original reason and recovery action. Status resumes without replaying commands.
- Record tool failures with `fail hook "reason"` or `fail timeout "reason"`. On a timeout or interruption, inspect partial writes and running child processes first. Reconcile the affected system and use `retry "what was inspected or fixed"` to unlock the step. In Verify this archives the old evidence and requires fresh checks. A retry never executes the original command.
- After editing reviewed files, use `reverify` from Review, Handoff or Complete and repeat Verify through Handoff. Status also checks freshness at those phases. A blocked state requires reconciliation first.
- For setup conflicts, preview again and compare the named files with the project's copies. Follow the [existing instruction file procedure](#existing-instruction-files). If a target rejects an entrypoint, confirm the target, working directory, installed files and Python executable against [CLI and MCP usage](#cli-and-mcp-usage). A host without shell access uses the written fallback above.
- At task start the CLI checks recognized companion metadata and stores a capability registry. Missing or unreadable metadata selects built-in checks. Set `HAWKINS_SKILLS_DIR` for a host-specific skills directory. A detected skill does not establish that its hooks actually ran.
- Credential-like fields and recognized token patterns are masked before workflow output or storage. Set `HAWKINS_REDACT_ENV` to comma- or space-separated names for additional sensitive environment values. Supply credentials through your environment. Shell history, child-created artifacts and files handled by the host have their own disclosure boundaries.

## Optional integrations

During Plan, use `--work ui` or `--work code` to request the relevant companion checks. The workflow records host-reported findings, resolutions and availability gaps. See [recording companion reviews](docs/companion-review.md).

Shared rules 1 and 2 work standalone and do not bundle or require external tools:

- **Code structure (Rule 1):** host-reported review and debt findings from [Ponytail](https://github.com/DietrichGebert/ponytail).
- **Frontend & UI quality (Rule 2):** host-reported UI findings from [Impeccable](https://github.com/pbakaus/impeccable).

## Verification

Run the offline Python suite from the checkout. Installer and workflow tests use temporary projects. The [PulseLedger protocol](benchmarks/README.md) describes the separate controlled benchmark and its additional prerequisites.

```sh
python3 -m unittest discover -s tests -v
```

---

<div align="center">

```text
───────────────────────  (( ◉ ))  OVER AND OUT  ───────────────────────
```

</div>
