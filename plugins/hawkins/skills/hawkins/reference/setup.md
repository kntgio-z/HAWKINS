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

Keep the workflow simple: one owner and relevant checks first, specialists only for concrete deliverables. Routine work can use a short task/PR handoff; the installed recorder is optional for interrupted, long-running or explicitly traceable work. Installing a companion does not select its reports or authorize initialization; optional reports follow task scope and requests.

Store context at the project root or under the chosen external directory in a subdirectory keyed by the normalized absolute project path. Set `HAWKINS_CONTEXT_DIR` in future harness sessions to rediscover external context. A one-time `--context-dir DIR` does not persist an environment setting. After a checkout move or upgrade from flat external storage, verify ownership before copying any legacy context to the new project-specific location. The context records:

- **Configuration:** project, harnesses, output voice, detected stack, and installed local workflow/MCP status.
- **Project Context & Invariants:** purpose/users and critical invariants.
- **Verification Commands:** exact discovered or supplied commands; state when unverified.
- **Protected Boundaries:** project-specific restrictions plus standard safeguards.

Preserve public APIs, authorization, data integrity, accessibility, and unrelated local edits. Reviews and incident investigations stay read-only; production, credentials, and external service changes require explicit authorization. Do not duplicate the context as a question-and-answer transcript.

The CLI owns writes and conflict handling. Preview before applying when the user did not explicitly authorize writes; use `--apply` only after confirmation. Existing root guides can be preserved with `--roles-only`; resolve other conflicts before writing. Report missing installer access instead of claiming installation succeeded.

Confirm the saved path and continue any accompanying task. Future calls load `.hawkins.md` without repeating setup. If the user only asked for setup, finish with the invocation example `/hawkins <task>` (`$hawkins <task>` in Codex).

## Optional integrations and models

Project settings live in **`.hawkins/config.json`**, relative to the task's project root. This is the single optional settings source; `workflow.json` remains the distributed workflow manifest, and `.hawkins.md` holds project facts. Setup does not create settings implicitly. No file, or `{}`, enables every integration with Ponytail `full` and model inheritance. Unknown keys, non-boolean switches, invalid levels and malformed JSON fail with diagnostics; explicit `false` is preserved. Redirected config paths are rejected.

```json
{
  "enabled": true,
  "cases": {"tests_only": true, "hawkins_lab": false},
  "companions": {
    "ponytail": {"enabled": true, "level": "full", "features": {"debt": false}},
    "impeccable": {"enabled": true, "features": {"animate": false}}
  },
  "models": {"enabled": true, "task": null, "subtasks": {}}
}
```

Resolve **global enabled → protocol and category → companion enabled/level → feature**. Any `false` wins over a more specific `true`. `ponytail.level` accepts `lite`, `full`, `ultra`, `off`; `off` disables that companion. A case opt-out keeps one lead owner with the original safety posture. A companion/feature opt-out suppresses only that optional action. To restore a feature, remove its opt-out or set it to `true` and ensure its parents are enabled; `{ "enabled": false }` disables all optional integrations. Removing the config restores defaults. Baseline checks, native host restrictions, existing blockers, and human merge/release or sensitive-action controls always remain.

Cases accept these protocol IDs and request categories. Each uses its ID in `cases`; both checks apply when a task matches both.

| Protocol switch | Owner and permission | Required evidence |
| --- | --- | --- |
| `focused_delivery` | One relevant specialist or lead; assignment scope | Completed outcome and narrow checks |
| `the_party` | Lead coordinates only needed specialists; scoped writes | Agreed interfaces and integrated journey checks |
| `the_upside_down` | QA first, owning implementation layer next | Reproduction, earliest divergence and regression |
| `code_red` | CI/Release coordinates; read-only containment | Confirmed impact, recovery signals and authorized mitigation options |
| `the_gate` | Lead, relevant reviewers; read-only | Ranked findings, acceptance evidence and gaps |
| `hawkins_lab` | Backend or Frontend with QA; isolated work | Comparable baseline and keep/revise/discard result |
| `walkie_talkie` | Lead assigns one receiving owner; scope preserved | Paths, contract, checks, blocker and next action |

| Category switch | Owner and applicable companion action | Permission and verification |
| --- | --- | --- |
| `feature` | Backend/Frontend; Ponytail code, UI actions where requested | Scoped writes; user journey |
| `application_bug` | QA then owning layer; Ponytail code | Reproduce first; regression |
| `ui_accessibility` | Frontend; matching Impeccable refinement, Ponytail code | Scoped UI writes; rendered states, keyboard, narrow/wide widths |
| `tests_only` | QA; Ponytail code | Tests/fixtures only; production code preserved |
| `documentation` | Documentation; wording action only for interface copy | Assigned docs; verify examples/links |
| `refactor_performance` | Backend; Ponytail code | Invariants and identical workload comparison |
| `requirements_planning` | Product Spec; Impeccable shape for requested UI planning | Read-only; acceptance examples |
| `access_privacy` | Security first; implementation only when requested | Trace trust boundary, negative authorization checks |
| `ci_release` | CI/Release, Backend for application errors | Assigned files; reproduce failing stage; no implicit deploy |
| `incident` | CI/Release; relevant built-in checks | Read-only; confirmed timeline and recovery |
| `experiment` | Owning layer, QA; Ponytail code | Isolated fixture and comparable baseline |
| `review_audit` | Relevant reviewers; targeted review or explicit repository audit | Read-only; concrete trigger, impact and smallest fix |
| `project_setup` | Documentation; existing setup engine | Explicit setup request and confirmed answers; inspect saved files |
| `diagnostics` | CI/Release | Read-only; effective config and limitations |
| `list_agents` | Lead | Read-only; lineup only |

