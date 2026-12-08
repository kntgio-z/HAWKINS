# HAWKINS Setup Q&A Playbook (`init` / `setup` / `teach`)

Follow this protocol when `.hawkins.md` is missing or when the user invokes `/hawkins init`, `/hawkins setup`, or `/hawkins teach`.

## Step 1: Scan the Project First (Read-Only)

Inspect the project root before asking any questions so you never ask for facts already visible in the repository:

1. **Harnesses & existing guides:** Check for `.codex/`, `.claude/`, `.cursor/`, `.gemini/`, `.github/copilot-instructions.md`, `.opencode/`, `.windsurf/`, `.agent/`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.hawkins/`.
2. **Stack & verification commands:** Read manifests (`package.json`, `pyproject.toml`, `requirements.txt`, `Cargo.toml`, `go.mod`) and `.github/workflows/` to detect the tech stack and likely test, lint, and build commands.
3. **Existing context:** Check `README.md`, `PRODUCT.md`, `DESIGN.md`, `.impeccable.md`, and any existing `.hawkins.md`.

## Step 2: Run the Setup Q&A

Summarize what you detected in 2–4 concise lines, then ask the user to confirm or fill in only the material gaps (use your host's structured question tool if available, or ask as a single numbered list and wait for their reply):

1. **Agent harness(es):** Which AI coding tool(s) do you use in this repo? *(Default to detected harnesses, or `universal`.)*
2. **Response voice mode:** `adaptive` *(recommended: keeps Hawkins names internal unless you use them)*, `neutral` *(always plain engineering terms)*, or `themed` *(concise labels without roleplay)*.
3. **Project purpose & users:** In 1–2 sentences, what does this project do and who relies on it?
4. **Critical invariants:** What must never silently break? *(e.g., public APIs, auth/tenant isolation, DB migrations, UI/accessibility contracts.)*
5. **Canonical verification commands:** Which test, lint, and build commands prove changes work? *(Pre-fill detected commands.)*
6. **Protected boundaries:** Are there files, environments, or commands HAWKINS must never touch or run without explicit approval? *(e.g., production deploys, billing, secrets.)*
7. **Local workflow & MCP server:** Should HAWKINS also install `.hawkins/workflow.py` and `.hawkins/mcp_server.py` (`universal`/`mcp`)?

If `.hawkins.md` already exists and the user asked to update it, read the current `.hawkins.md` first and only ask about what changed.

## Step 3: Persist `.hawkins.md` and Verify Harness Files

Write `.hawkins.md` in the project root using this exact structure:

```markdown
# HAWKINS Project Setup

> Loaded automatically by `/hawkins` and HAWKINS agents. Re-run `/hawkins init` (or `setup_plugin.py . --init`) to update.

## Configuration

- **Project:** <project name>
- **Harnesses:** <comma-separated targets>
- **Output voice:** `<adaptive|neutral|themed>`
- **Detected stack:** <detected stack or Not detected>
- **Local workflow & MCP:** <enabled (`.hawkins/workflow.py`, `.hawkins/mcp_server.py`) | not installed>

## Project Context & Invariants

- **Purpose & users:** <answer 3>
- **Critical invariants:** <answer 4>

## Verification Commands

- **Canonical checks:** `<answer 5>`

## Protected Boundaries

- **Do not touch without approval:** <answer 6>

## Setup Q&A

1. **Which agent harness(es) do you use here?**  
   <answer 1>
2. **Preferred response voice mode?**  
   `<answer 2>`
3. **What does this project do and who is it for?**  
   <answer 3>
4. **What must never silently break?**  
   <answer 4>
5. **What are the canonical test, lint, and build commands?**  
   `<answer 5>`
6. **Any protected files, environments, or commands to avoid?**  
   <answer 6>
7. **Include local `.hawkins/` workflow ledger and MCP server?**  
   <yes|no>
```

If the selected harness skill/guide files are not yet installed in the project and you have access to the HAWKINS checkout, run `setup_plugin.py <project> --target <targets> --output-mode <mode>` first as a preview, resolve any existing guide conflicts (`--roles-only` after manual merge if needed), and then apply with `--apply`.

## Step 4: Confirm Future Usage

Once `.hawkins.md` is saved, tell the user setup is complete and that in future sessions they only need to call `/hawkins <task>` (or `$hawkins <task>`).
