# Optional project context (`init` / `setup` / `teach`)

Use this playbook when the user enters `$hawkins init` or `/hawkins init` in the agent or harness chat, or otherwise requests setup or a context refresh.

## Choose the setup scope

Ask one short question before inspecting or writing anything:

> Do you want to initialize HAWKINS **in this app/project**, keep this project's context **outside the app**, or install the base skill for your user account?

Use the existing CLI/setup engine for the selected scope so chat and CLI produce the same files, prompts, conflict handling, and backups:

- **In this app/project:** collect the questionnaire below. From the project root, preview with `hawkins init --answers FILE --dry-run` and apply confirmed choices with `hawkins init --answers FILE --apply`. For plugin installs use `python -B <skill>/runtime/hawkins_cli.py` as the entry point so the engine matches this playbook.
- **Outside the app:** distinguish installing a user-level entry point from keeping this project's context private. For the entry point, offer Codex, Claude, or both. Pass `codex,claude` for both. Preview with `hawkins --global --target codex,claude` and add `--apply` to write. For external project context, continue through project init and ask for the context directory. Check the executing CLI's help before constructing commands. A conflict or nonzero exit leaves that operation incomplete. Report the conflicting paths. Adapter diagnostics alone cannot establish installation or activation.

Do not manually recreate the CLI's `.hawkins.md`, harness files, or workflow files in chat. If the CLI is unavailable and no HAWKINS checkout path is provided, stop and report that setup cannot be made CLI-equivalent yet.

## Inspect first

Run `hawkins context` from the project root to resolve the saved file. Inspect the resolved file, README, manifests and CI commands for defaults.

## Harness-native Q&A

Run this questionnaire in the harness conversation that invoked `init`, so the user gets that harness's normal chat/prompt experience. Preserve the same four setup questions and answers across harnesses; do not replace them with a silent default or a second competing questionnaire.

| Harness | Init interface |
| --- | --- |
| Codex | Use the available structured user-input tool in the current session, respecting its mode and question limits. |
| Claude Code | Use AskUserQuestion when available. |
| Gemini CLI | Use the interactive `ask_user` tool. Use text input for comma-separated harness IDs when all choices do not fit a single chooser. [Gemini tool reference](https://geminicli.com/docs/tools/ask-user/) |
| GitHub Copilot CLI | Use `ask_user` when exposed. If questions are suppressed and answers are missing, report what is needed and stop before applying. [CLI reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference) |
| Cursor, OpenCode, Windsurf, Antigravity or Copilot IDE | Use the session's structured question tool when exposed, otherwise ask in the harness chat. Invoke the bundled CLI once the answers are complete. |
| Universal or MCP-only setup | Use the current chat prompt; generate the universal/MCP files only when selected. |

If a harness has no native interactive prompt or cannot run the CLI, collect the same answers in chat and report the exact fallback command or missing installer access. The four questions are: selected harnesses; project purpose and users; project-specific constraints or protected areas; and verification commands. `output_mode` and workflow/MCP inclusion are configuration answers, not reasons to omit any of those questions.

## Ask only about material gaps

Summarize what is known, then ask at most four short questions in one batch, omitting those already answered:

1. Which agent harnesses should setup use? Offer `universal`, `codex`, `claude`, `cursor`, `gemini`, `copilot`, `opencode`, `windsurf`, `mcp`, `antigravity`, and `all`; allow multiple selections and preselect detected tools. Skip if the user already chose targets.
2. What does this project do, and who uses it?
3. What project-specific constraints or protected areas must be preserved?
4. Which commands verify changes, if they cannot be found in the repository?

Show the proposed answers, including any detected verification commands. Use the host's structured question interface when exposed, otherwise ask in chat. On cancellation stop before applying. For project init, pass the confirmed answers as a temporary JSON object via `--answers FILE`. Use the keys `targets`, `project_summary`, `boundaries`, and `verification`. The target selection determines workflow inclusion unless the user overrides `include_workflow`. Voice defaults to adaptive. For refresh, read existing settings and carry them into the answers before applying changes.

## Save concise context

Store context at the project root or under the chosen external directory in a subdirectory keyed by the normalized absolute project path. Set `HAWKINS_CONTEXT_DIR` in future harness sessions to rediscover external context. A one-time `--context-dir DIR` does not persist an environment setting. After a checkout move or upgrade from flat external storage, verify ownership before copying any legacy context to the new project-specific location. The context records:

- **Configuration:** project, harnesses, output voice, detected stack, and installed local workflow/MCP status.
- **Project Context & Invariants:** purpose/users and critical invariants.
- **Verification Commands:** exact discovered or supplied commands; state when unverified.
- **Protected Boundaries:** project-specific restrictions plus standard safeguards.

Preserve public APIs, authorization, data integrity, accessibility, and unrelated local edits. Reviews and incident investigations stay read-only; production, credentials, and external service changes require explicit authorization. Do not duplicate the context as a question-and-answer transcript.

The CLI owns writes and conflict handling. Preview before applying when the user did not explicitly authorize writes; use `--apply` only after confirmation. Existing root guides can be preserved with `--roles-only`; resolve other conflicts before writing. Report missing installer access instead of claiming installation succeeded.

Confirm the saved path and continue any accompanying task. Future calls load `.hawkins.md` without repeating setup. If the user only asked for setup, finish with the invocation example `/hawkins <task>` (`$hawkins <task>` in Codex).
