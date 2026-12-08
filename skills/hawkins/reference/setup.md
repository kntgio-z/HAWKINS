# Optional project context (`init` / `setup` / `teach`)

Use this playbook when the user enters `$hawkins init` or `/hawkins init` in the agent or harness chat, or otherwise requests setup or a context refresh.

## Choose the setup scope

Ask one short question before inspecting or writing anything:

> Should HAWKINS be set up **in this app/project** or **outside the app** as a user-level installation?

Use the existing CLI/setup engine for the selected scope so chat and CLI produce the same files, prompts, conflict handling, and backups:

- **In this app/project:** run `hawkins init` from the project root. If the `hawkins` executable is unavailable, run the bundled `runtime/hawkins_cli.py init` from this skill's directory, using the app as the working directory.
- **Outside the app:** ask which supported user-level host to install for (`codex`, `claude`, or both), then run `hawkins --global --target <host> --apply`. If the `hawkins` executable is unavailable, run the bundled `runtime/hawkins_cli.py --global --target <host> --apply` from this skill's directory.

Do not manually recreate the CLI's `.hawkins.md`, harness files, or workflow files in chat. If the CLI is unavailable and no HAWKINS checkout path is provided, stop and report that setup cannot be made CLI-equivalent yet.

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

The CLI owns writes and conflict handling. Preview before applying when the user did not explicitly authorize writes; use `--apply` only after confirmation. Existing root guides can be preserved with `--roles-only`; resolve other conflicts before writing. Report missing installer access instead of claiming installation succeeded.

Confirm the saved path and continue any accompanying task. Future calls load `.hawkins.md` without repeating setup. If the user only asked for setup, finish with the invocation example `/hawkins <task>` (`$hawkins <task>` in Codex).
