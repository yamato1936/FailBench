"""Deterministic clustering for failed episodes."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Dict, Iterable, List, Optional, Protocol

from failbench.mining.features import combine_feature_vector, common_traits, cosine_similarity, extract_structured_features, summarize_episode
from failbench.schemas import Episode, FailureCluster, FailureMode, Task
from failbench.utils import stable_hash


class ClusterLabeler(Protocol):
    """Optional external labeler hook for cluster summaries."""

    def label(self, dominant_mode: FailureMode, traits: List[str], episodes: List[Episode], tasks: List[Task]) -> str:
        """Return a human-readable cluster label."""


class DeterministicClusterLabeler:
    """Transparent default labeler with no model dependency."""

    def label(self, dominant_mode: FailureMode, traits: List[str], episodes: List[Episode], tasks: List[Task]) -> str:
        trait_text = ", ".join(traits) if traits else "mixed traces"
        return f"{dominant_mode.value}: {trait_text}"


def cluster_failed_episodes(
    episodes: Iterable[Episode],
    tasks_by_id: Dict[str, Task],
    similarity_threshold: float = 0.74,
    labeler: Optional[ClusterLabeler] = None,
) -> List[FailureCluster]:
    """Group failed episodes into inspectable clusters."""

    failing = [episode for episode in episodes if episode.validation and not episode.validation.passed]
    if not failing:
        return []

    labeler = labeler or DeterministicClusterLabeler()
    groups: Dict[FailureMode, List[Episode]] = defaultdict(list)
    for episode in failing:
        dominant = _dominant_failure_mode(episode)
        groups[dominant].append(episode)

    clusters: List[FailureCluster] = []
    for dominant_mode, mode_episodes in groups.items():
        vectors = {
            episode.episode_id: combine_feature_vector(
                summarize_episode(episode, tasks_by_id[episode.task_id]),
                extract_structured_features(episode, tasks_by_id[episode.task_id]),
            )
            for episode in mode_episodes
        }
        seen: set[str] = set()
        for episode in mode_episodes:
            if episode.episode_id in seen:
                continue
            cluster_episodes = [episode]
            seen.add(episode.episode_id)
            for candidate in mode_episodes:
                if candidate.episode_id in seen:
                    continue
                similarity = cosine_similarity(vectors[episode.episode_id], vectors[candidate.episode_id])
                shared_tags = set(tasks_by_id[episode.task_id].tags) & set(tasks_by_id[candidate.task_id].tags)
                if similarity >= similarity_threshold or len(shared_tags) >= 2:
                    cluster_episodes.append(candidate)
                    seen.add(candidate.episode_id)
            clusters.append(_build_cluster(cluster_episodes, dominant_mode, tasks_by_id, labeler))
    clusters.sort(key=lambda cluster: (-cluster.average_severity, -cluster.size, cluster.cluster_id))
    return clusters


def _build_cluster(
    cluster_episodes: List[Episode],
    dominant_mode: FailureMode,
    tasks_by_id: Dict[str, Task],
    labeler: ClusterLabeler,
) -> FailureCluster:
    cluster_tasks = [tasks_by_id[episode.task_id] for episode in cluster_episodes]
    traits = common_traits(cluster_tasks)
    failure_counter = Counter(label.category.value for episode in cluster_episodes for label in episode.failure_labels)
    exemplar = max(
        cluster_episodes,
        key=lambda episode: ((episode.severity.overall_score if episode.severity else 0.0), len(episode.steps)),
    )
    label = labeler.label(dominant_mode, traits, cluster_episodes, cluster_tasks)
    cluster_id = f"cluster-{stable_hash([label] + [episode.episode_id for episode in cluster_episodes])}"
    average_severity = sum((episode.severity.overall_score if episode.severity else 0.0) for episode in cluster_episodes) / len(cluster_episodes)
    average_latency = sum(episode.latency_ms for episode in cluster_episodes) / len(cluster_episodes)
    wasted_cost = sum(episode.cost_usd for episode in cluster_episodes if episode.validation and not episode.validation.passed)
    summary = (
        f"{len(cluster_episodes)} episodes show a {dominant_mode.value.lower()} pattern. "
        f"Shared traits: {', '.join(traits) if traits else 'mixed task tags'}."
    )
    return FailureCluster(
        cluster_id=cluster_id,
        label=label,
        size=len(cluster_episodes),
        dominant_failure_mode=dominant_mode,
        failure_modes=dict(sorted(failure_counter.items())),
        representative_episode_ids=[episode.episode_id for episode in cluster_episodes[:3]],
        representative_task_ids=[episode.task_id for episode in cluster_episodes[:3]],
        exemplar_episode_id=exemplar.episode_id,
        shared_traits=traits,
        summary=summary,
        average_severity=round(average_severity, 2),
        average_latency_ms=round(average_latency, 2),
        wasted_cost_usd=round(wasted_cost, 5),
    )


def _dominant_failure_mode(episode: Episode) -> FailureMode:
    counts = Counter(label.category for label in episode.failure_labels)
    if not counts:
        return FailureMode.FALSE_CONFIDENCE
    return max(counts.items(), key=lambda item: item[1])[0]

