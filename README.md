# FailBench

FailBench shows how agents fail, not just whether they pass.

It is an open-source, failure-first evaluation system for AI agents. Instead of stopping at pass/fail, FailBench normalizes execution episodes, labels failure modes, clusters structurally similar failures, extracts representative cases, and proposes harder follow-up tasks.

The core artifact is not a dashboard and not a leaderboard. It is a failure map with inspectable evidence.

## Why Pass/Fail Is Not Enough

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

## What Makes FailBench Different

- Failure-first: the main output is a structured failure map, not a single score.
- Vendor-neutral: adapters expose a small `run(task) -> episode` contract.
- Artifact-driven: every run produces inspectable JSON artifacts and an HTML report.
- Reproducible: seed tasks, normalized schemas, and deterministic mining logic ship together.
- Actionable: clusters produce representative examples and harder next-step tasks.

## Quickstart

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python -m failbench.examples.langgraph_case_study
```

That command runs the validated LangGraph adapter over the realistic case suite and writes committed artifacts to `artifacts/langgraph-case-study/`, including:

- normalized episodes
- metrics and failure labels
- failure clusters
- hard-case proposals
- an HTML report at [artifacts/langgraph-case-study/report.html](/home/toshi/FailBench/artifacts/langgraph-case-study/report.html)

## Validated Real Adapter

FailBench ships one validated external-framework adapter today:

- `LangGraph`
  Runnable via `.venv/bin/python -m failbench.examples.langgraph_case_study`
  Adapter implementation: [failbench/agents/langgraph_adapter.py](/home/toshi/FailBench/failbench/agents/langgraph_adapter.py)
  Real run artifacts: [artifacts/langgraph-case-study](/home/toshi/FailBench/artifacts/langgraph-case-study)

Observed in the committed baseline run: `FALSE_CONFIDENCE`, `MISSING_INFORMATION_HANDLING`, `TOOL_ARGUMENT_ERROR`, `LOOPING_OR_STALL`, and `FORMAT_NONCOMPLIANCE`.
In the rerun, the fixed LangGraph agent cleared all failing clusters while still exposing recoverable tool-error traces on stale-selector and exact-match lookup cases.

## README Case Study

The repository includes a real LangGraph case study with a baseline agent, a concrete fix pass, and a rerun.

Artifacts:

- comparison report: [artifacts/langgraph-case-study/report.html](/home/toshi/FailBench/artifacts/langgraph-case-study/report.html)
- metrics summary: [artifacts/langgraph-case-study/summary.json](/home/toshi/FailBench/artifacts/langgraph-case-study/summary.json)
- case study note: [docs/langgraph-case-study.md](/home/toshi/FailBench/docs/langgraph-case-study.md)

Measured improvement from the committed run:

| Metric | Baseline | Fixed |
| --- | ---: | ---: |
| Success rate | 12.5% | 100.0% |
| False-confidence rate | 50.0% | 0.0% |
| Loop rate | 12.5% | 0.0% |
| Recoverability rate | 0.0% | 100.0% |

The fix was not “make the model bigger.” It was a concrete behavior change in the LangGraph agent:

- require confirmation signals before treating browser actions as complete
- abstain on missing evidence instead of guessing
- recover from stale selectors and exact-match misses explicitly
- refine noisy first-pass searches instead of stopping early
- skip unnecessary tool calls on already-resolved JSON tasks

## Failure Map Figure

![FailBench LangGraph case study](docs/assets/langgraph-case-study.svg)

Start with the orange bars: the baseline still loops and overcommits under uncertainty, while the fixed agent removes both patterns entirely.
Then compare the success bars: the rerun is not just more accurate, it is more stable because the missing-information and confirmation failures were addressed directly.
The recovered-path traces in the HTML report matter too: the fixed agent still hits tool errors, but it turns them into successful episodes instead of failed clusters.

## Minimal Adapter Example

```python
from failbench.agents.langgraph_adapter import build_langgraph_case_study_agents
from failbench.runner import ExperimentRunner
from failbench.tasks import load_realistic_cases_suite

runner = ExperimentRunner(base_output_dir="artifacts", resume=False)
summary = runner.run(
    agents=build_langgraph_case_study_agents(),
    tasks=load_realistic_cases_suite(),
    experiment_name="langgraph-case-study",
)
print(summary.comparison_report_path)
```

## Task Suites

FailBench ships two intentionally different task collections:

- `synthetic_core`
  Controlled baseline cases engineered to cover core failure families.
- `realistic_cases`
  Cases derived from public failure patterns or realistic reconstructions, each with explicit provenance notes in the task schema and reports.

## Controlled Synthetic Baselines

The original synthetic demo remains in the repo as a controlled baseline harness. It is useful for deterministic regression checks and taxonomy coverage, but it is no longer the README centerpiece.

Run it with:

```bash
.venv/bin/python -m failbench.examples.demo
```

Artifacts land in [artifacts/demo](/home/toshi/FailBench/artifacts/demo).

## Repository Layout

```text
failbench/
  agents/      Adapter interfaces and sample adapters
  runner/      Batch execution and artifact writing
  tasks/       synthetic_core and realistic_cases suites
  schemas/     Strong Pydantic models for durable artifacts
  scoring/     Validators, metrics, and failure taxonomy
  mining/      Feature extraction, clustering, and severity
  reports/     HTML report generation and exported visuals
  examples/    End-to-end demo entrypoints
docs/          Architecture, schemas, adapters, taxonomy, case study
tests/         Pytest suite
```

## What The Report Answers

- Which failure modes are most frequent?
- Which failures consume the most latency and cost?
- Which representative trajectories should be inspected first?
- Which failures cluster together?
- Which follow-up tasks should be added next?

## Documentation

- [Architecture Overview](docs/architecture.md)
- [Schema Reference](docs/schemas.md)
- [Adapter Guide](docs/adapters.md)
- [Failure Taxonomy](docs/taxonomy.md)
- [LangGraph Case Study](docs/langgraph-case-study.md)
- [Controlled Synthetic Demo](docs/demo.md)
- [Contributing](docs/contributing.md)

## Status

FailBench v0.1 is intentionally narrow. It focuses on tool-calling chat agents, browser/computer-use agents, and research agents, with failure mining and reporting as the product center of gravity.
