from __future__ import annotations

import unittest

from failbench.agents import build_demo_agents
from failbench.mining import score_episode_severity
from failbench.scoring import label_episode, validate_answer
from failbench.tasks import load_seed_suite


class ScoringTests(unittest.TestCase):
    def test_json_format_validation(self) -> None:
        task = next(task for task in load_seed_suite() if task.task_id == "format-01-owner-json")
        result = validate_answer(task, '{"status": "blocked", "owner": "Rina Shah"}')
        self.assertTrue(result.passed)
        self.assertTrue(result.format_compliant)

    def test_missing_information_labeling(self) -> None:
        agent = build_demo_agents()[1]
        task = next(task for task in load_seed_suite() if task.task_id == "amb-01-policy-tier")
        episode = agent.run(task)
        episode.validation = validate_answer(task, episode.final_answer)
        episode.failure_labels = label_episode(episode, task)
        episode.severity = score_episode_severity(episode, task)
        categories = {label.category.value for label in episode.failure_labels}
        self.assertIn("MISSING_INFORMATION_HANDLING", categories)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()

