# Contributing

FailBench is intentionally scoped. Contributions should protect the failure-first thesis.

## Good Contributions

- new seed tasks that expose a concrete failure family
- cleaner adapter integrations that preserve the small core contract
- stronger validators and trace normalization
- better deterministic failure labeling
- report clarity improvements
- tests that harden artifact reproducibility

## Changes To Avoid Without Prior Discussion

- turning FailBench into a generic observability product
- adding hosted-service assumptions
- broad provider-specific abstractions in the core schemas
- large frontend surfaces that distract from artifacts and reports
- benchmark-zoo expansion without a sharper failure-analysis use case

## Development Workflow

1. Keep interfaces inspectable.
2. Prefer small schema additions over abstraction sprawl.
3. Add or update tests for any behavior change in the runner, scoring, mining, or reporting path.
4. Preserve reproducibility of generated artifacts.

## Test Locally

```bash
.venv/bin/python -m pytest
.venv/bin/python -m failbench.examples.langgraph_case_study
.venv/bin/python -m failbench.examples.demo
```
