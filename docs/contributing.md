# Contributor Notes

FailBench should stay sharp, inspectable, and failure-first.

## What Makes A Good Contribution

- a clearer failure analysis workflow
- a stronger task with obvious debugging value
- better adapter ergonomics without provider lock-in
- improved report readability or artifact clarity
- tighter tests around validation, labeling, clustering, or reporting

## Good First Contributions

- add a realistic case with provenance
- improve one taxonomy rule and extend its pytest coverage
- polish one report section or README explanation
- add one small adapter example or adapter-doc improvement

## What To Avoid

- generic observability features
- hosted-service assumptions
- benchmark-zoo sprawl
- broad provider-specific abstractions in core schemas
- UI-heavy additions that distract from artifacts and reports

## Working Style

1. Keep interfaces small and inspectable.
2. Prefer explicit artifact schemas over hidden magic.
3. Preserve the failure-first thesis in naming and scope.
4. Update tests when changing runner, scoring, mining, or report behavior.

## Run Locally

```bash
.venv/bin/python -m pytest
.venv/bin/python -m failbench.examples.demo
.venv/bin/python -m failbench.examples.langgraph_case_study
```

If you have the `codex` CLI installed and authenticated locally, you can also run:

```bash
.venv/bin/python -m failbench.examples.codex_case_study
```

## Useful References

- [`README.md`](../README.md)
- [`docs/adapters.md`](adapters.md)
- [`docs/langgraph-case-study.md`](langgraph-case-study.md)
- [`docs/realistic-cases.md`](realistic-cases.md)
