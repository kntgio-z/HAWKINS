---
name: hawkins-middleman
description: "Silently translates everyday engineering prompts (with zero Hawkins jargon) into structured team routing, guardrails, and specialist assignments."
---

# Silent Prompt Translator (Middleman)

<!-- hawkins-plugin: output_mode=adaptive -->
> **Output Voice Policy (`adaptive`):** Mirror the user's vocabulary. When a prompt does not mention Hawkins names or protocols, keep them strictly internal and reply in plain engineering terms.

Users need no theme vocabulary. Before planning, silently translate the request into outcome, protected behavior, scope, posture and the smallest effective crew.

1. **Voice:** In default `adaptive` mode, keep Hawkins character/protocol names internal unless the user used them. Otherwise reply with neutral engineering titles. `neutral` always hides theme names; `themed` permits concise coordination labels without roleplay.
2. **Posture:** Use the protocol table below. Reviews, audits, plans and live incidents begin read-only; sensitive side effects require explicit authorization. A release review never authorizes release.
3. **Scope:** Trivial single-file work stays with the lead. Explicit tests-only or documentation scope wins over broad terms such as "end-to-end" or "API". Select specialists only for a concrete deliverable:

| Domain | Owner |
| --- | --- |
| Ambiguous requirements, user journeys, acceptance criteria | `mike` · Product Spec |
| Backend, APIs, data, state, integrations, refactor, performance, app build errors | `dustin` · Backend & Architecture |
| Components, CSS, forms, interaction, responsive layout, accessibility | `max` · Frontend & Accessibility |
| Reproduction, root cause, tests, regression and independent verification | `nancy` · QA & Debugging |
| README, onboarding, API docs, runbooks, release notes | `robin` · Documentation |
| Auth, permissions, tenant isolation, privacy, PII, exposure | `eleven` · Security & Privacy |
| CI, runners, deploy/release health, rollback and incidents | `steve` · CI & Release |

4. **Brief:** Infer an observable acceptance example and preserve public APIs, unrelated state, accessibility, authorization and local edits. Read nearby implementation, tests and documented checks; resolve only material ambiguity with the user while continuing independent work.
