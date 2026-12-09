# Recording companion reviews

The workflow CLI reads metadata at task start to report availability. Discovery does not select work or execute tools. Select optional reports by explicit request and applicable task risk; the host runs authorized tools and supplies actual findings. The CLI records the agent's report as an observation. Verification also requires a successful command against the planned boundaries. Routine work can record the same evidence in its task/PR handoff without using the recorder.

During Plan, declare `--work ui` for visible changes or `--work code` for implementation work. A UI declaration includes baseline code review. These flags, a rendering boundary and common UI/code extensions among verified files expose relevant built-in guidance; they do not require optional reports. Use an explicit work flag for other file types. Select host reports separately with repeatable `--review ui`, `--review review` or `--review debt`. Debt is selected only for a requested inventory. Otherwise identical tasks require the same work regardless of installed metadata.

For example, append `--work ui --review ui --review review` to the existing Plan command for a UI change needing host assessments. For a requested shortcut inventory, select `--review debt`. An installed debt skill alone adds no inventory, report or missing-tool gap.

For a UI task, the guidance lists available project-root `PRODUCT.md`, `DESIGN.md` and `.impeccable.md` files for the agent to read. When Impeccable metadata is available and context is missing, the prompt asks about initialization. Built-in accessibility and responsive checks apply regardless of companion availability.

If a UI host report was selected, record it after Verify commands. Replace the example text with an actual finding and describe its resolution.

```sh
python .hawkins/workflow.py sample companion ui reviewed "Hook reported missing focus on Save" --open "Save lacks visible focus"
python .hawkins/workflow.py sample companion ui reviewed "Hook confirmed focus after the edit" --resolved "Save lacks visible focus"
```

Rerun affected commands after edits and record the current review result. Unresolved UI findings and high-severity code findings block the corresponding gate. Use the exact finding text in `--resolved`. A report with no findings needs only a summary.

During Review, selected targeted review or debt reports prompt for the relevant host action when available. Use `--open` for high-severity review findings and `--deferred` for lower-severity findings or shortcut markers. Include the location and reason in each entry. Select the corresponding report in Plan before using these commands.

```sh
python .hawkins/workflow.py sample companion review reviewed "Reviewed submit handling and its callers"
python .hawkins/workflow.py sample companion debt reviewed "One shortcut reported" --deferred "checkout.py line 14 - retry logging deferred"
```

If a selected hook or command cannot run, record the reason with the same source and `unavailable`. For example, run `python .hawkins/workflow.py sample companion ui unavailable "Host UI hook disabled for this task"`. Missing or unknown metadata for selected work records an availability gap automatically; built-in checks remain required. Reports can record an actual host result even if metadata discovery could not find that host's tool. Unselected tools add no gaps. Outstanding blockers survive retries, later unavailability and deselection, and must be resolved explicitly. Current reports must match current verified inputs. The handoff ledger includes deferred items and selected availability gaps; results remain in evidence history across retries.

These examples use the installed universal or MCP workflow script. From another project, substitute the path to the checkout's `workflow.py`. Detection recognizes the host skill directories described by the [configuration and availability guide](../skills/hawkins/reference/setup.md#optional-integrations-and-models) or the explicit `HAWKINS_SKILLS_DIR` directory. A host using other metadata layouts can still perform a built-in review.

## Role and command guidance

Availability discovery is advisory. Select optional reports by explicit request and applicable scope/risk, independently of installed metadata. With the recorder, use Plan's `--review ui`, `--review review` or `--review debt` for selected host reports; `--work` declares baseline responsibilities only. Debt inventories require an inventory request. Unselected missing tools add no handoff gaps. Selected unavailable tools require an honest limitation and built-in checks. No opt-out or later unavailability clears a recorded blocker; reports must address current verified inputs.

Use these companion skills within the assigned role when the task matches the trigger below. They supplement the role; they do not create another team or expand its ownership. Discover the installed skill, read its `SKILL.md` and the relevant command reference, then follow that version's invocation syntax. In Codex, Ponytail skills may be exposed as `$ponytail:ponytail-debt`; Impeccable may expose one skill taking `clarify` as an argument rather than a separate skill. Do not treat these names as shell commands.

