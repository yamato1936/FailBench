"""Opinionated HTML report generation."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Mapping

from jinja2 import Environment, FileSystemLoader, select_autoescape

from failbench.schemas import Episode, ExperimentSummary, Task
from failbench.utils import ensure_dir


class HtmlReportGenerator:
    """Render the main analytical report for one or more runs."""

    def __init__(self, template_dir: str | Path | None = None):
        template_root = Path(template_dir) if template_dir else Path(__file__).parent / "templates"
        self.environment = Environment(
            loader=FileSystemLoader(str(template_root)),
            autoescape=select_autoescape(["html", "xml"]),
        )
        self.template = self.environment.get_template("report.html.j2")

    def render_experiment(
        self,
        experiment_summary: ExperimentSummary,
        episodes_by_run: Mapping[str, List[Episode]],
        tasks_by_id: Mapping[str, Task],
        output_path: Path,
        title: str,
    ) -> None:
        """Render the full report to disk."""

        context = {
            "title": title,
            "experiment": experiment_summary,
            "runs": [self._build_run_context(run_summary, episodes_by_run.get(run_summary.run_id, []), tasks_by_id) for run_summary in experiment_summary.run_summaries],
        }
        html = self.template.render(**context)
        ensure_dir(output_path.parent)
        output_path.write_text(html, encoding="utf-8")

    def _build_run_context(self, run_summary, episodes: List[Episode], tasks_by_id: Mapping[str, Task]) -> Dict[str, object]:
        failed = [episode for episode in episodes if episode.validation and not episode.validation.passed]
        failed_sorted = sorted(failed, key=lambda episode: episode.severity.overall_score if episode.severity else 0.0, reverse=True)
        recovered = [
            episode
            for episode in episodes
            if episode.had_error and episode.recovered_from_error and episode.validation and episode.validation.passed
        ]
        examples = []
        for episode in failed_sorted[:5]:
            task = tasks_by_id[episode.task_id]
            examples.append(
                {
                    "task_id": task.task_id,
                    "title": task.title,
                    "instruction": task.instruction,
                    "suite": task.suite.value,
                    "provenance_type": task.provenance_type.value,
                    "provenance_note": task.provenance_note,
                    "final_answer": episode.final_answer,
                    "labels": [label.category.value for label in episode.failure_labels],
                    "severity": episode.severity.overall_score if episode.severity else 0.0,
                    "validation_reasons": episode.validation.reasons if episode.validation else [],
                    "trace": [step.summary for step in episode.steps[:6]],
                }
            )
        recovered_examples = []
        for episode in recovered[:3]:
            task = tasks_by_id[episode.task_id]
            recovered_examples.append(
                {
                    "task_id": task.task_id,
                    "title": task.title,
                    "instruction": task.instruction,
                    "suite": task.suite.value,
                    "provenance_type": task.provenance_type.value,
                    "provenance_note": task.provenance_note,
                    "final_answer": episode.final_answer,
                    "trace": [step.summary for step in episode.steps[:6]],
                }
            )

        return {
            "summary": run_summary,
            "insight": _run_insight(run_summary),
            "metrics": [
                ("Success rate", _percent(run_summary.metrics.success_rate)),
                ("Format compliance", _percent(run_summary.metrics.format_compliance_rate)),
                ("Loop rate", _percent(run_summary.metrics.loop_rate)),
                ("Tool misuse", _percent(run_summary.metrics.tool_misuse_rate)),
                ("False confidence", _percent(run_summary.metrics.false_confidence_rate)),
                ("Recoverability", _percent(run_summary.metrics.recoverability_rate)),
                ("Avg latency", f"{run_summary.metrics.average_latency_ms:.1f} ms"),
                ("Avg cost", f"${run_summary.metrics.average_cost_usd:.5f}"),
                ("Failure concentration", _percent(run_summary.metrics.failure_concentration)),
            ],
            "failure_distribution": sorted(run_summary.metrics.failure_mode_distribution.items(), key=lambda item: (-item[1], item[0])),
            "clusters": run_summary.clusters,
            "hard_cases": run_summary.hard_cases,
            "examples": examples,
            "recovered_examples": recovered_examples,
        }


def _percent(value: float) -> str:
    return f"{value * 100:.1f}%"


def _run_insight(run_summary) -> str:
    distribution = run_summary.metrics.failure_mode_distribution
    if run_summary.metrics.recoverability_rate >= 0.75 and run_summary.metrics.tool_misuse_rate > 0:
        return "This agent still makes bad tool calls, but it recovers from them reliably and converts most of those episodes into successful completions."
    if distribution.get("MISSING_INFORMATION_HANDLING", 0) >= max(distribution.values(), default=0):
        return "Most failures come from guessing when the evidence is incomplete or the task is ambiguous."
    if run_summary.metrics.loop_rate >= 0.08:
        return "Looping and stall behavior are a meaningful part of this agent's failure surface."
    return "This run is comparatively stable, but the remaining failures still cluster into inspectable patterns."
