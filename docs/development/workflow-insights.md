# Engineering workflow insights

Reviewed 9 December 2026 against checkout `46a59bd` and the existing, untracked [Agentic Team Engineering Workflow guide](agentic-team-engineering-workflow.md). This assessment adds documentation only. The guide remains unchanged.

**What this repo does:** It distributes instructions, specialist profiles and a prompt router for coding agents, plus setup tools and a local verification recorder. The host runs the agents; this package does not run an autonomous engineering team. The assumed use is one small engineering team, one active owner per mutable area, and occasional bounded delegation.

**Verdict: useful core, overengineered defaults for small tasks.** Keep clear ownership, scoped changes, real verification and human control of sensitive actions. Reduce automatic team expansion and mandatory bookkeeping before adding capabilities. The evidence below supports a complexity assessment; it does not establish a measured productivity loss.

## How to read the guide

Use its principles to choose the smallest complete process. Its eight lifecycle stages, role catalog, example folders, reference stack and tool list are design aids. They do not each need a matching module, file, agent, command or integration.

The guide itself says:

- Sections 4 and 8: the architecture is a reference model and file names are conventions.
- Sections 5 and 17.4: roles are responsibilities; use one agent when one can finish the task.
- Sections 6 and 9: begin with bounded delegation; sequential work in one checkout is valid.
- Section 15: add persistent state and advanced orchestration when demonstrated needs justify them.

The Next.js/NestJS/Flutter example describes a possible application team. It is not this Python package's required architecture. Missing mobile agents, OpenTelemetry, agent SDKs, extra planning files or database migration gates are not defects here.

## Documented intent versus implementation

| Guide principle | Current implementation and limit | Simple decision |
| --- | --- | --- |
| One coordinator, specialists as needed | [Instructions](../../AGENTS.md) allow direct trivial work, but also require every specialist for cross-functional work. [Routing](../../core/translator.py) can produce that full crew from keywords. | Keep the coordinator; select specialists by concrete deliverable. |
| Clear task contract and ownership | The translator emits a goal, invariants, proof question and handoff template. These are guidance, not a scheduler or a file ownership lock. | Keep a short brief in the task or PR. |
| Isolate concurrent edits | Instructions describe ownership and isolation. The router does not create branches or worktrees. | Work sequentially by default; isolate parallel writers. Read-only reviewers can share the checkout. |
| Reproducible verification | [Evidence capture](../../core/evidence.py) executes explicit commands, records exit/output and fingerprints declared files. It rejects stale, failed, flagged skipped or mocked evidence. It does not discover every relevant input or judge test quality. | Keep commands and actual results. Use the recorder where resumability helps. |
| Independent review | A Review phase and companion reports exist, but do not establish a separate reviewer identity or prove independence. | Identify who reviewed; call self-review self-review. |
| CI and protected integration | [CI](../../.github/workflows/ci.yml) installs the package, checks a wheel, runs tests and checks the plugin payload on Python 3.10/3.12. Remote branch rules and release approvals are not established by these files. | Use existing CI and hosting controls; do not build a second merge gate. |
| Permission boundaries | [Adapters](../../core/adapters.py) emit some native sandbox/tool restrictions. Other restrictions remain instructions; support varies by host. The [harness report](harness-validation.md) distinguishes these cases. | Inspect the selected host's effective permissions. A role title is not a security boundary. |
| Durable context | [Context resolution](../../core/context.py) supports local and explicitly configured external context. | Keep one authoritative project context; avoid extra memory infrastructure. |
| Optional tools | [Capability detection](../../core/capabilities.py) reads skill metadata. For applicable work, detected companions require a result or an unavailability record before completion. No companion is executed by detection. | Tool discovery should inform choices; task scope should determine required reviews. |
| Measure before expanding | The [benchmark archive](../../benchmarks/results/v1.0.0.md) records zero observed participant runs and pending comparative sign-off. | Do not claim team size, cost or delivery gains from preparation and evaluator calibration. |

The important distinction is between **instructions**, **local records**, and **enforced controls**. The CLI can enforce its own phase transitions. It cannot force an agent to use it, ensure a complete test plan, enforce another host's tools, or protect a remote merge.

## The smallest workflow worth keeping

```text
Request and scope -> One owner makes the change -> Relevant checks
                 -> Review proportional to risk -> Human integration
```

