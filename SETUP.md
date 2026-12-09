# Set up HAWKINS

HAWKINS is a simple engineering workflow: start with one owner and relevant checks. Project context and specialist profiles are optional. Routine tasks use a short handoff; choose the [resumable recorder](docs/usage.md#resuming-a-task-and-recording-evidence) when interruption or traceability warrants it. For contributions, reuse existing capabilities and explain a concrete unmet need before adding dependencies, abstractions or mandatory steps; use the existing review rather than new bookkeeping.

## Plugin installation

Install one HAWKINS plugin with a single front-door skill. Clone this checkout outside your application repository. These commands use the local checkout, including changes that have not been published yet.

```sh
git clone https://github.com/kntgio-z/HAWKINS.git
codex plugin marketplace add ./HAWKINS
codex plugin add hawkins@hawkins
```

For an existing checkout, replace `./HAWKINS` with its absolute path. Reload Codex after installation. Use `$hawkins` for the main workflow; before project `init`, use the `$hawkins:<agent>` shorthand through that front door. After `init`, the selected harness receives the specialist agent profiles.

In Claude Code, run these as two separate prompts, using your checkout path:

```text
/plugin marketplace add /absolute/path/to/HAWKINS
/plugin install hawkins@hawkins
```

Then use `/hawkins` or `/hawkins:<agent>`. The harness controls picker labels and may display a namespaced workflow entry; select that entry and pass your task or `init` if it does not recognize the short form.

### Optional setup in agent chat

After installation, open your project and send `$hawkins init` (Codex) or `/hawkins init` (other agents) directly in the agent/harness chat. The agent first asks whether setup belongs in the current app/project or outside it as a user-level install, then delegates to the same CLI/setup engine described below. This keeps chat and CLI behavior identical, including generated files, conflicts, refreshes, and backups.

If you also want shared project guides or specialist profiles, request them explicitly or use the [project installer](#project-installation) below.

Both catalogs select `plugins/hawkins/`, rather than the repository root. Its manifests point at `skills/`, which contains only the front-door `hawkins` skill. The coding tool manages cache paths and plugin namespaces. Do not manually edit its cache. After init, the selected harness receives project-scoped role agents and instructions. This follows the [OpenAI plugin packaging format](https://developers.openai.com/plugins/build/plugins).

### Maintaining the plugin bundle

The checked-in `plugins/hawkins/` package contains the two host manifests, the front-door skill and a self-contained Python runtime. The launcher at `skills/hawkins/runtime/hawkins_cli.py` imports the implementation from the package root. This lets chat run setup without an installed CLI and keeps nested skill definitions out of discovery.

After changing canonical instructions in root `AGENTS.md` or `skills/`, regenerate and check the bundle before distributing it:

```sh
python scripts/build_plugin.py
python scripts/build_plugin.py --check
```

The builder copies an explicit list of required files. The check rejects stale, missing, or unexpected package files. Keep host manifest metadata in `plugins/hawkins/`; edit instruction sources at the repository root, not their generated copies.

## Standalone CLI installation

Use this alternative for a single standalone workflow skill or shared project guides/profiles. It does not register the separate plugin entries above.

```sh
python -m pip install -e /path/to/HAWKINS
```

Requires Python 3.10+. On Windows, substitute `py -3` for `python`. The editable install uses this checkout, so keep it in place.

## Choose an installation scope

| Scope | Use when | What it writes |
| --- | --- | --- |
| User (`--global`) | You want the skill across projects | A skill folder in your home directory |
| Project | Your team should share instructions and profiles | Files inside the selected repository |

### User installation: Codex and Claude Code

```sh
hawkins --global --target codex
hawkins --global --target codex --apply
```

Preview first, then apply. Use `--target claude` or `--target codex,claude` as needed.

| Tool | Installed folder |
| --- | --- |
| Codex | `~/.agents/skills/hawkins/` |
| Claude Code | `~/.claude/skills/hawkins/` |

The skill includes role and workflow instructions. It does not install host specialist profiles, a Python workflow runtime, or project context. Reload the host, open a project, and call `$hawkins <task>` (Codex) or `/hawkins <task>` (Claude Code). No project initialization is required. Existing project instructions still apply.

Global installation requires an explicit supported `--target`. Do not combine it with a project path, `--init`, `--refresh`, `--upgrade`, `--roles-only`, or `--doctor`. Other tools currently use project installation.

### Project installation

```sh
cd path/to/my-app
hawkins --init --target codex
```

Setup detects the stack and likely checks, asks up to four questions, shows the file plan, and asks to apply:

1. Which agent harnesses do you use? Choose one or more from the displayed options; detected tools are the default. Skipped when `--target` is supplied.
2. What does the project do, and who uses it?
3. What project-specific constraints or protected areas should be preserved?
4. Which verification commands should be used? Asked only when none were detected.

Press Enter to accept defaults. Harness options include every supported target listed below. Press Enter to keep repository detection (`universal` if none is detected), or pass `--target` to skip that question. Voice defaults to `adaptive`. Standard safeguards remain in place even when you leave constraints blank.

The CLI scans manifests and context filenames; an agent can read the actual documentation to avoid asking questions it already answers. Detected test commands are suggestions, so review them before relying on them.

Commit `.hawkins.md` and generated guides/profiles if the team should share them. Keep `.hawkins-workflow.sqlite3` local. Installing the skill globally does not require project files; explicitly invoking `/hawkins init` asks for the desired scope and runs the same setup engine.

For private or centrally managed context, set `HAWKINS_CONTEXT_DIR` to an external directory. Setup stores `.hawkins.md` in a subdirectory keyed by the checkout’s normalized absolute path. Use `hawkins --init --context-dir DIR` to override the directory for one setup run, then set `HAWKINS_CONTEXT_DIR` to that directory for later sessions. From the project root, `hawkins context` prints the first file it finds in this order: the project’s `.hawkins.md`, the nearest parent’s `.hawkins.md`, then the checkout’s external file. After moving a checkout or upgrading from a single shared external file, verify which project owns the old context before copying it to the new location.

## Useful commands

`--dry-run` and `--apply` are mutually exclusive; combining them exits without writing files. Installer flags must be spelled in full.

```sh
# Preview project setup without writing
hawkins --init --target codex --dry-run

# Apply detected defaults without questions or confirmation
hawkins --init --target codex --yes

# Keep an existing root instruction guide
hawkins --init --target codex --roles-only

# Refresh saved context and unchanged generated files, with backups
hawkins --init --target codex --refresh

# Install project instructions without context questions
hawkins --target codex --apply

# Read-only diagnostics
hawkins --doctor --target codex
```

Project targets: `universal`, `codex`, `claude`, `cursor`, `gemini`, `copilot`, `opencode`, `windsurf`, `mcp`, `antigravity`, or `all`. Combine them with commas. `universal` and `mcp` provide the local workflow runtime and MCP server; the `mcp` target also adds a client configuration example. See the [target files](README.md#supported-targets).

Use `--output-mode neutral` for plain engineering titles, or `themed` for concise character labels. The default `adaptive` mirrors your vocabulary.

### Preset answers

For automation or settings not asked interactively, save a JSON file and pass `--answers`:

```json
{
  "targets": ["codex"],
  "output_mode": "neutral",
  "project_summary": "Internal reporting tool for support staff.",
  "invariants": "Preserve tenant isolation and CSV column names.",
  "verification": "python -m unittest discover -s tests -v",
  "boundaries": "Do not modify production infrastructure.",
  "include_workflow": false
}
```

```sh
hawkins --init --answers answers.json --dry-run
hawkins --init --answers answers.json --apply
```

Store project facts, never credentials, in answers or `.hawkins.md`. `--answers` fills supplied fields and defaults the rest without questions. Review existing context before refreshing; CLI refresh regenerates it from the current inputs, so supply saved custom settings you want to retain.

## Without installing the CLI

Optional integration switches and task model choices use `.hawkins/config.json`. All integrations are enabled by default, with task applicability deciding which actions are selected. See the canonical [configuration, coverage and model examples](skills/hawkins/reference/setup.md#optional-integrations-and-models), which also ships with the installed skill. The CLI and MCP read the same settings; toggles preserve baseline safety and existing blockers. Model choices are validated host plans, with active parent/session inheritance by default.

Run from the HAWKINS checkout, replacing the project path:

```sh
python setup_plugin.py path/to/my-app --init --target codex
python setup_plugin.py path/to/my-app --init --target codex --apply
python setup_plugin.py --global --target codex --apply
```

`setup_plugin.py` previews by default; `--apply` writes. Unlike the CLI's interactive `--init`, it does not ask to apply after previewing. The plugin includes the same runtime at `skills/hawkins/runtime/`; the setup playbook invokes it when no `hawkins` executable is available.

## Conflicts, updates, and diagnostics

Matching installed files are left alone. Conflicting files are reported before writing. Preserve custom instructions; use `--roles-only` for project root guides and resolve any remaining conflicts manually. Global installs also stop on differing files; review the named files before replacing an older skill.

`--refresh` requires `--init` and backs up previous project context and eligible unchanged generated files. It is not a force-overwrite option for custom profiles. For an untouched recognized legacy installation, preview and apply separately:

```sh
python setup_hawkins.py path/to/my-app --upgrade
python setup_hawkins.py path/to/my-app --upgrade --apply
```

`--doctor` reports Python, Git state, adapter validation, discoverable host version, and companion metadata. Exit code 1 means a failed check; unavailable optional checks are reported separately. This does not prove live host compatibility. If a skill does not appear, verify its path and reload the coding tool.