All roles writing code use **`ponytail`**. Select **`ponytail-review`** for a change and **`ponytail-audit`** only for an assigned repository-wide audit. Both report findings without editing. **`ponytail-debt`** reports actual `shortcut:` and legacy `ponytail:` deferrals, their limits and revisit triggers; it does not authorize fixing or persisting the ledger. **`ponytail-help`** answers usage questions. **`ponytail-gain`** displays Ponytail's benchmark results when asked; never present them as measured savings for the current project.

| Role | Ponytail responsibility | Impeccable responsibility |
| --- | --- | --- |
| `hopper` · Lead | Select review versus audit scope; assign one owner per report and reconcile findings. Use debt for an assigned debt inventory; gain for benchmark questions. | Use `critique` for an assigned UX assessment; route implementation commands to the owning specialist. Coordinate explicit `init` requests with Product Spec and `document` with Frontend/Documentation. |
| `dustin` · Backend | Use review for behavior, callers, load and architecture; debt for deferred backend limits. | Support `optimize` and `harden` when UI work exposes an API or state dependency; keep changes within the backend contract and coordinate with Frontend. |
| `max` · Frontend | Use review for UI logic and component structure; debt for UI deferrals. | Own `adapt`, `harden`, `optimize`, `polish`, `distill`, `extract` and visual refinements (`layout`, `typeset`, `colorize`, `animate`, `bolder`, `quieter`, `delight`, `overdrive`). Use only the command matching the requested change; use `live` or `generate` for requested visual alternatives. |
| `nancy` · QA | Use review for regressions and missing behavioral checks; audit for assigned repository-wide investigation. Validate findings with concrete cases. | Use `audit` for technical UI checks and `critique` for assigned UX evaluation. Verify the states and viewports affected by Frontend's commands. |
| `robin` · Documentation | Use help for companion usage documentation and debt for an assigned deferral report. Verify commands against the installed version. | Use `clarify` for interface wording, `onboard` for first-use copy and `document` for an assigned design-system document; coordinate visual changes with Frontend. Ordinary README edits do not require Impeccable. |
| `mike` · Product Spec | Apply Ponytail's scope discipline to requirements; use debt evidence when prioritizing an assigned backlog. | Use `shape` for UI planning and `onboard`/`clarify` guidance for journeys and acceptance examples. Use `init` when product-context capture is requested. Hand implementation to Frontend. |
| `eleven` · Security | Use review or an assigned audit to trace authorization, exposure and data-loss cases. Check whether documented debt already crosses a security boundary. | Review `harden`/`clarify` concerns in denied, invalid-input and error states with Frontend. UI hardening never substitutes for server-side authorization or a security audit. |
| `steve` · CI & Release | Use review for workflow changes and debt for assigned release-risk inventories; verify limits against rollout conditions. | Use `audit` evidence for UI release checks and coordinate `optimize` performance measurements with Frontend. These commands do not authorize deployment. |

Read-only assignments remain read-only: use assessment guidance, but do not execute editing steps from `shape`, `harden`, `clarify` or other mutating playbooks without an implementation assignment. A role may hand findings to the owner without running the owner's command. Missing companion tools are not blockers: apply the shared rules manually and disclose the unavailable command and unverified evidence. Never claim a companion ran from metadata alone. Do not install companions, enable hooks, initialize project context or repair companion configuration as a side effect of this mapping.

Command sources: [Ponytail skills](https://github.com/DietrichGebert/ponytail/tree/main/skills) and [Impeccable command reference](https://github.com/pbakaus/impeccable/blob/main/.claude/skills/impeccable/SKILL.md). Checked against Ponytail 5.3.3 and Impeccable 4.13.1; installed instructions take precedence over this catalog when names or behavior change. Impeccable's deprecated `craft` alias is not a required workflow step.
