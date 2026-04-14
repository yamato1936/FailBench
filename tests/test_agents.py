from __future__ import annotations

import unittest

from failbench.agents import build_demo_agents
from failbench.tasks import load_seed_suite


class AgentContractTests(unittest.TestCase):
    def test_demo_agent_returns_normalized_episode(self) -> None:
        agent = build_demo_agents()[0]
        task = load_seed_suite()[0]
        episode = agent.run(task)
        self.assertEqual(episode.task_id, task.task_id)
        self.assertTrue(episode.steps)
        self.assertIsNotNone(episode.final_answer)
        self.assertEqual(episode.agent.name, agent.metadata().name)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()

