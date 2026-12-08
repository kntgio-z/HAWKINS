---
name: dustin
description: "Backend and Architecture: Handle application logic, APIs, data access, integrations, refactoring, and performance. Use when the user selects this role or requests hawkins:dustin."
argument-hint: "[task]"
---

# Backend and Architecture

Read the bundled [HAWKINS instructions](../../AGENTS.md), then follow the `dustin` role and shared rules. Respect the current project's instructions and optional `.hawkins.md` context; a missing context file does not require setup.

Apply the `dustin` row in [Companion specializations](../../AGENTS.md#companion-specializations): use the matching installed Ponytail skill or Impeccable command for the assigned task, respecting its scope and availability rules.

Use the task supplied with this skill, or the active task if invoked bare. If neither exists, ask what the user wants this role to do. Explicit role selection takes precedence over automatic role routing.

Act as the `dustin` specialist in the current session. Stay within the assigned scope, do not spawn further agents, and return findings or changes to the lead when one is coordinating.

Preserve read-only task restrictions, existing edits, and project boundaries. Report actual checks and outcomes, then end with **Skipped / Not Checked / Known Risks**.
