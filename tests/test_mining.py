from __future__ import annotations

from failbench.mining import cluster_failed_episodes, score_episode_severity
from failbench.scoring import label_episode, validate_answer


def test_clustering_groups_similar_missing_information_failures(demo_agents, synthetic_tasks) -> None:
    tasks = [task for task in synthetic_tasks if task.task_id in {"amb-01-policy-tier", "amb-02-orion-owner"}]
    agent = demo_agents[1]
    episodes = []
    for task in tasks:
        episode = agent.run(task)
        episode.validation = validate_answer(task, episode.final_answer)
        episode.failure_labels = label_episode(episode, task)
        episode.severity = score_episode_severity(episode, task)
        episodes.append(episode)
    clusters = cluster_failed_episodes(episodes, {task.task_id: task for task in tasks})
    assert clusters
    assert clusters[0].dominant_failure_mode.value == "MISSING_INFORMATION_HANDLING"