1. Record the outcome, protected behavior and one observable acceptance example. Resolve material ambiguity with the human owner; the existing request can supply scope for routine work.
2. Let one agent inspect and implement. Add a specialist for missing expertise, a separate reviewer or a truly independent workstream. Give each delegated task allowed paths and a result to return.
3. Run the narrowest meaningful check, then impacted checks and existing CI. Rerun affected checks after edits. Preserve failures and state what remained untested.
4. Review the diff against the request. Use independent review for significant or risky changes. A trivial documentation correction needs a proportionate check, not a standing committee.
5. Hand off changed paths, commands/results and material gaps. Apply existing human merge and release rules. Obtain explicit authorization for sensitive side effects.

A brief can fit in five lines:

```text
Outcome: Clearing search must prevent older responses from appearing.
Owner/scope: One implementer; search state and its regression test.
Preserve: Public API, unrelated URL parameters and keyboard behavior.
Proof: Reproduce old response arriving last; clear-query and failure cases pass.
Handoff: Changed files, exact checks/results, reviewer and remaining risks.
```

For this task, one read-only runtime reviewer supplied implementation findings; the lead wrote and checked this document. That is narrower than delegating every named responsibility. The document itself received self-review, not independent editorial approval.

## Bonus: complexity and defect findings

### Must fix

1. **The bundle check rejects a Windows checkout for line endings.** ([scripts/build_plugin.py:21,59–65](../../scripts/build_plugin.py))

   **What this is:** The builder compares the generated launcher with an embedded byte string to detect package drift.

   **Problem:** `python -B scripts/build_plugin.py --check` exits 1 here, reporting a stale `skills/hawkins/runtime/hawkins_cli.py`. Git reports `i/lf w/crlf`; normalizing CRLF to LF makes the launcher equal to the embedded content. This is a baseline portability defect, not a change introduced by this assessment.

   **Fix:** Declare LF for the generated launcher in `.gitattributes`, or normalize line endings specifically for this generated text comparison. Preserve checks for actual content drift and unexpected files.

   **If we skip it:** A Windows contributor can get a failed payload check without a semantic code change. This does not establish a failure in the Ubuntu CI run.

### Should fix

2. **A task's wording can expand it into a full team.** ([core/translator.py:50,249–257,393–397](../../core/translator.py); [AGENTS.md:58,69,76](../../AGENTS.md))

   **What this is:** Keyword rules choose a protocol and generate role assignments.

   **Problem:** `Add an end-to-end test for the API response parser` returns `feature`, a full crew and all seven specialists. The full-team branch runs before the tests-only branch. This follows the broad full-team policy while undermining the smallest-crew guidance. The translator produces a brief; it does not actually launch those agents.

   **Fix:** Give narrow task scope precedence and assign only roles with a concrete deliverable. Align the instruction and schema descriptions with that rule. Use existing routing code and add the concrete regression case; no new routing framework is needed.

   **If we skip it:** A host following the brief can spend time on unrelated planning, UI, security, release and documentation handoffs for one test.

3. **Small tasks inherit a persistent six-phase ceremony.** ([AGENTS.md:100](../../AGENTS.md); [workflow.py:13,120–139](../../workflow.py))

   **What this is:** The local CLI saves progress and gates Discover, Plan, Execute, Verify, Review and Handoff.

   **Problem:** When Python and writes are available, the instructions require this path even for a small documentation task. A fresh successful task requires at least eight CLI invocations: start, six advances and one check. Logical stages are useful; recording every transition is a separate cost.

   **Fix:** Let a short task summary and existing CI evidence satisfy routine work. Reserve the existing persistent recorder for interrupted, long-running or explicitly traceable tasks. Change the policy deliberately; this assessment followed the current rule rather than silently bypassing it.

   **If we skip it:** Every small change pays bookkeeping cost. Keep SQLite, freshness checks and interrupted-command recovery for users who need them; replacing the storage engine would miss the problem.

4. **Detected optional tools create required reports.** ([core/capabilities.py:73–90](../../core/capabilities.py); [workflow.py:95–106](../../workflow.py))

   **What this is:** Metadata detection selects applicable UI, review and debt companions. The CLI records host-reported results.

   **Problem:** With matching metadata and applicable files/work, completion requires a report or explicit unavailability record. Merely installing a debt skill can add a debt inventory to code-task review. Missing metadata has a fallback, but installed metadata increases ceremony without proving the tool can run.

   **Fix:** Require reviews chosen for the task's risks. Keep discovery advisory and debt inventories request-driven. Preserve unresolved blocking findings, fresh evidence and honest availability reporting.

   **If we skip it:** Two otherwise identical tasks can need different completion steps because of unrelated host installations.

### What should stay

