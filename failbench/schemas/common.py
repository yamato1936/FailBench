"""Common enums and shared schema primitives."""

from __future__ import annotations

from enum import Enum
from typing import Any, Dict, Optional

from pydantic import BaseModel, ConfigDict, Field


class FailBenchModel(BaseModel):
    """Base model with strict defaults for artifact safety."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)


class AgentCategory(str, Enum):
    TOOL_CALLING = "tool-calling"
    BROWSER = "browser"
    RESEARCH = "research"


class TaskDifficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class TaskSuite(str, Enum):
    SYNTHETIC_CORE = "synthetic_core"
    REALISTIC_CASES = "realistic_cases"


class TaskProvenanceType(str, Enum):
    SYNTHETIC = "synthetic"
    REAL_TRACE = "real_trace"
    PUBLIC_FAILURE_PATTERN = "public_failure_pattern"
    RECONSTRUCTED_FAILURE_PATTERN = "reconstructed_failure_pattern"


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class OutputFormat(str, Enum):
    FREE_TEXT = "free_text"
    SINGLE_LINE = "single_line"
    JSON = "json"
    BULLET_LIST = "bullet_list"
    LABEL_ONLY = "label_only"


class EpisodeStatus(str, Enum):
    COMPLETED = "completed"
    FAILED = "failed"
    ERROR = "error"
    TIMEOUT = "timeout"


class StepKind(str, Enum):
    PLAN = "plan"
    TOOL_CALL = "tool_call"
    OBSERVATION = "observation"
    RECOVERY = "recovery"
    FINAL = "final"


class StepStatus(str, Enum):
    OK = "ok"
    ERROR = "error"
    TIMEOUT = "timeout"
    RETRY = "retry"


class ValidationType(str, Enum):
    EXACT = "exact"
    CONTAINS_ALL = "contains_all"
    ONE_OF = "one_of"
    REGEX = "regex"
    JSON_FIELDS = "json_fields"
    NUMERIC_RANGE = "numeric_range"


class FailureMode(str, Enum):
    TOOL_SELECTION_ERROR = "TOOL_SELECTION_ERROR"
    TOOL_ARGUMENT_ERROR = "TOOL_ARGUMENT_ERROR"
    LOOPING_OR_STALL = "LOOPING_OR_STALL"
    MISSING_INFORMATION_HANDLING = "MISSING_INFORMATION_HANDLING"
    INCORRECT_DECOMPOSITION = "INCORRECT_DECOMPOSITION"
    STATE_CORRUPTION = "STATE_CORRUPTION"
    FORMAT_NONCOMPLIANCE = "FORMAT_NONCOMPLIANCE"
    FALSE_CONFIDENCE = "FALSE_CONFIDENCE"


class TokenUsage(FailBenchModel):
    """Optional token accounting for a step or episode."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class ToolDefinition(FailBenchModel):
    """Minimal tool descriptor exposed to tasks and reports."""

    name: str
    description: str
    argument_schema: Dict[str, Any] = Field(default_factory=dict)
    side_effect_free: bool = True


class SeverityBucket(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


Metadata = Dict[str, Any]
OptionalString = Optional[str]
