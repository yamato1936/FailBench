"""Artifact store for resumable FailBench runs."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, List, Optional

from failbench.schemas import Episode, Task
from failbench.utils import append_jsonl, ensure_dir, model_to_dict, read_jsonl, write_json, write_jsonl


class ArtifactStore:
    """Filesystem-backed store for one agent run."""

    def __init__(self, root: Path):
        self.root = ensure_dir(root)
        self.episodes_dir = ensure_dir(self.root / "episodes")
        self.tasks_path = self.root / "tasks.jsonl"
        self.episodes_path = self.root / "episodes.jsonl"
        self.metrics_path = self.root / "metrics.json"
        self.clusters_path = self.root / "clusters.json"
        self.hard_cases_path = self.root / "hard_cases.json"
        self.summary_path = self.root / "summary.json"
        self.manifest_path = self.root / "manifest.json"
        self.report_path = self.root / "report.html"

    def write_manifest(self, manifest: dict) -> None:
        write_json(self.manifest_path, manifest)

    def read_manifest(self) -> Optional[dict]:
        if not self.manifest_path.exists():
            return None
        import json

        return json.loads(self.manifest_path.read_text(encoding="utf-8"))

    def write_tasks(self, tasks: Iterable[Task]) -> None:
        write_jsonl(self.tasks_path, [model_to_dict(task) for task in tasks])

    def append_episode(self, episode: Episode) -> None:
        payload = model_to_dict(episode)
        write_json(self.episodes_dir / f"{episode.task_id}.json", payload)
        append_jsonl(self.episodes_path, payload)

    def load_episodes(self) -> List[Episode]:
        return [Episode.model_validate(item) for item in read_jsonl(self.episodes_path)]

    def completed_task_ids(self) -> set[str]:
        return {episode.task_id for episode in self.load_episodes()}
