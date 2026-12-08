# Optional project context (`init` / `setup` / `teach`)

Use this playbook when the user enters `$hawkins init` or `/hawkins init` in the agent or harness chat, or otherwise requests setup or a context refresh. Perform the steps below in the current project; no terminal command is required to save context. A globally installed skill works without `.hawkins.md` and does not require project installation.

## Inspect first

Read existing project instructions and `.hawkins.md`, then relevant README, PRODUCT, DESIGN, manifests, and CI configuration. Identify purpose/users, invariants, protected areas, and verification commands. Detect the active host from the session or existing configuration. Do not ask the user to repeat information already available.

## Ask only about material gaps

Summarize what is known, then ask at most four short questions in one batch, omitting those already answered:

1. Which agent harnesses should setup use? Offer `universal`, `codex`, `claude`, `cursor`, `gemini`, `copilot`, `opencode`, `windsurf`, `mcp`, `antigravity`, and `all`; allow multiple selections and preselect detected tools. Skip if the user already chose targets.
2. What does this project do, and who uses it?
3. What project-specific constraints or protected areas must be preserved?
4. Which commands verify changes, if they cannot be found in the repository?

Default to adaptive voice and existing tools. Do not ask about voice modes, role names, workflow engines, or MCP. Honor explicitly requested overrides. On refresh, preserve existing settings and ask only about meaningful changes. If nothing is missing, proceed without a questionnaire.

## Save concise context

Write `.hawkins.md` at the project root with these sections, retaining existing custom facts on refresh:

- **Configuration:** project, harnesses, output voice, detected stack, and installed local workflow/MCP status.
- **Project Context & Invariants:** purpose/users and critical invariants.
- **Verification Commands:** exact discovered or supplied commands; state when unverified.
- **Protected Boundaries:** project-specific restrictions plus standard safeguards.

Preserve public APIs, authorization, data integrity, accessibility, and unrelated local edits. Reviews and incident investigations stay read-only; production, credentials, and external service changes require explicit authorization. Do not duplicate the context as a question-and-answer transcript.

Saving context does not require copying global skills into the repository. If the user also requests project guides or specialist profiles, use the checkout's `setup_plugin.py <project> --init --answers <answers.json>` to preview, then add `--apply`. Existing root guides can be preserved with `--roles-only`; resolve other conflicts before writing. Report missing installer access instead of claiming installation succeeded.

Confirm the saved path and continue any accompanying task. Future calls load `.hawkins.md` without repeating setup. If the user only asked for setup, finish with the invocation example `/hawkins <task>` (`$hawkins <task>` in Codex).
