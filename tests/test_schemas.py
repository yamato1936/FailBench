from __future__ import annotations

import unittest

from failbench.schemas import AgentCategory, OutputFormat, Task, TaskDifficulty, ValidationSpec, ValidationType


class SchemaTests(unittest.TestCase):
    def test_exact_validation_requires_expected_text(self) -> None:
        with self.assertRaises(ValueError):
            ValidationSpec(kind=ValidationType.EXACT)

    def test_task_schema_round_trip_fields(self) -> None:
        task = Task(
            task_id="t-1",
            title="Schema test",
            instruction="Return OK",
            category=AgentCategory.TOOL_CALLING,
            difficulty=TaskDifficulty.EASY,
            output_format=OutputFormat.SINGLE_LINE,
            validator=ValidationSpec(kind=ValidationType.EXACT, expected_text="OK"),
        )
        self.assertEqual(task.task_id, "t-1")
        self.assertEqual(task.validator.kind, ValidationType.EXACT)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()

