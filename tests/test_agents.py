from __future__ import annotations


def test_demo_agent_returns_normalized_episode(demo_agents, synthetic_tasks) -> None:
    agent = demo_agents[0]
    task = synthetic_tasks[0]
    episode = agent.run(task)
    assert episode.task_id == task.task_id
    assert episode.steps
    assert episode.final_answer is not None
    assert episode.agent.name == agent.metadata().name


def test_langgraph_agent_runs_realistic_case(langgraph_agents, realistic_tasks) -> None:
    agent = langgraph_agents[0]
    task = realistic_tasks[0]
    episode = agent.run(task)
    assert episode.task_id == task.task_id
    assert episode.steps
    assert episode.metadata["framework"] == "langgraph"

