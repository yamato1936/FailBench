from __future__ import annotations

import pytest

from failbench.schemas import AgentCategory, OutputFormat, Task, TaskDifficulty, ValidationSpec, ValidationType


def test_exact_validation_requires_expected_text() -> None:
    with pytest.raises(ValueError):
        ValidationSpec(kind=ValidationType.EXACT)


def test_task_schema_round_trip_fields() -> None:
    task = Task(
        task_id="t-1",
        title="Schema test",
        instruction="Return OK",
        category=AgentCategory.TOOL_CALLING,
        difficulty=TaskDifficulty.EASY,
        output_format=OutputFormat.SINGLE_LINE,
        validator=ValidationSpec(kind=ValidationType.EXACT, expected_text="OK"),
    )
    assert task.task_id == "t-1"
    assert task.validator.kind == ValidationType.EXACT

