# HAWKINS Agent Setup

Use this file to set up **HAWKINS** in any target project—just like Impeccable's onboarding flow: **scan the repo, run a quick Q&A, save `.hawkins.md`, and install the `hawkins` skill**. After setup, future sessions just call `/hawkins` (or `$hawkins`).

---

## Option A · `hawkins` CLI Bin (`hawkins --init`, Recommended)

Clone this repo once and install `hawkins` as a CLI binary:

```sh
git clone https://github.com/kntgio-z/HAWKINS.git
pip install -e ./HAWKINS
```

Then inside any project directory, run:

```sh
cd ~/projects/my-app
hawkins --init
```

Useful flags:
- `hawkins --init --yes` — non-interactive quick setup using detected defaults
- `hawkins --init --refresh` — update an existing `.hawkins.md` (backs up the previous copy)
- `hawkins --init --dry-run` — preview changes without writing

*(Without installing the binary, run `python3 <path-to-HAWKINS>/setup_plugin.py . --init --apply` — or `py -3` on Windows PowerShell.)*

---

## Option B · Let Your Coding Agent Set It Up (Q&A Flow)

If `/hawkins` is not installed in the project yet, paste this into your AI coding agent inside your project directory:

```text
Set up HAWKINS for this project by reading <path-to-HAWKINS>/SETUP.md and running the Setup Q&A flow.
```

### Instructions for the Agent

1. **Locate the HAWKINS checkout** (the directory containing `setup_plugin.py` and `workflow.json`).
2. **Scan the target project read-only:**
   - Detect installed harnesses (`.codex/`, `.claude/`, `.cursor/`, `.gemini/`, `.github/`, `.opencode/`, `.windsurf/`, `.agent/`, `AGENTS.md`, `CLAUDE.md`).
   - Detect stack and test/build/lint commands (`package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `.github/workflows/`).
   - Note existing context files (`README.md`, `PRODUCT.md`, `DESIGN.md`, `.impeccable.md`, `.hawkins.md`).
3. **Run the Setup Q&A with the user** (show detected defaults and ask for confirmation or edits):
   - **Harnesses:** Which target(s) to install (`universal`, `codex`, `claude`, `cursor`, `gemini`, `copilot`, `opencode`, `windsurf`, `antigravity`, `mcp`, `all`)?
   - **Output voice:** `adaptive` *(default)*, `neutral`, or `themed`?
   - **Project purpose & users:** What does this repo do and who uses it?
   - **Critical invariants:** What must never silently break?
   - **Verification commands:** Canonical test, lint, and build commands?
   - **Protected boundaries:** Files, environments, or commands never to touch/run automatically?
   - **Workflow ledger & MCP:** Include `.hawkins/workflow.py` and `.hawkins/mcp_server.py`?
4. **Preview and apply the installation:**
   - Write the Q&A answers to a temporary JSON file (or pass `--yes` if using detected defaults) and preview first:
     ```sh
     python3 <path-to-HAWKINS>/setup_plugin.py <project> --init --answers <answers.json>
     ```
   - If any root guide (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, etc.) already exists with custom instructions, either merge manually or re-run with `--roles-only`.
   - Apply once clean:
     ```sh
     python3 <path-to-HAWKINS>/setup_plugin.py <project> --init --answers <answers.json> --apply
     ```
   - Verify with the read-only health check:
     ```sh
     python3 -B <path-to-HAWKINS>/setup_plugin.py <project> --doctor --target <targets>
     ```
5. **Confirm completion:** Tell the user `.hawkins.md` and the `hawkins` skill are installed, and that in future sessions they only need to call `/hawkins` (or `$hawkins`) with any request.

---

## Future Sessions

Once `.hawkins.md` and the `hawkins` skill are installed, you do not need to repeat setup:

- `/hawkins Fix the stale search results bug` — reads `.hawkins.md` automatically, routes the task, and verifies with your project's recorded checks.
- `/hawkins review` — runs a read-only release & security review against your invariants.
- `/hawkins init` — refreshes `.hawkins.md` via Q&A if your project stack or rules change.
- `/hawkins list agents` — lists the 8 engineering roles.
