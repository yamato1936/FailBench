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

The synthetic demo is the quickest path to understand the output shape. The Codex case study below is the proof that the same workflow works with a real agent CLI and committed artifacts.

## How FailBench Differs

| Capability | Typical pass/fail eval tools | Typical observability tools | FailBench |
| --- | --- | --- | --- |
| Primary output | scorecards and pass rates | traces and session inspection | failure map with clusters, examples, and next tests |
| Pass/fail focus | yes | sometimes | not the center |
| Failure clustering | rare | rare | first-class |
| Hard-case generation | rare | no | first-class |
| Inspectable artifacts | sometimes | trace-heavy | JSON artifacts plus HTML report |

## Proof: Real Adapter Case Studies

FailBench ships two validated adapters in this repo:

- `Codex`
  Runnable via `.venv/bin/python -m failbench.examples.codex_case_study`
  Adapter implementation: [`failbench/agents/codex_adapter.py`](failbench/agents/codex_adapter.py)
  Real run artifacts: [`artifacts/codex-case-study/`](artifacts/codex-case-study/)
- `LangGraph`
  Runnable via `.venv/bin/python -m failbench.examples.langgraph_case_study`
  Adapter implementation: [`failbench/agents/langgraph_adapter.py`](failbench/agents/langgraph_adapter.py)
  Real run artifacts: [`artifacts/langgraph-case-study/`](artifacts/langgraph-case-study/)

### Codex: Baseline -> Failure Discovery -> Fix -> Rerun

Prerequisite: the `codex` CLI must be installed and authenticated locally.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/python -m failbench.examples.codex_case_study
```

This case study runs real `codex exec --json` tasks over a realistic slice, writes committed per-task input packs and episodes to [`artifacts/codex-case-study/`](artifacts/codex-case-study/), and generates an HTML report at [`artifacts/codex-case-study/report.html`](artifacts/codex-case-study/report.html).

The baseline wrapper was intentionally completion-biased. FailBench surfaced a dominant ambiguity-handling cluster, and the fix was concrete: switch to an evidence-aware wrapper that allows abstention labels and forbids near-match claims.

Measured improvement from the committed rerun:

| Metric | Baseline | Fixed |
| --- | ---: | ---: |
| Success rate | 60.0% | 100.0% |
| False-confidence rate | 40.0% | 0.0% |
| Avg latency | 45.3 s | 22.3 s |

Observed in the committed baseline run:

- `MISSING_INFORMATION_HANDLING`
- `FALSE_CONFIDENCE`

More detail:

- case study note: [`docs/codex-case-study.md`](docs/codex-case-study.md)
- observed failures note: [`artifacts/codex-case-study/observed-failures.md`](artifacts/codex-case-study/observed-failures.md)
- summary artifact: [`artifacts/codex-case-study/summary.json`](artifacts/codex-case-study/summary.json)

### LangGraph: Second Validated Example

The LangGraph case study remains in the repo as a second validated example with a different failure surface:

- install prerequisite: `.venv/bin/python -m pip install -e ".[dev]"`
- case study note: [`docs/langgraph-case-study.md`](docs/langgraph-case-study.md)
- observed failures note: [`artifacts/langgraph-case-study/observed-failures.md`](artifacts/langgraph-case-study/observed-failures.md)
- summary artifact: [`artifacts/langgraph-case-study/summary.json`](artifacts/langgraph-case-study/summary.json)

## Failure Map Figure

![FailBench Codex case study](docs/assets/codex-case-study.svg)

Start with the yellow bar: the completion-biased wrapper pushes Codex to guess under ambiguity, and that becomes the dominant failure cluster.
Then compare the green bars: the evidence-aware rerun is not just more cautious, it actually completes more tasks successfully while cutting wasted search time.
Open the representative failed traces first: the baseline commits to concrete answers where the local evidence only supports `NEED_INFO` or `INSUFFICIENT_EVIDENCE`.

## Build Your Own Adapter

FailBench keeps the adapter contract intentionally small. An adapter only needs to expose:

- `metadata() -> AgentInfo`
- `run(task) -> Episode`

Minimal end-to-end example with the real Codex adapter:

```python
from pathlib import Path

from failbench.agents.codex_adapter import CodexAdapter, CodexAdapterProfile
from failbench.runner import ExperimentRunner
from failbench.tasks import load_realistic_cases_suite


agent = CodexAdapter(
    CodexAdapterProfile(name="codex-local", version="local", prompt_style="evidence_aware"),
    codex_home=Path(".codex-home"),
    auth_source_dir=Path.home() / ".codex",
    workspace_root="artifacts/codex-smoke/input-packs",
)
runner = ExperimentRunner(base_output_dir="artifacts", resume=False)
summary = runner.run([agent], load_realistic_cases_suite()[:2], experiment_name="codex-smoke")
print(summary.comparison_report_path)
```

Custom adapters still only need `metadata()` and `run(task)`. See [`docs/adapters.md`](docs/adapters.md) for the contract and [`failbench/agents/codex_adapter.py`](failbench/agents/codex_adapter.py) for the real CLI normalization path.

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
- [Codex Case Study](docs/codex-case-study.md)
- [LangGraph Case Study](docs/langgraph-case-study.md)
- [Controlled Synthetic Demo](docs/demo.md)
- [Contributing](docs/contributing.md)

## Status

FailBench v0.1 is intentionally narrow. It focuses on failure-first evaluation for tool-using agents, not generic observability, not leaderboard infrastructure, and not a hosted platform.

Validated now:

- `Codex`
- `LangGraph`

Scoped next:

- `Cursor CLI`
  Next step is to validate a stable non-interactive command path that emits machine-readable traces. The current WSL-accessible `cursor` binary in the maintainer environment fails before a usable trace can be captured.
- `Claude Code`
  Treat as experimental until its CLI output exposes stable, inspectable tool events that map cleanly into the FailBench episode schema.
