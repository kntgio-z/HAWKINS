# WF-009: Make simplicity the product and development principle

**Status:** Complete | **Priority:** P2 | **Owner:** Documentation, with Lead review | **Dependencies:** None

**Source:** User direction: describe HAWKINS as a "SIMPLE ENGINEERING WORKFLOW" and keep its development simple, avoiding overengineering. This follows the [assessment's smallest workflow](../workflow-insights.md#the-smallest-workflow-worth-keeping).

**Outcome:** A new contributor understands the workflow and uses simplicity to decide what to build: clear scope, one owner, relevant checks and review proportional to risk. Additional agents, configuration and automation need a concrete user problem they solve.

**Scope:** Canonical [README](../../README.md), relevant contributor/setup guidance and [instructions](../../AGENTS.md) where they describe product intent or development decisions. The README introduction now states this direction; this ticket covers aligning the remaining guidance and checking it against actual behavior. Keep runtime simplifications in their existing tickets.

**Tasks**

- [x] Keep "SIMPLE ENGINEERING WORKFLOW" as the main README description. Explain the shortest useful path before optional specialist or advanced capabilities.
- [x] State the development principle in existing contributor guidance: reuse existing code and platform features, prefer the smallest complete change, and add abstractions, dependencies or mandatory steps only for a demonstrated need. Use existing review/handoff practices rather than introducing another template or approval gate.
- [x] Align related product descriptions and examples with one-owner work and proportionate verification. Identify current exceptions honestly and link planned changes rather than presenting the vision as completed runtime behavior.
- [x] Coordinate [scope-aware routing](WF-002-scope-aware-routing.md), [proportionate evidence](WF-003-proportionate-evidence.md), [task-selected reports](WF-004-task-selected-companion-reports.md) and [lean context](WF-005-lean-default-context.md) under this principle without duplicating their implementation work.
- [x] Keep [feature integration](WF-007-configurable-feature-integration.md) and [model choice](WF-008-per-task-model-choice.md) simple: enabled integrations run only when applicable, configuration can disable optional features, and subagents inherit the current model unless the user selects an available override.

**Acceptance and evidence**

- [x] The README identifies HAWKINS as a "SIMPLE ENGINEERING WORKFLOW" and states simplicity as its development direction.
- [x] Existing contributor guidance explains how a proposed feature addresses a concrete need and why existing capabilities are insufficient, without adding mandatory bookkeeping for every small task.
- [x] A routine documentation example shows one owner and relevant checks; a larger example adds specialists only for defined deliverables. Claims about current routing and gates match implemented behavior or are explicitly marked as planned.
- [x] Simplification preserves validation, authorization, accessibility, evidence integrity, recovery and human control of sensitive actions. No optional feature toggle removes these safeguards.
- [x] Record changed pages, document/link checks, exact commands/results and self-review or reviewer identity. Run impacted documentation or generation checks if canonical instructions change; disclose untested runtime behavior.

**Not included:** Implementing WF-002 through WF-008 here, removing supported capabilities, inventing productivity gains, adding frameworks or turning simplicity into another mandatory process.

**Evidence Block - 9 December 2026, Windows, Python 3.15.2.**

Changed README, `SETUP.md`, canonical `AGENTS.md` and front-door/setup skill guidance. The README leads with one owner, relevant checks and a short handoff, then gives concrete backend/UI/security/QA deliverables for larger work. Shared guidance requires a demonstrated unmet need before adding dependencies, abstractions or mandatory steps. WF-007 switches and WF-008 model overrides are explicitly planned; WF-005 remains queued. No new process gate, runtime dependency or configuration system was added.

`python -B -m unittest discover -s tests -p test_documentation.py -v` exited 0: 3 tests passed, exercising both published handoff paths and matching README routing examples to CLI/MCP behavior. `python -B -` with the local-link/newline assertion script exited 0: 16 pages and 89 local link targets checked. `python -B scripts/build_plugin.py` and `python -B scripts/build_plugin.py --check` each exited 0. `git diff --check` exited 0.

Lead performed documentation self-review; the separate QA reviewer checked the integrated runtime policies, including read-only boundaries, blocker preservation and current-input evidence. The reviewer found a false missing-host-result gap; it was fixed and rechecked.

**Skipped / Not Checked / Known Risks:** External vendor claims in the supplied research guide were not revalidated; the guide remains a source of principles. Live hosts, non-Windows platforms and packaging with missing `setuptools` were not exercised. No productivity gain is claimed.
