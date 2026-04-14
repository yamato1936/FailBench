from __future__ import annotations

from pathlib import Path

from failbench.runner import ExperimentRunner


def test_html_report_contains_run_name(tmp_path, langgraph_agents, realistic_tasks) -> None:
    runner = ExperimentRunner(base_output_dir=tmp_path, resume=False)
    summary = runner.run([langgraph_agents[1]], realistic_tasks[:5], experiment_name="report-smoke")
    html = Path(summary.comparison_report_path).read_text(encoding="utf-8")
    assert "langgraph-fixed" in html
    assert "FailBench shows how agents fail" in html