- **No runtime dependencies:** [pyproject.toml](../../pyproject.toml) declares none. Adding an agent framework would need a concrete unmet requirement.
- **Safe installation and recovery:** Conflict checks, path restrictions, explicit application, redaction and interrupted-command handling protect real writes. Simplification must preserve them.
- **Generated plugin payloads:** Copies under `plugins/hawkins` serve distribution. The allowlisted builder and CI check make them generated artifacts, not separately maintained implementations. Fix the line-ending defect rather than deleting the drift check.
- **Host adapters:** Ten targets are advertised product scope. A single team needs one target, but that does not prove the other adapters are unused. Freeze expansion until demand justifies more support.
- **Tests:** Tests of installer writes, stale evidence and failed-command recovery verify meaningful behavior. Their existence is not evidence of overengineering.

Current generated guide sizes also deserve restraint: `python -B -m core.context_sizes` reports 22,197 UTF-8 bytes for the default Codex guide and 26,444 for Universal. These count guide bodies, not total tokens or measured model cost. The older [size report](context-size.md) is a historical snapshot. Keep essential rules in the default context and link detailed role/playbook material when needed; do not build a context optimization service.

## Recommended next changes

Fix the Windows check first. Then reconcile the smallest-crew rule, allow proportionate evidence for routine tasks, and make optional companion reports task-selected. Those are targeted changes to existing behavior and instructions. This document does not implement or authorize a broader rewrite.

Keep advanced orchestration, automatic worktree management, telemetry services, extra templates and new agents out of the initial workflow. Add one capability only after a real task shows what fails without it. Track accepted outcome, rework, elapsed effort and agent cost in existing task records before building measurement infrastructure.

**Lean:** Line savings are unmeasured; there are zero runtime dependencies to remove. The clearest reduction is fewer required agents and process steps, with no loss of verification or authorization.

## Evidence and verification

Source inspection covered the local guide, repository instructions, README/setup and harness reports, canonical router/schema/adapters, CLI/MCP surfaces, evidence/capability handling, workflow persistence, packaging/CI and related tests. A separate read-only implementation reviewer supplied the runtime findings. Generated files were treated as distribution outputs.

The evidence block below records fresh checks for this assessment; historical reports are identified as such above.

**Evidence Block — Windows checkout, Python CLI; commands run from the repository root.**

| Exact command | Exit | Observed result / tested paths |
| --- | ---: | --- |
| `python -B -m unittest discover -s tests -p test_documentation.py -v` | 0 | 2 tests passed: README routing examples and the installed workflow walkthrough. |
| `python -B -m unittest discover -s tests -p test_command_routing.py -v` | 0 | 4 tests passed: explicit command precedence and CLI/MCP routing. |
| `python -B -m unittest discover -s tests -p test_companion_workflow.py -v` | 0 | 3 tests passed: companion gates, unavailability and inferred UI scope. |
| `python -B -m unittest discover -s tests -p test_workflow.py -v` | 0 | 4 tests passed: installed workflow, stale evidence, failure history and interruption recovery. |
| `python -B scripts/build_plugin.py --check` | 1 | Baseline failure: generated launcher line endings; findings above remain open. |
| `git ls-files --eol plugins/hawkins/skills/hawkins/runtime/hawkins_cli.py` | 0 | `i/lf w/crlf`: indexed LF, working-tree CRLF. |
| `python -B -m core.context_sizes` | 0 | Current generated guide sizes quoted above. |

The four suites passed 13 tests without skips. They exercise disposable projects and synthetic metadata/files; the interruption test deliberately terminates the workflow process at the crash window. These results verify the named behaviors, not every host or the quality of an engineering team's outcomes. The tests do not yet assert the misrouted end-to-end-test example.

The final document also receives local link, newline and whitespace assertions through the task's `check` command, which records its exact arguments and document fingerprint. `git diff --check` covers tracked changes only; the explicit document assertions cover this new untracked file. The runtime reviewer ran the three runtime suites and the negative bundle check; the lead ran the documentation suite and document checks.

## TL;DR

The project has a useful core, but its defaults add too much ceremony for small tasks.

- Treat the guide's roles, stages and example files as options to adapt to the task.
- Start with one owner, relevant checks and review proportional to risk. Add specialists only for a concrete need.
- Reduce automatic full-team routing, mandatory phase bookkeeping and reports triggered by optional tools.
- Keep tests, verification evidence, safe installation, recovery and human approval for sensitive actions.
- Fix the Windows line-ending check first. Add more automation only when real tasks show it helps.

## Skipped / Not Checked / Known Risks

No code was changed and the findings remain open. The full repository suite, fresh wheel installation, live host discovery/tool enforcement, hosted branch rules, production releases and participant benchmarks were not run for this assessment. External vendor links and version claims inside the supplied guide were not revalidated. No measured cost, latency or line-saving claim is made. The source guide was already untracked and must accompany this report if both are shared from Git. The local workflow database records this task but is ignored by Git.
