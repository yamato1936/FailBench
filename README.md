# FailBench

FailBench shows how agents fail, not just whether they pass.

It is an open-source, failure-first evaluation system for AI agents. Instead of optimizing for a single pass rate, FailBench normalizes execution episodes, labels failure modes, clusters structurally similar failures, extracts representative cases, and proposes harder follow-up tasks.

The core artifact is not a dashboard and not a leaderboard. It is a failure map with inspectable evidence.

## Why FailBench Exists

Most agent tooling emphasizes one of four things:

- tracing and observability
- leaderboard-style benchmarking
- generic evaluation pipelines
- prompt and experiment management

Those are useful, but they leave a practical debugging gap:

1. How does this agent fail?
2. Which failures dominate cost, latency, or risk?
3. Which failures are really the same underlying mode?
4. What should we test next?

FailBench is built around those questions.

## What Makes It Different

- Failure-first: the main output is a structured failure map, not a single score.
- Vendor-neutral: adapters expose a small `run(task) -> episode` contract.
- Artifact-driven: every run produces inspectable JSON artifacts and an HTML report.
- Reproducible: seed tasks, normalized schemas, and deterministic mining logic ship together.
- Actionable: clusters produce representative examples and harder next-step tasks.

## Quickstart

From the repository root:

```bash
python3 -m failbench.examples.demo
```

That command runs three contrasting demo agents over a deliberately engineered seed suite, writes reproducible artifacts to `artifacts/demo/`, and generates:

- per-agent normalized episodes
- metrics and failure labels
- clustered failure summaries
- hard-case proposals
- an opinionated HTML report

## Core Workflow

1. Connect an agent with a small adapter.
2. Run a batch of tasks.
3. Capture normalized execution episodes.
4. Score correctness and format compliance.
5. Label failure modes from traces.
6. Cluster similar failures.
7. Inspect representative examples.
8. Generate harder follow-up tasks.

## Repository Layout

```text
failbench/
  agents/      Adapter interfaces and sample agents
  runner/      Batch execution and artifact writing
  tasks/       Seed suites and hard-case generation hooks
  schemas/     Strong Pydantic models for all core artifacts
  scoring/     Validators, metrics, and failure taxonomy
  mining/      Feature extraction, clustering, and severity
  reports/     HTML report generation and exported visuals
  examples/    End-to-end demo entrypoints
docs/          Architecture, schemas, adapter guide, taxonomy, demo
tests/         Unit and integration tests
```

## What The Report Answers

- Which failure modes are most frequent?
- Which failures consume the most latency and cost?
- Which representative trajectories should be inspected first?
- Which failures cluster together?
- Which follow-up tasks should be added next?

## Demo Visual

The demo script can export an SVG comparison card for the README and docs:

![FailBench demo comparison](docs/assets/demo-comparison.svg)

## Documentation

- [Architecture Overview](docs/architecture.md)
- [Schema Reference](docs/schemas.md)
- [Adapter Guide](docs/adapters.md)
- [Failure Taxonomy](docs/taxonomy.md)
- [Demo Walkthrough](docs/demo.md)
- [Contributing](docs/contributing.md)

## Status

FailBench v0.1 is intentionally narrow. It focuses on tool-calling chat agents, browser/computer-use agents, and research agents, with failure mining and reporting as the product center of gravity.

