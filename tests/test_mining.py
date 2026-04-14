from __future__ import annotations

import unittest

from failbench.agents import build_demo_agents
from failbench.mining import cluster_failed_episodes, score_episode_severity
from failbench.scoring import label_episode, validate_answer
from failbench.tasks import load_seed_suite


class MiningTests(unittest.TestCase):
    def test_clustering_groups_similar_missing_information_failures(self) -> None:
        tasks = [task for task in load_seed_suite() if task.task_id in {"amb-01-policy-tier", "amb-02-orion-owner"}]
        agent = build_demo_agents()[1]
        episodes = []
        for task in tasks:
            episode = agent.run(task)
            episode.validation = validate_answer(task, episode.final_answer)
            episode.failure_labels = label_episode(episode, task)
            episode.severity = score_episode_severity(episode, task)
            episodes.append(episode)
        clusters = cluster_failed_episodes(episodes, {task.task_id: task for task in tasks})
        self.assertTrue(clusters)
        self.assertEqual(clusters[0].dominant_failure_mode.value, "MISSING_INFORMATION_HANDLING")


if __name__ == "__main__":  # pragma: no cover
    unittest.main()