### Companion coverage and availability

The router's `integrations.features` is the coverage map: each entry names companion, feature switch, owner, permission, applicability, enabled/selected state, availability, evidence and `executed: false`. Read installed playbooks to resolve exact syntax. `probe` reads bounded skill metadata and advertised command tables, including newly advertised commands; it executes nothing. `HAWKINS_SKILLS_DIR` can name the installed skill directory when the host's normal layout cannot expose it. Unknown/unavailable tools retain relevant built-in checks and an honest limitation. An installed debt skill never selects an inventory by itself.

Ponytail covers code guidance and its separately installed `review`, `audit`, `debt`, `help`, `gain` skills. Their switches are `companions.ponytail.features.<name>` (`code` for the base skill). Review is for a change, audit for an explicitly assigned repository review, debt for requested shortcut inventories, help for usage, and gain for the skill's published benchmark rather than this project's savings. Levels affect the base skill, with `full` as default; a level request is guidance until the host applies it.

Impeccable uses `companions.impeccable.features.<command>`. The installed 4.13.1 playbook inspected for this work advertises assessment (`critique`, `audit`), planning/context (`shape`, `init`, `document`), refinements (`extract`, `polish`, `bolder`, `quieter`, `distill`, `harden`, `onboard`), enhancement (`animate`, `colorize`, `typeset`, `layout`, `delight`, `overdrive`), fixes (`clarify`, `adapt`, `optimize`), iteration (`live`, `generate`) and maintenance (`pin`, `unpin`, `hooks`, `doctor`, `foundations`). `teach` aliases `init`; `craft` is a deprecated new-work alias. The inspected cached 4.3.1 lacks `generate` and `foundations`. This is an observation, not a universal version catalog: discovery and the installed reference decide availability. Read-only assignments cannot execute editing playbooks. Hooks, initialization, pinning and repairs require an explicit request; merely enabling them grants no authorization.

The ordinary Impeccable `new-work` reference route is covered too; it is selected for building or replacing a UI, and `craft` cannot bypass its opt-out. It is a playbook route rather than a shell command. All ten advertised targets use these same settings. Universal/MCP include a Python router/recorder; other adapters and role profiles carry instructions for their host to follow. Native sandbox/tool controls remain as rendered; config does not grant tools. Fixture coverage proves routing and rendered contracts, not live host execution. Generated profiles inherit model choice unless the host accepts a validated native per-assignment override; do not hardcode models into persistent role files.

```sh
hawkins translate "Add an end-to-end test for the API response parser" --project . --host codex --format json
hawkins translate "ponytail debt" --project . --host codex --format json
```

The first selects QA work and relevant code guidance, without unsolicited debt. The second records a requested inventory plan; if debt is disabled it says why. Neither command runs a companion. The recorder's Plan `--review` selects optional reports after config resolution. Disabling a report suppresses new missing-report gates, while recorded blocking findings survive disablement and still require resolution against current inputs.

### Per-task model choice

With no override, omit native model parameters. An explicit `models.task` is inherited by delegated roles; `models.subtasks.<role>` overrides only that role. `null` or removal of a subtask choice restores task inheritance; clearing the task restores session inheritance. `models.enabled: false` or global `enabled: false` suppresses all optional overrides. No fixed provider/model list is shipped. The lead session and unrelated tasks stay unchanged.

```json
{
  "models": {"task": "task-model", "subtasks": {"nancy": "review-model"}}
}
```

Those names are placeholders, not available model claims. CLI `--model NAME` overrides the configured task choice; `--inherit-model` clears it for one plan. `--subtask-model nancy=NAME` selects that role, and `--subtask-model nancy=` clears that role's override. MCP `translate_prompt` accepts `model` (including null), `subtask_models`, `project`, `host` and `host_models`; its resolution matches CLI.

The host observation `host_models` has `selection_supported` (boolean), `available_models` (array or null) and `active_model` (string or null). Supply actual host-reported observations, never an invented list. For a synthetic example only:

```sh
hawkins translate "Refactor API parser" --model task-model --subtask-model nancy=review-model --host-models '{"selection_supported":true,"available_models":["task-model","review-model"],"active_model":"session-model"}' --format json
```

The model plan records requested choice/source, proposed native `parameters.model`, readiness and an unconfirmed effective model. A validated override is `planned`, never executed. An absent override is `inherited`; effective identity stays unknown unless the host reports it. An unavailable explicit choice fails with a diagnostic. Unknown availability returns `availability-unknown`; unsupported selection returns `unsupported`. Both set `ready: false` and emit no model parameter: stop that delegation until validated or the user clears the override to elect inheritance. The router does not switch models or spawn agents. Only the executing host may apply the native parameter and confirm its effective model. No efficiency claim follows from a configuration example.
