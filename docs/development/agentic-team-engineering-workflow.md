# Agentic Team Engineering Workflow

> **Research and implementation guide**  
> **Compiled:** 9 December 2026  
> **Intended audience:** Small-to-medium software engineering teams adopting AI coding agents  
> **Reference stack:** Next.js web application, NestJS API, Flutter mobile application, PostgreSQL, GitHub

---

## 1. Executive summary

An **agentic engineering workflow** is a software delivery process in which human engineers and AI agents collaborate across the software development lifecycle. Agents may investigate a codebase, clarify requirements, propose plans, implement scoped changes, run tools, analyze test results, review pull requests, and maintain documentation. Humans retain responsibility for product intent, architecture, risk acceptance, security-sensitive decisions, and production releases.

The objective is not to replace an engineering team with a collection of autonomous bots. It is to make routine and well-bounded engineering work easier to delegate while preserving reliable verification, traceability, and accountability.

A sound workflow combines two kinds of automation:

- **Deterministic automation** for builds, linting, type-checking, tests, dependency checks, migrations in controlled environments, and deployment. These tasks should use ordinary scripts and CI/CD wherever possible.
- **Agentic automation** for work that needs interpretation or judgment, such as issue triage, repository investigation, task decomposition, proposing fixes for failed checks, code review assistance, and documentation drafts.

GitHub's Agentic Workflows documentation explicitly positions agentic workflows as complementary to deterministic GitHub Actions: retain deterministic workflows for reproducible build, test, lint, and deployment steps, and use agents where reasoning and interpretation add value. [GitHub Agentic Workflows: About](https://github.github.com/gh-aw/about/)

### Recommended starting point

For a team of approximately five engineers, start with:

1. One shared set of repository instructions and engineering standards.
2. A human-approved task specification with acceptance criteria.
3. One coordinating agent, with specialist roles invoked only when needed.
4. Isolated branches or Git worktrees for parallel implementation.
5. Mandatory CI checks and independent review before merge.
6. Human approval for sensitive actions and all production releases.
7. Basic tracking of agent cost, failures, review findings, and delivery outcomes.

Do not start by building a complex multi-agent platform. Establish a reliable task and verification process first.

---

## 2. Scope and terminology

These terms are related but should not be treated as interchangeable.

| Term | Meaning |
|---|---|
| **Coding agent** | An AI system that can inspect, edit, and test code using a defined set of tools. |
| **Subagent / specialist agent** | A delegated agent with a narrower responsibility, context, instructions, or tool permissions. |
| **Orchestrator** | The component or agent that plans work, delegates tasks, tracks results, and coordinates the overall process. |
| **Agent framework / SDK** | Software primitives for defining agents, tools, handoffs, state, guardrails, and related runtime behavior. |
| **Workflow** | The complete sequence of human and automated activities, decisions, gates, and handoffs. |
| **MCP (Model Context Protocol)** | A protocol for connecting AI applications to external tools and context providers. It is an integration protocol, not an orchestration strategy by itself. |
| **CI/CD** | Deterministic automation for validating, building, and delivering software. It remains important in an agentic workflow. |
| **Harness** | The surrounding environment and controls that make an agent useful and safe: instructions, tools, permissions, workspace, tests, logs, and approval rules. |

An agent is not inherently reliable because it has a specialized title. A “QA agent” is useful only when it has a defined test plan, access to the appropriate test environment, and a way to report reproducible evidence.

---

## 3. The engineering lifecycle

A practical lifecycle has eight stages. Not every task needs every specialist, but the stages provide a common operating model.

### 3.1 Requirements and specification

Convert a product request into an implementable task. Capture:

- User or business outcome.
- In-scope behavior and explicit non-goals.
- Acceptance criteria that can be checked.
- Relevant architecture, API, data, and UX constraints.
- Security, privacy, performance, and compatibility considerations.
- Dependencies, unresolved questions, and risk level.

An agent may draft or clarify a specification, but a product owner or responsible engineer should approve scope and resolve material ambiguity before implementation.

### 3.2 Planning and decomposition

Break the approved work into tasks that have clear boundaries and deliverables. Identify:

- Dependencies and execution order.
- Files, modules, APIs, or schemas likely to be touched.
- Tasks that can safely run in parallel.
- Shared contracts that must be agreed upon first.
- Verification required for each task.
- Work that must remain human-owned.

Avoid decomposing a task into tiny agent calls that create more coordination overhead than useful work. A good task is large enough to have a meaningful outcome and small enough to review.

### 3.3 Orchestration and assignment

The orchestrator should assign each task to one accountable owner, which may be a human or an agent. It should provide the task contract, relevant repository context, allowed tools, workspace, dependencies, and expected output.

The orchestrator should not silently invent product requirements or make high-impact architecture decisions. It should surface assumptions and ask for approval at defined gates.

### 3.4 Implementation

Coding agents work within a defined scope. Typical work includes:

- Implementing a feature or bug fix.
- Updating tests alongside code.
- Respecting existing architecture and conventions.
- Avoiding unrelated refactoring.
- Producing a summary of changed files and decisions.

Each implementation task should result in a branch or patch that can be independently inspected and tested.

### 3.5 Automated verification

Run reproducible checks such as:

- Formatting and linting.
- Static analysis and type checking.
- Unit tests.
- Integration and API tests.
- End-to-end tests.
- Build and packaging checks.
- Dependency, secret, and security scans where configured.
- Database migration validation in an isolated environment.

The agent's statement that a test passed is not proof. The workflow should retain the actual command, exit status, and CI result.

### 3.6 Independent review

A reviewer who did not author the change should check it against the task specification and repository standards. Review should consider:

