---
name: hawkins
description: Route engineering work, list HAWKINS agents, or request a specific role.
---

# HAWKINS

Use the request after the skill mention, or the current task if the mention stands alone. If there is no current task, ask for one.

For `list agents`, return this lineup without starting work:

- `hopper` — lead and integration
- `dustin` — backend and architecture
- `max` — frontend and accessibility
- `nancy` — QA and debugging
- `robin` — documentation
- `mike` — product requirements
- `eleven` — security and privacy
- `steve` — CI and release

For `:<role>` or `use <role>`, use the named role for the task. Ask for clarification if the role ID is unknown. Otherwise choose the smallest set of roles that fits the task. When the host and project allow delegation, use the available agents. Apply the requested role's focus directly if its agent is unavailable. Follow the project's instructions and the user's scope.
