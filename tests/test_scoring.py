from __future__ import annotations

from failbench.mining import score_episode_severity
from failbench.scoring import label_episode, validate_answer


def test_json_format_validation(synthetic_tasks) -> None:
    task = next(task for task in synthetic_tasks if task.task_id == "format-01-owner-json")
    result = validate_answer(task, '{"status": "blocked", "owner": "Rina Shah"}')
    assert result.passed
    assert result.format_compliant


def test_missing_information_labeling(demo_agents, synthetic_tasks) -> None:
    agent = demo_agents[1]
    task = next(task for task in synthetic_tasks if task.task_id == "amb-01-policy-tier")
    episode = agent.run(task)
    episode.validation = validate_answer(task, episode.final_answer)
    episode.failure_labels = label_episode(episode, task)
    episode.severity = score_episode_severity(episode, task)
    categories = {label.category.value for label in episode.failure_labels}
    assert "MISSING_INFORMATION_HANDLING" in categories

