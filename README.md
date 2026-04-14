# FailBench

FailBench is a failure-first evaluation framework for teams debugging tool-using agents.

Point it at an agent and a task suite, and FailBench produces failure clusters, representative traces, harder follow-up tasks, inspectable JSON artifacts, and an HTML report.

Most eval tools tell you whether an agent passed. FailBench is built to show how it failed, which failure modes dominate, and what to test next.

## Who It Is For

FailBench is for engineers and researchers working on:

- tool-calling chat agents
- browser and computer-use agents
- search and research agents

If your team is trying to understand why an agent is brittle, overconfident, loop-prone, or hard to improve, that is the core use case.

## What You Get

- failure clusters instead of a single aggregate score
- representative traces to inspect first
- harder follow-up tasks derived from discovered failures
- inspectable JSON and JSONL artifacts for each run
- an opinionated HTML report for debugging and sharing

## 60-Second Quickstart

From the repository root:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/python -m failbench.examples.demo
```

That is the fastest way to see the product. It runs the controlled baseline example and writes:

- per-agent episodes and metrics under `artifacts/demo/`
- a report at [`artifacts/demo/report.html`](artifacts/demo/report.html)
- representative failure clusters and hard-case proposals

The synthetic demo is the quickest path to understand the output shape. The LangGraph case study below is the proof that the same workflow works with a real OSS agent framework.

## How FailBench Differs

| Capability | Typical pass/fail eval tools | Typical observability tools | FailBench |
| --- | --- | --- | --- |
| Primary output | scorecards and pass rates | traces and session inspection | failure map with clusters, examples, and next tests |
| Pass/fail focus | yes | sometimes | not the center |
| Failure clustering | rare | rare | first-class |
| Hard-case generation | rare | no | first-class |
| Inspectable artifacts | sometimes | trace-heavy | JSON artifacts plus HTML report |

## Proof: Real Adapter Case Study

FailBench ships one validated external-framework adapter today:

- `LangGraph`
  Runnable via `.venv/bin/python -m failbench.examples.langgraph_case_study`
  Adapter implementation: [`failbench/agents/langgraph_adapter.py`](failbench/agents/langgraph_adapter.py)
  Real run artifacts: [`artifacts/langgraph-case-study/`](artifacts/langgraph-case-study/)

If you want the real adapter case study rather than the controlled demo:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python -m failbench.examples.langgraph_case_study
```

This run executes a real compiled LangGraph over the realistic case suite, writes committed artifacts to [`artifacts/langgraph-case-study/`](artifacts/langgraph-case-study/), and generates an HTML report at [`artifacts/langgraph-case-study/report.html`](artifacts/langgraph-case-study/report.html).

Observed in the committed baseline run:

- `FALSE_CONFIDENCE`
- `MISSING_INFORMATION_HANDLING`
- `TOOL_ARGUMENT_ERROR`
- `LOOPING_OR_STALL`
- `FORMAT_NONCOMPLIANCE`

Measured improvement from the committed rerun:

| Metric | Baseline | Fixed |
| --- | ---: | ---: |
| Success rate | 12.5% | 100.0% |
| False-confidence rate | 50.0% | 0.0% |
| Loop rate | 12.5% | 0.0% |
| Recoverability rate | 0.0% | 100.0% |

This case study is proof that FailBench works on a real OSS agent framework. It is not the only entrypoint.

More detail:

- case study note: [`docs/langgraph-case-study.md`](docs/langgraph-case-study.md)
- observed failures note: [`artifacts/langgraph-case-study/observed-failures.md`](artifacts/langgraph-case-study/observed-failures.md)
- summary artifact: [`artifacts/langgraph-case-study/summary.json`](artifacts/langgraph-case-study/summary.json)

## Failure Map Figure

![FailBench LangGraph case study](docs/assets/langgraph-case-study.svg)

Start with the orange bars: the baseline still loops and overcommits under uncertainty, while the fixed agent removes both patterns entirely.
Then compare the green bars: the rerun is not just more accurate, it is more stable because the missing-information and confirmation failures were addressed directly.
The recovered traces in the HTML report matter too: the fixed agent still hits tool errors, but it turns them into successful episodes instead of failed clusters.

## Build Your Own Adapter

FailBench keeps the adapter contract intentionally small. An adapter only needs to expose:

- `metadata() -> AgentInfo`
- `run(task) -> Episode`

Minimal example:

```python
from failbench.agents.base import AgentAdapter
from failbench.runner import ExperimentRunner
from failbench.schemas import AgentInfo, Episode, Task


class MyAgent(AgentAdapter):
    def metadata(self) -> AgentInfo:
        ...

    def run(self, task: Task) -> Episode:
        ...


runner = ExperimentRunner(base_output_dir="artifacts", resume=False)
summary = runner.run([MyAgent()], tasks, experiment_name="my-agent")
print(summary.comparison_report_path)
```

See [`docs/adapters.md`](docs/adapters.md) for the adapter guide and [`failbench/agents/langgraph_adapter.py`](failbench/agents/langgraph_adapter.py) for the validated LangGraph example.

## Task Suites

FailBench ships two intentionally different task collections:

- `synthetic_core`
  Controlled cases for deterministic baseline coverage and regression checks.
- `realistic_cases`
  Cases derived from public failure patterns or realistic reconstructions, each with explicit provenance notes.

The synthetic demo remains in the repo on purpose, but it is now clearly positioned as a controlled baseline example rather than the public centerpiece.

## What The Report Answers

- Which failure modes are most frequent?
- Which failures dominate cost, latency, or risk?
- Which representative trajectories should be inspected first?
- Which failures are actually the same underlying pattern?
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

FailBench v0.1 is intentionally narrow. It focuses on failure-first evaluation for tool-using agents, not generic observability, not leaderboard infrastructure, and not a hosted platform.
