"""Task and validation schemas."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import Field, root_validator

from failbench.schemas.common import (
    AgentCategory,
    FailBenchModel,
    FailureMode,
    OutputFormat,
    RiskLevel,
    TaskDifficulty,
    ToolDefinition,
    ValidationType,
)


class ValidationSpec(FailBenchModel):
    """Task-local validation contract."""

    kind: ValidationType
    expected_text: Optional[str] = None
    any_of: List[str] = Field(default_factory=list)
    required_substrings: List[str] = Field(default_factory=list)
    forbidden_substrings: List[str] = Field(default_factory=list)
    regex: Optional[str] = None
    numeric_target: Optional[float] = None
    tolerance: Optional[float] = None
    required_json_fields: List[str] = Field(default_factory=list)
    explanation: Optional[str] = None
    case_sensitive: bool = False

    @root_validator
    def _validate_payload(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        kind = values.get("kind")
        if kind == ValidationType.EXACT and not values.get("expected_text"):
            raise ValueError("exact validation requires expected_text")
        if kind == ValidationType.ONE_OF and not values.get("any_of"):
            raise ValueError("one_of validation requires any_of")
        if kind == ValidationType.CONTAINS_ALL and not values.get("required_substrings"):
            raise ValueError("contains_all validation requires required_substrings")
        if kind == ValidationType.REGEX and not values.get("regex"):
            raise ValueError("regex validation requires regex")
        if kind == ValidationType.JSON_FIELDS and not values.get("required_json_fields"):
            raise ValueError("json_fields validation requires required_json_fields")
        if kind == ValidationType.NUMERIC_RANGE and values.get("numeric_target") is None:
            raise ValueError("numeric_range validation requires numeric_target")
        return values


class Task(FailBenchModel):
    """Portable task definition for agent evaluation."""

    task_id: str
    title: str
    instruction: str
    category: AgentCategory
    difficulty: TaskDifficulty
    output_format: OutputFormat = OutputFormat.FREE_TEXT
    validator: ValidationSpec
    tags: List[str] = Field(default_factory=list)
    failure_target_hints: List[FailureMode] = Field(default_factory=list)
    available_tools: List[ToolDefinition] = Field(default_factory=list)
    expected_answer: Optional[str] = None
    success_criteria: List[str] = Field(default_factory=list)
    environment_state: Dict[str, Any] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    risk_level: RiskLevel = RiskLevel.LOW

