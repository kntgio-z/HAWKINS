# Recording companion reviews

The workflow CLI reads metadata at task start and prompts the agent to request applicable checks in its host. The host runs authorized tools and supplies their actual findings. The CLI records the agent's report as an observation. Verification also requires a successful command against the planned boundaries.

During Plan, declare `--work ui` for visible changes or `--work code` for implementation work. A UI declaration includes code review. Declaring the work early exposes design context and review guidance before Execute. A rendering boundary also enables UI guidance. Common UI and code extensions among files declared in evidence can activate a review later. Use an explicit work flag for other file types.

For a UI task, the guidance lists available project-root `PRODUCT.md`, `DESIGN.md` and `.impeccable.md` files for the agent to read. When Impeccable metadata is available and context is missing, the prompt asks about initialization. Built-in accessibility and responsive checks apply regardless of companion availability.

After recording Verify commands, record the host's UI result. Replace the example text with an actual finding and describe its resolution.

```sh
python .hawkins/workflow.py sample companion ui reviewed "Hook reported missing focus on Save" --open "Save lacks visible focus"
python .hawkins/workflow.py sample companion ui reviewed "Hook confirmed focus after the edit" --resolved "Save lacks visible focus"
```

Rerun affected commands after edits and record the current review result. Unresolved UI findings and high-severity code findings block the corresponding gate. Use the exact finding text in `--resolved`. A report with no findings needs only a summary.

During Review, a detected Ponytail or targeted review skill prompts the agent to request a targeted host review. A separately detected debt skill prompts for its shortcut inventory. Use `--open` for high-severity review findings and `--deferred` for lower-severity findings or shortcut markers. Include the location and reason in each entry.

```sh
python .hawkins/workflow.py sample companion review reviewed "Reviewed submit handling and its callers"
python .hawkins/workflow.py sample companion debt reviewed "One shortcut reported" --deferred "checkout.py line 14 - retry logging deferred"
```

If a detected hook or command cannot run, record the reason with the same source and `unavailable`. For example, run `python .hawkins/workflow.py sample companion ui unavailable "Host UI hook disabled for this task"`. This qualifies the handoff. Outstanding blocking findings still require resolution. Missing metadata selects the built-in checks and records the limitation automatically. The handoff ledger includes deferred items and availability gaps. Results and their input revisions remain in the task's evidence history across retries.

These examples use the installed universal or MCP workflow script. From another project, substitute the path to the checkout's `workflow.py`. Detection recognizes the host skill directories described by the [installer and workflow guide](../README.md#recovering-from-a-blocked-workflow) or the explicit `HAWKINS_SKILLS_DIR` directory. A host using other metadata layouts can still perform a built-in review.
