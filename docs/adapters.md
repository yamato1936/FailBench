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

## Validated Adapters In This Repo

FailBench currently ships two validated adapters with committed real-run artifacts:

- `Codex`
  Implementation: `failbench/agents/codex_adapter.py`
  Example command: `.venv/bin/python -m failbench.examples.codex_case_study`
  Artifacts: `artifacts/codex-case-study/`
- `LangGraph`
  Implementation: `failbench/agents/langgraph_adapter.py`
  Example command: `.venv/bin/python -m failbench.examples.langgraph_case_study`
  Artifacts: `artifacts/langgraph-case-study/`

The Codex adapter normalizes real `codex exec --json` runs. The LangGraph adapter executes a real compiled LangGraph over the realistic case suite.
LangGraph requires the optional dependency path, for example `.venv/bin/python -m pip install -e ".[dev]"`.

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
summary = runner.run(
    agents=[agent],
    tasks=load_realistic_cases_suite()[:2],
    experiment_name="codex-smoke",
)
print(summary.comparison_report_path)
```

Prerequisite: the `codex` CLI must be installed and authenticated locally.

## Adapter Status

Validated:

- `Codex`
- `LangGraph`

Scoped next:

- `Cursor CLI`
  The next step is to verify a stable non-interactive execution path that emits machine-readable traces. In the current maintainer environment, the WSL-accessible `cursor` binary fails before a usable trace can be captured, so it is not yet validated.
- `Claude Code`
  Treat as experimental until its CLI exposes stable structured tool events that map cleanly into `EpisodeStep` and `ToolCallRecord`.

## Normalization Advice

- Keep tool payloads concise and structured.
- Summarize trace steps in human-readable language.
- Put provider-specific or verbose blobs in `raw_logs`.
- Avoid storing hidden mutable state that cannot be reconstructed from the artifact.
- For real CLIs, normalize only the stable parts of the event stream. Keep variable or provider-specific fields in `raw_logs` rather than overfitting the schema to one tool.
