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

The runner will enrich the returned episode with:

- validation results
- failure labels
- severity
- run IDs

That means adapters can focus on normalized execution capture.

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

## Example

```python
from datetime import datetime

from failbench.agents.base import AgentAdapter
from failbench.schemas import AgentInfo, Episode, EpisodeStep, StepKind, Task


class EchoAgent(AgentAdapter):
    def metadata(self) -> AgentInfo:
        return AgentInfo(name="echo", version="0.1", adapter_kind="custom")

    def run(self, task: Task) -> Episode:
        now = datetime.utcnow()
        return Episode(
            episode_id="pending",
            run_id="pending",
            agent=self.metadata(),
            task_id=task.task_id,
            task_title=task.title,
            steps=[EpisodeStep(index=0, kind=StepKind.FINAL, summary="Echoed task", content=task.instruction)],
            final_answer=task.instruction,
            latency_ms=10.0,
            started_at=now,
            finished_at=now,
        )
```

## Normalization Advice

- Keep tool payloads concise and structured.
- Summarize trace steps in human-readable language.
- Put provider-specific or verbose blobs in `raw_logs`.
- Avoid storing hidden mutable state that cannot be reconstructed from the artifact.
