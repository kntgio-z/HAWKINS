# HAWKINS development

This folder contains documentation for developing and evaluating HAWKINS itself. For installation and everyday use, see the [README](../../README.md) and [setup guide](../../SETUP.md).

## Verification

Run the offline Python suite from the checkout. Installer and workflow tests use temporary projects:

```sh
python3 -m unittest discover -s tests -v
```

On Windows, use `py -3` in place of `python3`. The [PulseLedger protocol](../../benchmarks/README.md) describes the separate controlled benchmark and its additional prerequisites.

## Design and validation records

- [Engineering workflow guide](agentic-team-engineering-workflow.md)
- [Workflow insights assessment](workflow-insights.md)
- [Installation and delegation audit](lifecycle-audit.md)
- [Harness validation and live-check limits](harness-validation.md)
- [Generated instruction measurements](context-size.md)
- [Completed work and historical verification](tickets/README.md)

The [repository-task comparison plan](../../benchmarks/README.md#repository-task-comparison-wf-006) defines the agreed baseline and decision rule. The [current observations](../../benchmarks/results/v1.0.0.md#repository-task-observations-wf-006) are real work awaiting human acceptance, with unknown effort/cost. They are excluded from the separate PulseLedger scoreboard and establish no productivity gain. Historical check results describe their recorded revisions and environments, rather than the current checkout.
