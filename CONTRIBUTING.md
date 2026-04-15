# Contributing to FailBench

Thanks for helping improve FailBench.

FailBench is intentionally narrow: failure-first evaluation for AI agents. Good contributions usually make the failure analysis sharper, the artifacts clearer, or the adapter path easier to use.

## Good First Contributions

- add a realistic-case task with a clear provenance note
- improve one failure-label rule and add precision, false-positive, or false-negative tests
- tighten README or report wording without diluting the failure-first thesis
- improve one adapter example or extension guide
- add small artifact or report usability improvements that preserve the current scope

## Before You Open a PR

- keep the project failure-first
- prefer small, explicit interfaces over new abstraction layers
- keep outputs inspectable and machine-readable
- avoid turning FailBench into a generic observability or benchmark platform
- add or update pytest coverage for behavior changes

## Local Checks

```bash
.venv/bin/python -m pytest
.venv/bin/python -m failbench.examples.demo
.venv/bin/python -m failbench.examples.langgraph_case_study
```

## Optional Real Adapter Validation

If you have the `codex` CLI installed and authenticated locally:

```bash
.venv/bin/python -m failbench.examples.codex_case_study
```

## Deeper Contributor Docs

For a little more detail, see:

- [`docs/contributing.md`](docs/contributing.md)
- [`docs/adapters.md`](docs/adapters.md)
- [`docs/taxonomy.md`](docs/taxonomy.md)

## Maintainer Note

Suggested GitHub repository description:

`Failure-first evals for AI agents: cluster failures, inspect representative traces, and generate harder follow-up tasks.`

Suggested GitHub topics:

- `ai-agents`
- `llm-evals`
- `evaluation`
- `reliability`
- `benchmarking`
- `langgraph`
- `observability`
