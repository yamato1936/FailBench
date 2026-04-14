"""Experiment runner and artifact orchestration."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import shutil
from typing import Dict, Iterable, List, Mapping, Optional, Sequence

from failbench.agents.base import AgentAdapter
from failbench.mining import cluster_failed_episodes, generate_hard_cases, score_episode_severity
from failbench.reports.assets import write_comparison_svg
from failbench.reports.html import HtmlReportGenerator
from failbench.runner.artifacts import ArtifactStore
from failbench.schemas import AgentInfo, Episode, EpisodeStatus, ExperimentSummary, RunSummary, Task
from failbench.scoring import compute_run_metrics, label_episode, validate_answer
from failbench.utils import ensure_dir, model_to_dict, slugify, stable_hash, utc_timestamp, write_json, write_jsonl


class ExperimentRunner:
    """Run one or more agents against a task batch and persist artifacts."""

    def __init__(self, base_output_dir: str | Path = "artifacts", resume: bool = True):
        self.base_output_dir = Path(base_output_dir)
        self.resume = resume
        self.report_generator = HtmlReportGenerator()

    def run(
        self,
        agents: Sequence[AgentAdapter],
        tasks: Sequence[Task],
        experiment_name: str = "default",
    ) -> ExperimentSummary:
        """Execute the full FailBench pipeline for all agents."""

        experiment_root = self.base_output_dir / slugify(experiment_name)
        if experiment_root.exists() and not self.resume:
            shutil.rmtree(experiment_root)
        experiment_root = ensure_dir(experiment_root)
        tasks_by_id = {task.task_id: task for task in tasks}
        write_jsonl(experiment_root / "tasks.jsonl", [model_to_dict(task) for task in tasks])

        run_summaries: List[RunSummary] = []
        run_episodes: Dict[str, List[Episode]] = {}
        for agent in agents:
            summary, episodes = self._run_agent(agent, tasks, experiment_root)
            run_summaries.append(summary)
            run_episodes[summary.run_id] = episodes

        experiment_summary = ExperimentSummary(
            experiment_id=slugify(experiment_name),
            artifact_root=str(experiment_root),
            run_summaries=run_summaries,
        )
        comparison_report_path = experiment_root / "report.html"
        self.report_generator.render_experiment(
            experiment_summary=experiment_summary,
            episodes_by_run=run_episodes,
            tasks_by_id=tasks_by_id,
            output_path=comparison_report_path,
            title=f"FailBench Report: {experiment_name}",
        )
        experiment_summary.comparison_report_path = str(comparison_report_path)
        write_json(experiment_root / "summary.json", model_to_dict(experiment_summary))
        write_comparison_svg(experiment_summary, experiment_root / "assets" / "comparison.svg")
        return experiment_summary

    def _run_agent(
        self,
        agent: AgentAdapter,
        tasks: Sequence[Task],
        experiment_root: Path,
    ) -> tuple[RunSummary, List[Episode]]:
        metadata = agent.metadata()
        store = ArtifactStore(experiment_root / slugify(metadata.name))
        manifest = store.read_manifest()
        run_id = manifest["run_id"] if manifest else f"{slugify(metadata.name)}-{utc_timestamp()}"
        suite_hash = stable_hash([task.task_id + task.instruction for task in tasks])
        if not manifest:
            store.write_manifest(
                {
                    "run_id": run_id,
                    "agent": model_to_dict(metadata),
                    "suite_hash": suite_hash,
                    "created_at": datetime.now(timezone.utc).isoformat(),
                    "resume_enabled": self.resume,
                }
            )
            store.write_tasks(tasks)

        completed = store.completed_task_ids() if self.resume else set()
        episodes = store.load_episodes() if self.resume else []

        for task in tasks:
            if task.task_id in completed:
                continue
            episode = self._execute_task(agent, metadata, run_id, task)
            store.append_episode(episode)
            episodes.append(episode)

        tasks_by_id = {task.task_id: task for task in tasks}
        clusters = cluster_failed_episodes(episodes, tasks_by_id)
        metrics = compute_run_metrics(episodes, clusters=clusters)
        hard_cases = generate_hard_cases(clusters, tasks_by_id)
        summary = RunSummary(
            run_id=run_id,
            agent=metadata,
            artifact_root=str(store.root),
            metrics=metrics,
            clusters=clusters,
            hard_cases=hard_cases,
            task_count=len(tasks),
            failure_count=sum(1 for episode in episodes if episode.validation and not episode.validation.passed),
        )
        store.write_manifest(
            {
                "run_id": run_id,
                "agent": model_to_dict(metadata),
                "suite_hash": suite_hash,
                "created_at": manifest["created_at"] if manifest else datetime.now(timezone.utc).isoformat(),
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "resume_enabled": self.resume,
            }
        )
        write_json(store.metrics_path, model_to_dict(metrics))
        write_json(store.clusters_path, [model_to_dict(cluster) for cluster in clusters])
        write_json(store.hard_cases_path, [model_to_dict(case) for case in hard_cases])

        report_context_summary = ExperimentSummary(
            experiment_id=run_id,
            artifact_root=str(store.root),
            run_summaries=[summary],
        )
        self.report_generator.render_experiment(
            experiment_summary=report_context_summary,
            episodes_by_run={run_id: episodes},
            tasks_by_id=tasks_by_id,
            output_path=store.report_path,
            title=f"FailBench Report: {metadata.name}",
        )
        summary.report_path = str(store.report_path)
        write_json(store.summary_path, model_to_dict(summary))
        return summary, episodes

    def _execute_task(self, agent: AgentAdapter, metadata: AgentInfo, run_id: str, task: Task) -> Episode:
        try:
            raw_episode = agent.run(task)
        except Exception as exc:  # pragma: no cover - exercised in integration tests
            error_episode = Episode(
                episode_id=f"{run_id}-{task.task_id}",
                run_id=run_id,
                agent=metadata,
                task_id=task.task_id,
                task_title=task.title,
                available_tools=task.available_tools,
                status=EpisodeStatus.ERROR,
                final_answer="",
                error_message=str(exc),
            )
            error_episode.validation = validate_answer(task, error_episode.final_answer)
            error_episode.failure_labels = label_episode(error_episode, task)
            error_episode.severity = score_episode_severity(error_episode, task)
            return error_episode

        episode = raw_episode.model_copy(
            update={
                "episode_id": f"{run_id}-{task.task_id}",
                "run_id": run_id,
                "agent": metadata,
                "task_id": task.task_id,
                "task_title": task.title,
                "available_tools": task.available_tools,
            }
        )
        episode.validation = validate_answer(task, episode.final_answer)
        episode.failure_labels = label_episode(episode, task)
        episode.severity = score_episode_severity(episode, task)
        if episode.validation and not episode.validation.passed and episode.status == EpisodeStatus.COMPLETED:
            episode.status = EpisodeStatus.FAILED
        return episode
