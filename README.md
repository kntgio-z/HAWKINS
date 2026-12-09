<div align="center">

<img src="assets/hawkins-logo.png" alt="HAWKINS logo" width="160">

# HAWKINS

[![Last Commit](https://img.shields.io/github/last-commit/kntgio-z/HAWKINS?style=flat-square&color=18181b&labelColor=09090b)](https://github.com/kntgio-z/HAWKINS/commits/main)
[![GitHub Stars](https://img.shields.io/github/stars/kntgio-z/HAWKINS?style=flat-square&color=18181b&labelColor=09090b)](https://github.com/kntgio-z/HAWKINS/stargazers)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-18181b?style=flat-square&logo=python&logoColor=white&labelColor=09090b)](#quick-install)

</div>

HAWKINS gives your coding agent a **simple engineering workflow**: understand the task, assign clear ownership, make the change, check it, and report the result. It supplies workflow instructions, specialist role profiles and optional Python tools. Your coding tool runs the work using its existing models, tools and permissions.

Use it for fixes, features, reviews, tests and documentation. Start with one owner; use specialists when the task needs them. You can describe your task normally without learning the role names.

## Quick install

Choose **one** installation path:

| Your goal | Start here | What you get |
| --- | --- | --- |
| Use HAWKINS in Codex or Claude Code | [Plugin](#plugin-codex-or-claude-code) | The workflow skill, available without project setup |
| Use another coding tool, or share guides and profiles with a team | [Standalone CLI](#standalone-cli) | An installer for user or project instructions |

You need your coding tool installed and usable, plus Git to clone this repository. The standalone CLI and plugin-driven setup need Python 3.10+. Using the plugin's workflow instructions alone does not require Python.

### Plugin: Codex or Claude Code

Run this in a **terminal**, from a directory outside your application repository:

```sh
git clone https://github.com/kntgio-z/HAWKINS.git
```

For **Codex**, run in the same terminal directory:

```sh
codex plugin marketplace add ./HAWKINS
codex plugin add hawkins@hawkins
```

For **Claude Code**, open Claude Code and enter these as **two separate chat prompts**. Replace the path with the absolute path of the checkout you just cloned:

```text
/plugin marketplace add /absolute/path/to/HAWKINS
/plugin install hawkins@hawkins
```

Reload your coding tool, open your application project, and try the [first task](#try-your-first-task). The tool may show a namespaced HAWKINS entry in its skill picker; select that entry if the short name is not recognized. The host manages its plugin cache. See [plugin setup](SETUP.md#plugin-installation) for details.

### Standalone CLI

Use this path if you want project instructions or prefer a standalone skill. From a terminal outside your application repository:

```sh
git clone https://github.com/kntgio-z/HAWKINS.git
python -m pip install -e ./HAWKINS
```

If you already cloned HAWKINS, skip the clone and use that checkout's path. Use `python3` if your system requires it, or `py -3` on Windows. Keep the checkout in place: this editable installation reads its files. Use a Python virtual environment if your system requires one for package installation.

Then choose where the instructions belong:

**For one project and its team**, run from your application repository, replacing `codex` with your [target](#supported-targets):

```sh
cd path/to/my-app
hawkins --init --target codex
```

Setup detects the stack and likely checks, asks about purpose and constraints, previews files, and asks before applying. It writes project guides, role profiles and skills for the selected target, plus `.hawkins.md` context. Review the detected checks. You can commit the generated instructions and context to share them; keep `.hawkins-workflow.sqlite3` local if you later use the recorder. For an existing root guide, see [conflict handling](#existing-instruction-files) before applying.

**For yourself across projects** (Codex and Claude Code only):

```sh
hawkins --global --target codex
hawkins --global --target codex --apply
```

The first command previews; the second writes to your user skill directory. Use `--target claude` for Claude Code, or `--target codex,claude` for both. This installs workflow instructions without project files, native specialist profiles or a local recorder runtime.

Reload your coding tool after installation. See [setup and troubleshooting](SETUP.md) for updates, external context, installation without the CLI and all setup flags.

## Try your first task

In your coding tool's **chat**, with your application project open, ask for a read-only review:

```text
$hawkins review this project's README for unclear setup instructions
```

That is the Codex form. In Claude Code and other slash-command tools, use:

```text
/hawkins review this project's README for unclear setup instructions
```

Expect findings about the README with locations and suggested fixes. Review requests stay read-only. For implementation, try `$hawkins fix stale search results and verify the regression` (or the slash form). The agent should make the change and report its checks and any gaps. Actual edits, checks and delegation depend on the tools and permissions your host provides.

If HAWKINS is missing, check the installed skill/plugin list and reload the tool. For a standalone project install, run `hawkins --doctor --target codex` from the project root, substituting your target. Diagnostics inspect installed files and metadata; they do not prove a live task works.

### Do I need init?

Plugin and global-skill users can start tasks immediately. Send `$hawkins init` or `/hawkins init` in chat when you want to save project context or install project-specific guides and profiles. The agent asks which installation scope you want before setup. Choose the current project if its team should share the files. If you already ran `hawkins --init`, you have performed project setup.

For an existing project setup, use the [refresh procedure](SETUP.md#conflicts-updates-and-diagnostics). To keep project context outside the repository, see [external context](SETUP.md#project-installation).

## Use it

These examples use the slash form; replace `/hawkins` with `$hawkins` in Codex. Enter them in your coding tool's chat.

| Request | Result |
| --- | --- |
| `/hawkins fix stale search results` | Investigate, fix the owning code, and verify the regression |
| `/hawkins review my PR against main` | Read-only findings with locations and impact |
| `/hawkins plan CSV export` | Scope, boundaries, and acceptance examples |
| `/hawkins docs update local setup` | Update and check the relevant documentation |
| `/hawkins list agents` | List the coordinator and seven specialist roles |
| `/hawkins:nancy write a regression test` | Request the QA role directly |

Role suffixes such as `:nancy` are HAWKINS routing shorthand. Before project setup, the main skill interprets them; they do not imply a separately registered command or a separate agent session. Project setup adds coordinator/specialist skills and native agent profiles where the host supports them. With no trailing task, the selected role uses the current task.

## How it works

The coordinator interprets your request, selects relevant responsibilities and integrates the result. A small task can stay with one owner. When the host supports subagents, the coordinator can delegate defined deliverables; otherwise it performs the responsibilities sequentially. Written role instructions do not change the host's permissions.

Reviews, plans and incident investigations begin read-only. Implementation needs an implementation request; a release review does not authorize deployment.

### Routing examples

Each internal protocol has a plain-English alias used by `adaptive`/`neutral` output and the MCP tools (`incident` = Code Red, `root_cause` = The Upside Down, `release_review` = The Gate, `experiment` = Hawkins Lab, `full_delivery` = The Party):

| Example prompt | Protocol alias | Planned roles in order |
| --- | --- | --- |
| Live customers are seeing duplicate orders after deploy | `incident` | steve, nancy, eleven, dustin, robin |
| Investigate stale search results: the old response overwrites newer results | `root_cause` | nancy, dustin |
| Review my PR for layout regressions | `release_review` | eleven, nancy, dustin, max |
| Benchmark backend latency with synthetic data | `experiment` | dustin, nancy |
| Build a multi-tenant dashboard end-to-end | `full_delivery` | eleven, dustin, max, nancy |
| Add an end-to-end test for the API response parser | `focused_delivery` | nancy |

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

These are project-installer targets for `--target`. Plugin installation and standalone user installation support Codex and Claude Code. The files below are the main entry points; the [setup guide](SETUP.md) describes installation scope and runtime contents. Generated profiles still depend on discovery and delegation support in the running host.

| Target              | Main generated files                                                                                               |
| ------------------- | ------------------------------------------------------------------------------------------------------------- |
| `universal`         | `AGENTS.md`, `.hawkins/workflow.json`, `.agents/skills/hawkins/*`                                               |
| `codex`             | `AGENTS.md`, `.codex/agents/*.toml`, `.agents/skills/hawkins/*`                                                 |
| `claude`            | `CLAUDE.md`, `.claude/agents/*.md`, `.claude/skills/hawkins-middleman/SKILL.md`, `.claude/skills/hawkins/*`     |
| `cursor`            | `.cursor/rules/hawkins-middleman.mdc`, `.cursor/rules/hawkins-specialists.mdc`, `.cursor/agents/*.md`, `.cursor/skills/hawkins/*` |
| `gemini`            | `GEMINI.md`, `.gemini/agents/*.md`, `.gemini/skills/hawkins/*`                                                  |
| `copilot`           | `.github/copilot-instructions.md`, `.github/agents/*.agent.md`, `.github/skills/hawkins/*`                      |
| `opencode`          | `AGENTS.md`, `.opencode/agents/*.md`, `.opencode/skills/hawkins/*`                                              |
| `windsurf`          | `.windsurf/rules/hawkins.md`, `.windsurf/skills/hawkins/*`                                                      |
| `mcp`               | `.hawkins/mcp_server.py`, `.hawkins/mcp-config.example.json`                                                  |
| `antigravity`       | `.agents/agents/*.md`, `.agents/rules/AGENTS.md`, `.agents/skills/*/SKILL.md` |

## Existing instruction files

The installer leaves matching files alone and reports differing files as conflicts before writing. Use `--roles-only` to keep an existing root project guide, then merge any desired HAWKINS guidance manually. This flag does not resolve conflicts in other generated files. See [conflicts, updates and diagnostics](SETUP.md#conflicts-updates-and-diagnostics).

## Optional configuration and tools

The default `adaptive` voice uses plain engineering titles unless you use character names. Choose `--output-mode neutral` during installation to always use plain titles, or `themed` for concise character labels.

You can tune workflow cases, companion features and model choices in `.hawkins/config.json`; no configuration file is needed to start. Enabled integrations apply only when relevant and authorized. Model overrides require validated host support; subagents otherwise inherit the parent model. See [configuration examples](skills/hawkins/reference/setup.md#optional-integrations-and-models).

[Ponytail](https://github.com/DietrichGebert/ponytail) and [Impeccable](https://github.com/pbakaus/impeccable) are optional companion skills for code and UI work. HAWKINS does not bundle or require them. Without them, the workflow uses its built-in guidance and reports limitations relevant to the task.

For ordinary work, ask in chat and read the agent's checks and handoff. For longer work, the optional recorder can save progress and evidence locally. See the [usage reference](docs/usage.md) for the recorder walkthrough, recovery, CLI prompt previews, MCP setup and companion reports.

## Development

See the [development documentation](docs/development/README.md) for contributor checks, design notes, audits, measurements and historical verification records.