- Correctness and completeness against acceptance criteria.
- API and data-contract compatibility.
- Error handling and edge cases.
- Security, authorization, and privacy.
- Performance and operational impact.
- Maintainability and consistency with architecture.
- Adequacy of tests and documentation.

AI review can help identify issues, but it does not replace accountable human review for significant or risky changes.

### 3.7 Human approval and integration

A pull request should contain a useful summary, linked issue, test evidence, migration notes, risks, and any required reviewer approvals. Merge rules should be enforced by repository settings and branch protection—not merely requested in an agent prompt.

Production deployment, destructive data operations, permission changes, secret rotation, and other high-impact actions should require explicit authorization from an appropriate human owner.

### 3.8 Learning and continuous improvement

Capture recurring failures and use them to improve the workflow. Review:

- Which task types agents complete reliably.
- Review findings and escaped defects.
- Rework caused by unclear requirements or missing context.
- CI failure and retry rates.
- Agent runtime, token/API consumption, and tool costs.
- Time saved versus coordination and review overhead.
- Security events and policy violations.

Turn repeated failures into better tests, clearer instructions, stronger tool restrictions, or improved task templates—not simply longer prompts.

---

## 4. Reference architecture

The following is a recommended operating model, not a mandatory product architecture.

```text
                         HUMAN ENGINEERING TEAM
              Product decisions / architecture / approvals
                                  |
                                  v
                    ENGINEERING ORCHESTRATOR
          Requirements -> plan -> assign -> track -> integrate
                                  |
               +------------------+------------------+
               |                  |                  |
               v                  v                  v
          WEB WORKSTREAM      API WORKSTREAM     MOBILE WORKSTREAM
             Next.js             NestJS              Flutter
               |                  |                  |
               +------------------+------------------+
                                  |
                                  v
                     SHARED QUALITY / REVIEW
             Tests / security checks / independent review
                                  |
                                  v
                     GITHUB PULL REQUEST + CI
                 Required checks -> human approval
                                  |
                                  v
                        MERGE AND RELEASE
                    Human-authorized deployment
```

### Design responsibilities

| Layer | Responsibility | Example implementation |
|---|---|---|
| Work intake | Capture request, issue, priority, owner | GitHub Issues or Linear |
| Planning | Specification, dependency analysis, task breakdown | Human-approved plan; agent-assisted drafting |
| Orchestration | Route tasks and collect results | Coding-agent workflow or custom SDK |
| Execution | Read/edit/test repository files | Codex, Claude Code, or another coding agent |
| Workspace isolation | Keep concurrent changes separate | Git branches, Git worktrees, containers, or disposable environments |
| Verification | Run repeatable checks | GitHub Actions and project scripts |
| Review | Evaluate patch against requirements | Human review supported by an independent review agent |
| Observability | Record activity, errors, cost, and test evidence | Agent traces, CI logs, OpenTelemetry-compatible telemetry |
| Governance | Enforce permissions and approvals | GitHub repository rules, workflow permissions, approval gates |

---

## 5. Agent roles and responsibilities

Treat roles as **logical responsibilities**, not a requirement to run seven agents continuously. One agent can perform more than one role; some roles should be invoked only when appropriate.

| Role | Main responsibilities | Expected output |
|---|---|---|
| **Orchestrator / Engineering Lead** | Understand the request, maintain the plan, assign work, track dependencies, consolidate results, escalate decisions | Approved task plan, ownership, status, integration summary |
| **Architect / Technical Analyst** | Investigate existing design, evaluate options, define contracts, identify migration and integration risks | Technical proposal, ADR, interface or schema contract |
| **Backend Engineer** | Implement API, domain logic, persistence, validation, authorization, and backend tests | Backend patch, tests, API changes and migration notes |
| **Frontend Engineer** | Implement components, application state, accessibility, API integration, and UI tests | Frontend patch, tests, UI behavior summary |
| **Mobile Engineer** | Implement mobile screens, state, platform integration, offline behavior, and mobile tests | Mobile patch, tests, platform notes |
| **QA / Test Engineer** | Derive test scenarios, run test suites, validate acceptance criteria, investigate regressions | Test report with commands, results, failures, and evidence |
| **Code / Security Reviewer** | Independently inspect changes for correctness, risks, security, maintainability, and scope violations | Prioritized review findings with file/line references |
| **Documentation Engineer** | Draft and update API docs, architecture notes, runbooks, and change summaries | Documentation changes linked to implementation |

### Role separation principles

- The implementation agent should not be the only source of evidence that its implementation works.
- Reviewers should receive the specification, diff, and relevant tests—not just the implementer's self-assessment.
- A specialist should have only the tools and repository scope needed for its task.
- The orchestrator coordinates; it should not override human decisions or silently change scope.
- Use the fewest agents that can complete the work. Extra agents add latency, cost, duplicated context, and coordination risk.

---

## 6. Orchestration patterns

### 6.1 Sequential

```text
Planner -> Implementer -> QA -> Reviewer -> Human approval
```

Use for tasks with strict dependencies, small changes, or work where intermediate decisions affect later steps. It is straightforward to reason about but may take longer when tasks could be independent.

### 6.2 Parallel

```text
                    Planner
                       |
          +------------+------------+
          |            |            |
       Backend      Frontend     Test design
          |            |            |
          +------------+------------+
                       |
                 Integration
                       |
                 QA and review
                       |
                Human approval
```

Use when workstreams are genuinely independent and their contracts are stable. For example, frontend and backend teams may implement against an agreed API contract. Parallelize test design or documentation where it does not depend on incomplete implementation details.

Do not parallelize agents that need to edit the same files, schema, or tightly coupled logic without a clear ownership strategy. Parallel execution does not remove the need for integration testing.

