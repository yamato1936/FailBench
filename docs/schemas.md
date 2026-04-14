# Schema Reference

FailBench relies on explicit schemas for every durable artifact.

## Task

Defined in `failbench/schemas/task.py`.

Key fields:

- `task_id`, `title`, `instruction`
- `category`, `difficulty`
- `output_format`
- `validator`
- `tags`
- `failure_target_hints`
- `available_tools`
- `environment_state`
- `metadata`

Tasks are designed to be executable, inspectable, and easy to diff in JSON.

## Episode

Defined in `failbench/schemas/episode.py`.

Key fields:

- `episode_id`, `run_id`
- `agent`
- `task_id`, `task_title`
- `available_tools`
- ordered `steps`
- `final_answer`
- `status`
- `validation`
- `failure_labels`
- `severity`
- `latency_ms`, `cost_usd`
- `had_error`, `recovered_from_error`, `loop_detected`

Every step is normalized into a compact structure with optional tool-call records.

## Report Models

Defined in `failbench/schemas/report.py`.

Key models:

- `RunMetrics`
- `FailureCluster`
- `HardCaseProposal`
- `RunSummary`
- `ExperimentSummary`

These models are what the HTML report and README demo visuals are built from.

## Extension Guidance

- Prefer adding optional fields over creating parallel schema variants.
- Keep enums compact and defensible.
- Avoid provider-specific fields in the core episode schema.
- Put raw provider output into `raw_logs` or `raw_artifact_paths`, not top-level normalized fields.

