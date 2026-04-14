from __future__ import annotations

from pathlib import Path

from failbench.runner import ExperimentRunner


def test_runner_writes_artifacts(tmp_path, demo_agents, synthetic_tasks) -> None:
    runner = ExperimentRunner(base_output_dir=tmp_path, resume=False)
    summary = runner.run([demo_agents[0]], synthetic_tasks[:3], experiment_name="smoke")
    root = Path(summary.artifact_root)
    assert (root / "report.html").exists()
    assert (root / "summary.json").exists()
    agent_root = root / "naive-baseline"
    assert (agent_root / "episodes.jsonl").exists()
    assert (agent_root / "metrics.json").exists()
    assert summary.run_summaries[0].task_count == 3


def test_langgraph_runner_generates_report(tmp_path, langgraph_agents, realistic_tasks) -> None:
    runner = ExperimentRunner(base_output_dir=tmp_path, resume=False)
    summary = runner.run(langgraph_agents, realistic_tasks[:4], experiment_name="langgraph-smoke")
    assert Path(summary.comparison_report_path).exists()
    assert len(summary.run_summaries) == 2

