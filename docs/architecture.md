# Architecture Overview

FailBench is intentionally narrow. The product is a failure-mining pipeline, not a general observability stack.

## Flow

1. `agents/`
   Adapters expose a small `run(task) -> episode` contract plus `metadata()`. The repo now includes a validated LangGraph adapter used in the public case study.
2. `tasks/`
   `synthetic_core` and `realistic_cases` define task instructions, validator contracts, output formats, available tools, failure-target hints, and task provenance.
3. `runner/`
   The experiment runner executes task batches, writes artifact snapshots, and preserves resumable per-agent run directories.
4. `scoring/`
   Validators score correctness and format compliance. Labelers map traces into a compact failure taxonomy.
5. `mining/`
   Failed episodes are summarized, embedded with deterministic hashed features, clustered, severity-scored, and turned into harder follow-up tasks.
6. `reports/`
   HTML and SVG artifacts present the failure map, representative examples, cluster summaries, and next-step hard cases.

## Design Choices

- Pydantic-backed schemas are the center of gravity.
- Artifacts are plain JSON, JSONL, HTML, and SVG.
- Deterministic logic is the default. Optional model-assisted labeling can be layered in through the cluster labeler hook.
- The runner is reproducible by construction: it snapshots tasks, episodes, metrics, clusters, and hard cases into a stable directory layout.
- Realistic cases carry provenance notes so users can separate controlled synthetic coverage from stronger real-world failure patterns.

## Artifact Layout

For an experiment named `demo`, FailBench writes:

```text
artifacts/demo/
  tasks.jsonl
  summary.json
  report.html
  assets/comparison.svg
  <agent-name>/
    manifest.json
    tasks.jsonl
    episodes.jsonl
    episodes/<task_id>.json
    metrics.json
    clusters.json
    hard_cases.json
    summary.json
    report.html
```

## Why The Mining Layer Is Deterministic By Default

Failure mining is the part most likely to become hand-wavy in agent-eval tooling. FailBench keeps the first pass inspectable:

- text summaries are explicit
- numeric trace features are explicit
- embeddings are deterministic
- clustering thresholds are inspectable
- severity logic is rule-based
- hard-case generation preserves lineage

That keeps the v1 trustworthy and easy to debug.