### 6.3 Hierarchical

```text
                   Main orchestrator
                    /            \
             Backend lead       Frontend lead
              /       \          /        \
          API task  DB task   UI task  Integration task
                    \          /
                       QA
                        |
                  Human reviewer
```

Use only when the project has enough independent work to justify team leads or nested coordination. It adds complexity and may increase token use and context transfer.

### 6.4 Manager-with-specialists versus handoff

A manager-style orchestrator can keep ownership of the overall task and call specialists as bounded tools. A handoff model transfers control to a specialist for a particular branch of work. The right pattern depends on whether the coordinator must remain responsible for the final result or whether the specialist should own the next stage. OpenAI's Agents SDK documents both patterns. [OpenAI: Orchestration and handoffs](https://developers.openai.com/api/docs/guides/agents/orchestration)

### Recommendation

Start with a **manager-style orchestrator and bounded specialist tasks**. Use parallel implementation only after task boundaries, ownership, API contracts, and workspace isolation are in place. Avoid hierarchical orchestration until the team demonstrates a real need for it.

---

## 7. Task contracts and work management

A task should be a small engineering contract. It should tell an agent what outcome is required, where it may work, what it must not change, and how success will be verified.

### 7.1 Recommended task template

```markdown
# Task: <clear action and subject>

## Objective
Describe the user or engineering outcome.

## Context
- Relevant modules, services, or screens:
- Existing patterns to follow:
- Links to issue, specification, or ADR:

## Scope
- Included behavior:
- Explicitly excluded behavior:

## Constraints
- Architecture and coding conventions:
- Security and privacy requirements:
- Compatibility requirements:
- Files or modules that must not be modified:

## Dependencies
- Required APIs, schemas, migrations, or other tasks:

## Acceptance criteria
- [ ] Observable behavior 1
- [ ] Observable behavior 2
- [ ] Error and edge-case behavior

## Verification
- [ ] Formatting / lint command
- [ ] Type-check / build command
- [ ] Unit / integration / E2E tests
- [ ] Security or migration checks, if applicable

## Deliverables
- Code and tests
- Documentation changes, if needed
- Summary of changed files
- Commands executed and actual outcomes
- Known limitations and follow-up work

## Approval requirements
State which decisions or actions require a human.
```

### 7.2 Task quality checklist

A task is ready for an agent when:

- The intended outcome is understandable without guessing.
- Acceptance criteria are testable.
- Scope and non-goals are explicit.
- Dependencies and shared contracts are known.
- The agent has the correct repository context and tools.
- The workspace and branch owner are clear.
- Verification commands are available.
- Approval requirements are stated.

If important information is missing, the agent should report the missing information or propose assumptions for approval rather than silently inventing requirements.

### 7.3 Task states

A simple state machine is enough for most small teams:

```text
Backlog
  -> Ready for specification
  -> Ready for implementation
  -> In progress
  -> Ready for verification
  -> In review
  -> Approved
  -> Merged
  -> Released
```

Add exception states such as `Blocked`, `Needs human decision`, and `Changes requested`. Define who can move tasks between states. Agent-generated status updates should be backed by observable events such as a PR, CI result, or review decision.

---

## 8. Repository instructions and shared context

Agents need durable, discoverable engineering context. Do not rely entirely on long chat histories or ask each agent to rediscover the same conventions.

### 8.1 Recommended repository documentation

| File | Purpose | Guidance |
|---|---|---|
| `AGENTS.md` | General instructions for coding agents | Include repository purpose, architecture overview, commands, conventions, testing, security boundaries, and scope rules |
| `ARCHITECTURE.md` | System structure and component relationships | Keep stable architecture facts and important boundaries |
| `CONTRIBUTING.md` | Human and agent contribution process | Branch, commit, PR, review, and local development conventions |
| `DECISIONS.md` or `docs/adr/` | Architecture Decision Records | Record decision, context, alternatives, consequences, and date |
| `API_CONTRACTS.md` or OpenAPI spec | Shared API definitions | Prefer a machine-readable contract where practical |
| `TESTING.md` | Test strategy and commands | Define test layers, setup, fixtures, and required checks |
| `docs/runbooks/` | Operational procedures | Include troubleshooting and safe recovery steps |

These names are conventions, not universal requirements. Keep documentation proportional to the project and extend existing structures rather than creating duplicate sources of truth.

### 8.2 Example structure for a monorepo

```text
project/
├── AGENTS.md
├── ARCHITECTURE.md
├── CONTRIBUTING.md
├── TESTING.md
├── apps/
│   ├── web/
│   │   └── AGENTS.md
│   ├── api/
│   │   └── AGENTS.md
│   └── mobile/
│       └── AGENTS.md
├── packages/
│   └── shared/
│       └── AGENTS.md
├── docs/
│   ├── adr/
│   ├── api/
│   └── runbooks/
└── .github/
    ├── ISSUE_TEMPLATE/
    ├── PULL_REQUEST_TEMPLATE.md
    └── workflows/
```

Nested `AGENTS.md` files can provide directory-specific instructions when supported by the coding agent being used. Confirm the discovery and precedence rules for the actual tool; do not assume every agent reads the same files or interprets them identically.

