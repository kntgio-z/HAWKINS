# WF-008: Allow available model overrides per task and subtask

**Status:** Complete | **Priority:** P2 | **Owner:** Backend & Architecture | **Dependencies:** [WF-007](WF-007-configurable-feature-integration.md) configuration and host-support contract

**Source:** Additional user requirement: users may choose a specific available model per task for efficiency; by default subagents use the current model. Also see [guide section 17.3](../agentic-team-engineering-workflow.md#173-model-selection).

**Outcome:** A user can assign an available model to a task or delegated subtask where the host supports it. With no override, the active parent/session model is inherited, including by subagents. No hardcoded model, provider or paid tier replaces that default.

**Scope:** WF-007's existing configuration path, task/assignment schema, [translator](../../core/translator.py), [adapters](../../core/adapters.py), [CLI](../../hawkins_cli.py), [MCP](../../mcp_server.py), skill guidance and related host-contract tests. The host remains responsible for execution and available model choices.

**Tasks**

- [x] Define one optional model field for a task and its delegated subtasks. A subtask's explicit choice overrides the task choice; otherwise inherit its parent's effective model, ultimately the active session model. Keep unrelated tasks and the lead session unchanged.
- [x] Expose selection in existing task/configuration and supported CLI/MCP/skill flows. Document clearing an override to restore inheritance; avoid a mandatory model questionnaire on each request.
- [x] Use host-reported available choices where supported. Distinguish an unavailable model from a host that cannot enumerate or select models. Do not maintain a supposedly current universal model list.
- [x] Validate explicit choices before delegation when possible. Reject an invalid/unavailable explicit override with a useful message; do not silently substitute a different model or claim it ran.
- [x] Pass overrides using native host mechanisms only. If a host cannot switch, report that limitation and preserve inheritance when the user elects to proceed; do not emulate execution or bypass host restrictions.
- [x] Make requested and effective model/source visible in the task brief or existing record, marking an unconfirmed effective model unknown. Preserve assignment scope, permissions, explicit user preferences and WF-007 opt-outs.
- [x] Document one inherited-default example, one supported task/subtask override and one unsupported/unavailable example. Keep model choice opt-in and tied to measured task suitability, not price-based assumptions.

**Acceptance and evidence**

- [x] Without configuration or a task override, subagents inherit the active parent's model and no explicit hardcoded model parameter is emitted.
- [x] A supported available task override reaches its delegated tasks; a more specific subtask override affects only that subtask. Clearing it restores parent inheritance.
- [x] Invalid choices, unavailable choices, unknown availability and hosts without switching support are tested separately; none silently claims the requested model was used.
- [x] The existing CLI/MCP/skill routes resolve identical selections; adapter fixtures preserve native permissions and report guidance-only limitations.
- [x] Model selection does not spawn additional agents, change task scope or switch the main session without direction. Disabling overrides through configuration leaves default inheritance intact.
- [x] Record exact tests and rendered parameters; name any host/model pairing not exercised live. Efficiency claims require real observations from WF-006, not configuration alone.

**Not included:** Automatic model ranking, provider SDKs, new subscriptions, price scraping, a model marketplace or measured cost/performance promises.

## Implementation evidence

9 December 2026, Windows, Python 3.15.2. Lead implemented `core/models.py` using WF-007's `models` settings and integrated task/subtask choices into translated briefs, CLI and MCP. A subtask choice wins over its task choice; null/removal restores inheritance. The default emits no native model parameter. Model plans do not change the lead session, unrelated tasks or host permissions and do not spawn agents.

The host supplies observed selection support, available models and optional active identity. A supported available choice yields proposed native `parameters.model`; requested/source/readiness are visible, while execution is false and effective identity remains unknown until a host actually confirms it. Unavailable choices fail; unknown availability and unsupported selection remain distinct unready plans with no model parameter. Clearing the override elects inheritance. No universal model list, provider SDK or price assumption was added. All adapters retain native controls and receive the shared inheritance/validation instructions; only the host executes native parameters.

Fresh `python -B -m unittest discover -s tests -p test_models.py -v` exited 0 (6 tests); `python -B -m unittest discover -s tests -p test_integration_settings.py -v` exited 0 (5 public CLI/MCP and adapter cases). Tests use synthetic host choices, explicitly not live model availability. The independent QA reviewer separately checked hierarchy, clearing, requested/effective honesty, unknown/unsupported readiness, unavailable rejection, unchanged lead selection and the delegation guard. Canonical [inherited, override and unsupported examples](../../skills/hawkins/reference/setup.md#per-task-model-choice) match the public APIs. Lead performed implementation self-review; the separate QA checks cover the stated cases.

**Skipped / Not Checked / Known Risks:** Final integration results are recorded below. No host/model pairing was exercised live and no model was switched. Generated instructions and rendered parameters verify planning only. Wheel installation is untested because `setuptools` is absent; non-Windows hosts are untested. No efficiency or cost improvement is claimed.

## Final integration evidence

Complete after canonical profile/payload regeneration, independent QA and the final integration checks. The [shared command evidence](README.md#wf-005-wf-007-and-wf-008-handoff) records exact exits and the full run's stale-fixture failure followed by its passing focused rerun. Across those runs, 147 distinct executable cases passed and five were skipped. The original full run is not claimed as green. Existing staged edits were preserved.

**Skipped / Not Checked / Known Risks:** Five opt-in live-host/symlink cases; no live companion/model execution, non-Windows run or wheel packaging (`setuptools` absent). The full suite was not repeated after the fixture-only correction. No efficiency, productivity or release claim is made.
