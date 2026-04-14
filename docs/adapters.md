# Adapter Guide

FailBench uses a deliberately small adapter interface:

```python
from failbench.agents.base import AgentAdapter
from failbench.schemas import AgentInfo, Episode, Task


class MyAgent(AgentAdapter):
    def metadata(self) -> AgentInfo:
        ...

    def run(self, task: Task) -> Episode:
        ...
```

The runner enriches the returned episode with:

- validation results
- failure labels
- severity
- run IDs

That lets adapters focus on normalized execution capture.

## Validated Adapter In This Repo

FailBench currently ships one validated external-framework adapter:

- `LangGraph`
  Implementation: `failbench/agents/langgraph_adapter.py`
  Example command: `.venv/bin/python -m failbench.examples.langgraph_case_study`
  Artifacts: `artifacts/langgraph-case-study/`

This adapter executes a real compiled LangGraph over the realistic case suite and is the source of the README case study.

## Minimum Expectations For `run(task)`

Return an `Episode` containing:

- `steps`
- `final_answer`
- `status`
- `latency_ms`
- `cost_usd` when available

If your agent can expose richer trace details, include:

- tool names
- tool arguments
- tool results
- raw logs
- token usage

## Minimal End-To-End Example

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

## Normalization Advice

- Keep tool payloads concise and structured.
- Summarize trace steps in human-readable language.
- Put provider-specific or verbose blobs in `raw_logs`.
- Avoid storing hidden mutable state that cannot be reconstructed from the artifact.