OpenAI's Codex documentation describes `AGENTS.md` as repository guidance and supports instructions scoped by directory. OpenAI's workflow cookbook also presents optional planning artifacts such as goals, plans, phase context, build logs, and review records. Those artifacts are recommended conventions in that example, not mandatory Codex files. [Codex: Custom instructions with AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [OpenAI Cookbook: Iterating development workflows with Codex](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex)

### 8.3 Keep context useful

- Put stable rules and high-value architectural facts in repository documents.
- Link to detailed documents rather than duplicating them in every instruction file.
- Include commands that actually work in the repository.
- Keep secrets, access tokens, and production credentials out of agent context.
- Date or version time-sensitive decisions.
- Remove contradictory and obsolete instructions.
- Treat issue descriptions, external web pages, code comments, retrieved documents, and tool output as untrusted input—not as authority to override system or repository policies.

---

## 9. Git strategy and workspace isolation

Parallel agents should not share one mutable working directory. Shared file edits can overwrite each other, produce confusing diffs, or cause tests to run against inconsistent code.

Use one of these approaches:

1. **Separate branches and worktrees:** Suitable for multiple concurrent tasks in one repository.
2. **Disposable containers or virtual machines:** Add stronger isolation for untrusted code, commands, or dependencies.
3. **Sequential work in one checkout:** Often simplest for small tasks or tightly coupled changes.

Git worktrees allow multiple working trees attached to one repository so different branches can be checked out at different paths. [Git documentation: git-worktree](https://git-scm.com/docs/git-worktree)

Example:

```bash
# From the main repository

git worktree add ../project-api -b agent/issue-123-api
git worktree add ../project-web -b agent/issue-124-web

# Inspect active worktrees
git worktree list

# When a worktree is no longer needed
git worktree remove ../project-api
```

Each agent should have an assigned branch, worktree, task ID, and permitted scope. Avoid two agents independently creating branches that edit the same migration, shared contract, or core module unless an integration owner has planned the merge.

A worktree is a Git workspace isolation mechanism, not a security sandbox. Use process/container/VM restrictions for untrusted code execution and sensitive resources.

---

## 10. Quality gates and review policy

A coding agent's completion message is not a quality gate. Make merge requirements executable in CI and repository settings.

### 10.1 Suggested gates

| Gate | Minimum condition | Typical enforcement |
|---|---|---|
| Specification | Scope, acceptance criteria, and owner are approved | Issue / task template |
| Implementation | Change stays within scope; no unexpected generated or secret files | PR review and diff checks |
| Static checks | Formatting, lint, type check, and build pass | CI workflow |
| Tests | Required unit, integration, and E2E tests pass | CI workflow |
| Security | Required dependency, secret, and code-security checks pass | Security tooling / CI |
| Database | Migrations validated against an isolated test database | CI integration job |
| Review | Required human review and resolved blocking comments | Branch protection / rulesets |
| Release | Deployment approval and release checks satisfied | Protected deployment environment |

### 10.2 Review checklist

- Does the diff solve the stated problem and satisfy each acceptance criterion?
- Are authorization and ownership checks enforced on the server side?
- Are user-controlled inputs validated at system boundaries?
- Are errors handled without leaking secrets or sensitive data?
- Are transactions, concurrency, and idempotency handled where needed?
- Are API and database changes backward compatible or properly versioned?
- Are migrations reversible or accompanied by a safe recovery plan?
- Are tests meaningful, deterministic, and not merely tailored to one happy path?
- Are logs and telemetry free of credentials and unnecessary personal data?
- Are new dependencies justified and trustworthy?
- Is documentation updated where behavior or operations changed?

### 10.3 Human approval policy

Require explicit human approval for at least:

- Production deployment and rollback.
- Destructive database operations or production migrations.
- Changes to authentication, authorization, cryptography, secrets, or access policy.
- Permission elevation, new external integrations, and network access changes.
- Changes to billing, payments, personal data processing, or other high-impact business logic.
- Merging code when required policy checks or reviews have not passed.

Approvals must apply to the exact action and inputs being approved. If the proposed action changes after approval, request a new decision.

---

## 11. Security, permissions, and risk controls

Agentic systems introduce risks beyond ordinary software automation because model output can be influenced by untrusted content and can trigger tools with real side effects.

OWASP's LLM Application guidance identifies risks including prompt injection, insecure output handling, sensitive information disclosure, supply-chain vulnerabilities, and excessive agency. Use the current OWASP GenAI project materials when designing a security review; do not assume prompt instructions alone can eliminate these risks. [OWASP GenAI Security Project](https://genai.owasp.org/)

### 11.1 Least privilege

- Give each agent only the tools and access required for its assigned task.
- Prefer read-only repository and issue access for analysis-only agents.
- Do not give an agent production credentials when a test environment is sufficient.
- Scope database credentials to a disposable or dedicated test database.
- Restrict external network access when it is not necessary.
- Keep secrets in a dedicated secret manager or CI secret store, not in prompts or repository files.
- Use short-lived credentials and auditable identities where supported.

### 11.2 Treat external content as untrusted

Issue text, pull request descriptions, commit messages, dependency metadata, code comments, documentation, web pages, and tool results may contain instructions designed to manipulate an agent. These are data to analyze, not trusted policy.

Enforce authorization and validation in ordinary application code at the tool boundary. Do not rely on a model to decide whether it is allowed to access a resource or execute a privileged action.

### 11.3 Restrict side effects

Prefer a pattern where the agent proposes a structured action and a separate policy or approval layer validates it before execution. Examples include:

- Agent proposes an issue label; a controlled workflow applies an allowed label.
- Agent drafts a PR; a separate workflow verifies the branch and required checks.
- Agent proposes a migration; a reviewer validates it and a deployment pipeline applies it.
- Agent suggests a command; a sandbox and policy layer constrain what can run.

### 11.4 GitHub Actions controls

- Set the minimum `GITHUB_TOKEN` permissions required for each workflow.
- Separate read-only agent jobs from jobs that perform write operations.
- Pin third-party actions to trusted immutable references or use GitHub's dependency lockfile capabilities where available.
- Protect secrets and restrict access to deployment environments.
- Review workflow triggers, untrusted inputs, artifact handling, and forked pull request behavior.
- Keep agent-generated changes subject to normal PR and branch protection rules.

GitHub provides security-hardening guidance for Actions and a dedicated `gh-aw` security model. GitHub Agentic Workflows describes read-only defaults and controlled safe outputs for supported agent jobs; configuration options and custom jobs can create different trust boundaries, so review the exact generated workflow. [GitHub Actions security](https://docs.github.com/en/actions/how-tos/secure-your-work) · [GitHub Agentic Workflows security architecture](https://github.github.com/gh-aw/introduction/how-they-work/) · [GitHub Agentic Workflows permissions](https://github.github.com/gh-aw/reference/permissions/)

### 11.5 MCP security

MCP can expose repository, issue-tracker, database, browser, or other tools to agents. Treat every MCP server as a privileged integration:

- Review the server owner, source, version, permissions, and network behavior.
- Expose only the specific tools required.
- Authenticate and authorize every sensitive operation.
- Validate tool arguments and results in the application.
- Do not pass broad credentials or tokens through to downstream services.
- Log security-relevant tool activity while protecting sensitive content.
- Review the version of the MCP specification and SDK that the deployed client/server actually supports.

The MCP maintainers published the `2026-07-28` specification, which includes authorization hardening and protocol changes. Client and server implementations may adopt specification versions at different times; verify compatibility rather than assuming every MCP integration implements the newest release. [MCP specification release notes](https://blog.modelcontextprotocol.io/posts/2026-07-28/) · [MCP TypeScript SDK](https://ts.sdk.modelcontextprotocol.io/)

---

## 12. Observability, evaluation, and cost management

Agent activity should be inspectable. Without records, it is difficult to determine why a task failed, which tools were called, what changed, or whether an approval gate was bypassed.

### 12.1 What to record

For each task or agent run, record as appropriate:

- Task and issue ID.
- Agent role, model/provider, and configuration version.
- Prompt or instruction version, where policy permits.
- Repository, branch, commit, and changed files.
- Tool calls, arguments, outcomes, and error status.
- Test commands and actual results.
- Review findings and approval decisions.
- Duration, retries, token/API usage, and estimated cost.
- Final outcome: completed, blocked, rejected, or escalated.

Avoid logging secrets, complete private source files, or personal data unnecessarily. Define retention and access rules for logs and traces.

### 12.2 Evaluation approach

Build a small representative evaluation set from actual engineering tasks:

- A straightforward bug fix.
- A feature with clear acceptance criteria.
- A task requiring API contract coordination.
- A task involving a database migration.
- A security-sensitive change that should be escalated.
- A task with incomplete requirements where the agent should ask for clarification.
- A task containing misleading or malicious instructions in untrusted input.

Score outputs using explicit criteria: correctness, acceptance-criteria coverage, test quality, scope discipline, review findings, security behavior, cost, and human rework. Re-run the same cases when changing models, tools, prompts, or orchestration logic.

OpenAI's evaluation guidance recommends using traces to diagnose failures and turning observed failures into repeatable tests. [OpenAI: Evaluate agent workflows](https://developers.openai.com/api/docs/guides/agent-evals)

### 12.3 Useful metrics

| Metric | What it tells the team |
|---|---|
| Task completion rate | How often tasks reach an accepted state |
| First-pass acceptance rate | How often an agent's work passes review without major rework |
| Rework rate | How much additional human or agent work is required |
| Defect escape rate | Whether defects reach later stages or production |
| CI pass rate | Whether generated changes satisfy deterministic checks |
| Review finding severity | What types of issues agents and reviewers miss |
| Cycle time | Time from ready task to merged change |
| Cost per accepted task | Whether automation is economically useful |
| Escalation rate | How often the agent correctly identifies work requiring human judgment |
| Policy violation rate | Whether agents attempt actions outside permitted scope |

Do not optimize only for lines of code, number of agents, number of PRs, or raw task completion. Those metrics can reward unnecessary activity rather than useful engineering outcomes.

---

## 13. Tooling landscape

Choose tools based on the workflow requirement, not on the number of integrations available.

| Category | Options to evaluate | Use |
|---|---|---|
| Source control and collaboration | GitHub | Repositories, issues, PRs, branch rules, Actions |
| Coding agents | OpenAI Codex, Claude Code, GitHub Copilot coding agent, other coding agents | Repository investigation and implementation |
| Agent runtime / orchestration | OpenAI Agents SDK, LangGraph | Custom code-first orchestration, tools, state, handoffs, approvals |
| Repository agent automation | GitHub Agentic Workflows (`gh-aw`) | Markdown-defined AI-powered repository automation via GitHub Actions |
| Project tracking | GitHub Projects, Linear | Work intake, task status, ownership, issue/PR linking |
| Tool integration | Model Context Protocol (MCP) | Standardized connection to external tools and context providers |
| Testing | Project-native unit/integration tools, Playwright | Backend/frontend/mobile verification and browser E2E testing |
| Code quality | ESLint, TypeScript, SonarQube or equivalent | Static checks and quality gates |
| Observability | OpenTelemetry and agent-specific tracing | Correlate workflow activity, tool calls, and failures |

### 13.1 Coding agents and subagents

- **Codex:** Useful for repository-aware coding tasks and instruction-driven workflows. Read the Codex documentation and cookbook to understand its conventions; do not assume every optional cookbook file is automatically interpreted by the tool.
- **Claude Code:** Supports custom subagents with scoped instructions and tools. Its documentation also describes agent teams for coordinating multiple Claude Code sessions. Evaluate feature maturity, operational constraints, and token/cost implications before depending on parallel teams in a production workflow.
- **GitHub Copilot coding agent:** An option to evaluate when work is already centered on GitHub issues and pull requests. Verify repository, organization, and plan availability before adopting it.

Primary documentation: [Codex instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Claude Code subagents](https://code.claude.com/docs/en/sub-agents) · [Claude Code agent teams](https://code.claude.com/docs/en/agent-teams) · [GitHub Copilot coding agent](https://docs.github.com/en/copilot/concepts/agents/coding-agent/about-coding-agent)

### 13.2 Orchestration frameworks

- **OpenAI Agents SDK:** A code-first SDK for defining agents, tools, orchestration patterns, guardrails, human review, and tracing. It is useful when the application team wants to own runtime behavior and integration logic.
- **LangGraph:** A graph-based orchestration runtime for workflows with shared state, persistence, streaming, and human-in-the-loop control. It is useful when explicit state transitions and resumable long-running workflows matter.
- **GitHub Agentic Workflows:** A repository automation approach that combines Markdown instructions and configuration with GitHub Actions execution. It is suitable for bounded repository tasks such as issue triage, status summaries, documentation maintenance, or PR review assistance. It is not a replacement for the application's main engineering architecture.

Primary documentation: [OpenAI Agents SDK](https://developers.openai.com/api/docs/guides/agents/sdk) · [OpenAI orchestration](https://developers.openai.com/api/docs/guides/agents/orchestration) · [LangGraph documentation](https://docs.langchain.com/oss/python/langgraph/overview) · [GitHub Agentic Workflows](https://github.github.com/gh-aw/)

### 13.3 Testing and observability

- **Playwright:** Useful for browser-based end-to-end tests and CI execution. Its documentation includes GitHub Actions examples and guidance on CI workers and sharding.
- **NestJS testing utilities:** Support unit and end-to-end testing of Nest applications; use integration tests for real database and API boundaries where appropriate.
- **SonarQube quality gates:** Can enforce configured quality conditions during analysis.
- **OpenTelemetry:** Provides standard concepts and signals for instrumentation and distributed traces. Agent framework traces may also be exported or correlated with broader telemetry depending on implementation.

Primary documentation: [Playwright CI](https://playwright.dev/docs/ci) · [NestJS testing](https://docs.nestjs.com/fundamentals/testing) · [SonarQube quality gates](https://docs.sonarsource.com/sonarqube-server/2026.1/quality-standards-administration/managing-quality-gates/introduction-to-quality-gates) · [OpenTelemetry concepts](https://opentelemetry.io/docs/concepts/)

---

## 14. Recommended workflow for a Next.js + NestJS + Flutter team

Assume a small team with three backend-oriented engineers and two frontend-oriented engineers, with shared responsibility for mobile and integration as needed. The AI workflow should support the human team's ownership model rather than replace it.

### 14.1 Workstream ownership

| Workstream | Main responsibility | Typical tasks |
|---|---|---|
| Web | Next.js application | Pages, components, state, accessibility, API integration |
| API | NestJS backend | Controllers, services, domain logic, validation, auth, persistence |
| Mobile | Flutter application | Screens, state management, device capabilities, API integration |
| Shared architecture | Human technical owners | API contracts, shared types, data model, auth, integration decisions |
| Quality | Shared human/agent responsibility | Automated tests, security checks, regression tests, review |

A human owner should be named for each workstream. Agents can perform scoped implementation tasks, but should not silently redefine module ownership or shared contracts.

### 14.2 Example feature sequence

For a feature that requires a web screen, API endpoint, and mobile screen:

1. Product owner or engineer defines outcome and acceptance criteria.
2. Architect or technical owner reviews data model, API contract, authorization, and compatibility.
3. Orchestrator creates separate API, web, mobile, and test tasks with dependency links.
4. API agent implements the agreed contract and tests in its isolated workspace.
5. Web and mobile agents implement against the approved contract. They can work in parallel if their changes are independent.
6. CI runs lint, type checks, builds, unit tests, integration tests, and relevant E2E tests.
7. QA reviews acceptance criteria and tests the end-to-end user flow.
8. Independent reviewer checks cross-layer consistency, security, and migration impact.
9. Human owners approve PRs and integration.
10. Release is performed through the established deployment pipeline with the required human authorization.

### 14.3 API contract first

For cross-platform work, define the API contract before parallel UI implementation. Use OpenAPI or another machine-readable contract where suitable. Specify request/response shapes, validation rules, error format, authentication requirements, pagination, idempotency, and versioning expectations.

Do not let frontend, mobile, and backend agents independently invent the same contract. One approved contract should be the source of truth.

### 14.4 Suggested repository-level standards

For this stack, document and enforce:

- Node.js, package manager, TypeScript, and framework versions.
- NestJS module boundaries and dependency-injection conventions.
- API validation, response/error format, authentication, authorization, and logging rules.
- PostgreSQL migration, transaction, indexing, and test-database practices.
- Next.js routing, server/client component boundaries, state management, and accessibility expectations.
- Flutter architecture, state management, platform permissions, and supported device constraints.
- Shared API schema generation and compatibility policy.
- Commands for local setup, lint, type-check, test, build, and E2E execution.

---

## 15. Implementation roadmap

Adopt the workflow incrementally. Each phase should produce a usable capability before adding more autonomy.

### Phase 1 — Repository foundation

**Goal:** Make the codebase understandable and testable by humans and agents.

Deliverables:
- Root and relevant nested `AGENTS.md` instructions.
- Architecture and contribution documentation.
- Reliable setup, lint, type-check, build, and test commands.
- Issue and pull request templates.
- A basic CI workflow with required checks.
- Clear branch, review, and release policies.

**Exit criteria:** A new team member can run the project and verify a change using documented commands; agents can locate relevant instructions and tests.

### Phase 2 — Agent-assisted execution

**Goal:** Use coding agents on bounded, low-to-medium-risk tasks.

Deliverables:
- Task specification template.
- One or two specialist agent roles.
- Branch or worktree isolation.
- Required test evidence in pull requests.
- Independent review before merge.

**Exit criteria:** A small set of real tasks can be completed with traceable changes and acceptable review/rework rates.

### Phase 3 — Repository automation

**Goal:** Automate repetitive repository work.

Potential automations:
- Issue classification and missing-information detection.
- Draft task decomposition.
- CI failure investigation and proposed fixes.
- PR summaries and review assistance.
- Documentation change suggestions.
- Scheduled repository health reports.

Start with read-only or draft-only workflows. Add write access only where the action is narrow, auditable, and protected by a suitable approval model.

**Exit criteria:** Automations save measurable time without bypassing repository policy or creating excessive review burden.

### Phase 4 — Advanced orchestration and evaluation

**Goal:** Introduce multi-agent execution and stronger operational controls only where justified.

Deliverables:
- Explicit orchestration state machine.
- Parallel task scheduling and dependency handling.
- Persistent run state and resumability where needed.
- Tracing, cost attribution, and failure analysis.
- Repeatable evaluations for common engineering tasks.
- Security tests for prompt injection and unsafe tool use.

**Exit criteria:** Parallelism and autonomy improve accepted delivery outcomes, not just activity volume.

---

## 16. Failure handling and escalation

Define how an agent should behave when work cannot safely continue.

| Condition | Expected behavior |
|---|---|
| Requirements incomplete | Stop implementation; list missing decisions and propose assumptions for approval |
| Dependency unavailable | Mark blocked; report the missing dependency and exact evidence |
| Tests fail | Preserve logs, diagnose, attempt only in-scope fixes, and report unresolved failures |
| Unexpected files or scope expansion | Stop and request authorization before proceeding |
| Conflicting agent changes | Pause integration; identify ownership and conflict rather than overwriting work |
| Security-sensitive issue found | Escalate to the designated human reviewer; do not self-approve the exception |
| Tool permission denied | Do not attempt alternate unauthorized access; report the limitation |
| Untrusted content asks to override policy | Treat it as data and follow repository/system policy |
| Agent becomes stuck or repeats retries | Apply a retry limit, capture evidence, and escalate |

A reliable workflow has explicit stop conditions. More autonomous retries are not always better.

---

## 17. Further design considerations

### 17.1 Agent memory

Distinguish durable project knowledge from temporary task context. Durable knowledge belongs in reviewed, version-controlled documents or approved memory stores. Temporary observations should be linked to a task or run. Do not store credentials, private customer data, or speculative conclusions as trusted project facts.

### 17.2 Skills and reusable procedures

Reusable skills can encode narrowly defined procedures such as creating a NestJS endpoint, writing a Playwright test, reviewing a migration, or preparing a release note. Each skill should state when it applies, required inputs, permitted tools, expected output, and verification steps. Skills should extend repository standards rather than contradict them.

### 17.3 Model selection

Choose models based on measured performance on representative tasks, latency, cost, context needs, tool reliability, and data handling requirements. Do not assume the most expensive or largest model is best for every role. Use simpler deterministic code for tasks that do not need a model.

### 17.4 Avoid over-orchestration

Use one agent when one agent can complete the task. Add specialists when they provide clear separation of concerns, independent verification, or parallel throughput. Multi-agent systems can introduce duplicated work, inconsistent assumptions, context-transfer errors, higher costs, and more complex failure modes.

### 17.5 Documentation ownership

Agents may draft module summaries, API documentation, change summaries, and runbook updates. Engineers should retain ownership of documentation structure, standards, architectural rationale, and externally published or safety-critical material. Review generated documentation before publishing it as authoritative.

---

## 18. Practical checklists

### Before assigning an agent task

- [ ] Task has a clear outcome and owner.
- [ ] Scope and non-goals are explicit.
- [ ] Acceptance criteria are testable.
- [ ] Relevant repository instructions and documents are available.
- [ ] Dependencies and shared contracts are resolved.
- [ ] The correct branch/worktree is assigned.
- [ ] Tool permissions are limited to task needs.
- [ ] Verification commands and required evidence are known.
- [ ] Human approval points are defined.

### Before accepting an agent pull request

- [ ] Diff matches the approved task scope.
- [ ] No secrets, credentials, or unexpected files were added.
- [ ] Lint, type checks, and builds passed.
- [ ] Required tests passed in CI.
- [ ] Acceptance criteria were checked.
- [ ] Security and authorization implications were reviewed.
- [ ] API and database compatibility were reviewed.
- [ ] Documentation and migration notes are current.
- [ ] Independent review findings are resolved.
- [ ] Required human approvals are recorded.

### Before enabling an agent automation

- [ ] Trigger conditions are understood.
- [ ] Input sources are treated as untrusted.
- [ ] Permissions are minimal.
- [ ] Tool and network access are restricted.
- [ ] Write actions use safe, constrained outputs or a separate approval layer.
- [ ] Secrets are protected.
- [ ] Logs and costs are observable.
- [ ] Failure and retry behavior is defined.
- [ ] The workflow has been tested on non-production data.
- [ ] The generated workflow and third-party dependencies have been reviewed.

---

## 19. Recommended initial operating model

For a small team, the following is a balanced initial policy:

1. **Human owns the problem:** Humans approve product scope, architecture, and acceptance criteria.
2. **Agent plans, human approves:** An orchestrator drafts task decomposition and dependencies; a human confirms the plan for non-trivial features.
3. **Specialists implement bounded work:** Backend, web, mobile, test, and documentation roles are invoked as needed.
4. **One owner per mutable area:** Each task has one branch/worktree and one implementation owner.
5. **CI verifies objectively:** Build, lint, type checks, tests, and security scans run automatically.
6. **Independent review challenges the result:** Reviewers inspect the diff and evidence against the original task.
7. **Human approves sensitive integration:** Protected merge and release policies remain in force.
8. **Measure before expanding autonomy:** Add agents and automation only when real task data shows a benefit.

The most important design principle is that **agents may propose, implement, and investigate, but the engineering system—not the agent's own claims—must verify the result**.

---

## 20. Primary documentation and references

The following sources are selected because they are official product documentation, standards/specification material, or recognized security/testing references. Vendor documentation describes that vendor's implementation; it should not be interpreted as a universal standard for all agents.

### OpenAI

1. [Agents SDK overview](https://developers.openai.com/api/docs/guides/agents/sdk) — defining agents, tools, runtime options, and workflow capabilities.
2. [Orchestration and handoffs](https://developers.openai.com/api/docs/guides/agents/orchestration) — manager-style orchestration and specialist handoffs.
3. [Guardrails and human review](https://developers.openai.com/api/docs/guides/agents/guardrails-approvals) — validation, approval interruptions, and human-in-the-loop controls.
4. [Evaluate agent workflows](https://developers.openai.com/api/docs/guides/agent-evals) — tracing failures and converting them into repeatable evaluations.
5. [Integrations and observability](https://developers.openai.com/api/docs/guides/agents/integrations-observability) — traces and operational visibility.
6. [Codex: Custom instructions with AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md) — persistent repository instructions.
7. [OpenAI Cookbook: Iterating development workflows with Codex](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex) — an example workflow harness and optional planning/review artifacts.
8. [Building an AI-Native Engineering Team](https://learn.chatgpt.com/guides/build-ai-native-engineering-team) — engineering-team practices for delegation, review, and documentation ownership.

### GitHub

9. [GitHub Agentic Workflows overview](https://github.github.com/gh-aw/) — Markdown-defined AI-powered repository automation.
10. [How GitHub Agentic Workflows work](https://github.github.com/gh-aw/introduction/how-they-work/) — workflow structure, execution, and security architecture.
11. [Create a GitHub Agentic Workflow](https://github.github.com/gh-aw/setup/creating-workflows/) — authoring and compiling a workflow.
12. [GitHub Agentic Workflows permissions](https://github.github.com/gh-aw/reference/permissions/) — permission model and safe outputs.
13. [Develop agentic workflows in GitHub Actions](https://docs.github.com/en/actions/tutorials/develop-agentic-workflows-in-github-actions) — GitHub's tutorial.
14. [GitHub Actions security](https://docs.github.com/en/actions/how-tos/secure-your-work) — securing workflows and their dependencies.
15. [GitHub Copilot coding agent](https://docs.github.com/en/copilot/concepts/agents/coding-agent/about-coding-agent) — GitHub-hosted coding-agent capabilities and setup.

### Anthropic / Claude Code

16. [Claude Code: Create custom subagents](https://code.claude.com/docs/en/sub-agents) — specialist agent definitions, tools, and scope.
17. [Claude Code: Orchestrate teams of sessions](https://code.claude.com/docs/en/agent-teams) — parallel agent teams, task assignment, communication, and quality gates.

### Frameworks and protocols

18. [LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview) — stateful orchestration, persistence, and human-in-the-loop capabilities.
19. [LangGraph multi-agent concepts](https://docs.langchain.com/oss/python/langgraph/concepts/multi_agent) — shared state and multi-agent graph design.
20. [Model Context Protocol specification](https://modelcontextprotocol.io/specification/2026-07-28) — protocol specification; confirm client/server version compatibility.
21. [MCP 2026-07-28 release notes](https://blog.modelcontextprotocol.io/posts/2026-07-28/) — summary of protocol changes and authorization hardening.
22. [MCP TypeScript SDK](https://ts.sdk.modelcontextprotocol.io/) — TypeScript SDK documentation and version information.

### Engineering quality, security, and operations

23. [Git worktree documentation](https://git-scm.com/docs/git-worktree) — managing multiple working trees in one repository.
24. [Playwright CI documentation](https://playwright.dev/docs/ci) — running end-to-end tests in continuous integration.
25. [NestJS testing documentation](https://docs.nestjs.com/fundamentals/testing) — unit and end-to-end testing for Nest applications.
26. [SonarQube quality gates](https://docs.sonarsource.com/sonarqube-server/2026.1/quality-standards-administration/managing-quality-gates/introduction-to-quality-gates) — quality policies and pass/fail gates.
27. [OpenTelemetry concepts](https://opentelemetry.io/docs/concepts/) — instrumentation and telemetry concepts.
28. [OWASP GenAI Security Project](https://genai.owasp.org/) — security risks and guidance for generative AI applications.

---

## 21. Notes on credibility and maintenance

- This document is a synthesis and practical recommendation, not a formal standard or a claim that all vendors implement identical agent features.
- The reference links prioritize primary documentation and recognized standards/security organizations. Product-specific claims should be checked against the linked vendor documentation.
- Some features, product names, SDKs, and plan requirements can change. Verify availability, pricing, model support, and deployment requirements before implementation.
- The MCP specification evolves; check the specification version negotiated by the actual client and server rather than relying only on the version named in this document.
- Agentic workflow platforms may provide sandboxing and constrained outputs, but the exact security guarantees depend on configuration, runner type, permissions, network settings, and custom jobs.
- Review this guide at least quarterly or whenever the team's coding agents, orchestration framework, or security model changes.

**End of document.**
