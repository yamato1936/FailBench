"""Episode schemas for normalized agent execution traces."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from pydantic import Field

from failbench.schemas.common import (
    EpisodeStatus,
    FailBenchModel,
    FailureMode,
    SeverityBucket,
    StepKind,
    StepStatus,
    TokenUsage,
    ToolDefinition,
)


class AgentInfo(FailBenchModel):
    """Stable agent identity attached to every episode."""

    name: str
    version: str
    adapter_kind: str
    provider: Optional[str] = None
    config: Dict[str, Any] = Field(default_factory=dict)


class ToolCallRecord(FailBenchModel):
    """Normalized tool invocation embedded in a trace step."""

    tool_name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)
    result: Optional[Any] = None
    was_successful: bool = True
    was_wasted: bool = False
    error: Optional[str] = None
    latency_ms: Optional[float] = None


class EpisodeStep(FailBenchModel):
    """A single ordered step in an execution trace."""

    index: int
    kind: StepKind
    status: StepStatus = StepStatus.OK
    summary: str
    content: Optional[str] = None
    tool_call: Optional[ToolCallRecord] = None
    latency_ms: Optional[float] = None
    usage: Optional[TokenUsage] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ValidationResult(FailBenchModel):
    """Answer correctness and output-shape checks."""

    passed: bool
    format_compliant: bool
    validator_name: str
    score: float = 0.0
    reasons: List[str] = Field(default_factory=list)
    expected: Dict[str, Any] = Field(default_factory=dict)
    observed: Dict[str, Any] = Field(default_factory=dict)
    missing_fields: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class FailureLabel(FailBenchModel):
    """A taxonomy label with evidence and rationale."""

    category: FailureMode
    rationale: str
    evidence_step_indices: List[int] = Field(default_factory=list)
    confidence: float = 1.0


class SeverityScore(FailBenchModel):
    """Explicit severity breakdown for prioritization."""

    overall_score: float
    bucket: SeverityBucket
    components: Dict[str, float] = Field(default_factory=dict)
    rationale: List[str] = Field(default_factory=list)


class Episode(FailBenchModel):
    """Normalized execution record returned by an adapter and enriched by the runner."""

    episode_id: str
    run_id: str
    agent: AgentInfo
    task_id: str
    task_title: str
    available_tools: List[ToolDefinition] = Field(default_factory=list)
    steps: List[EpisodeStep] = Field(default_factory=list)
    final_answer: str = ""
    status: EpisodeStatus = EpisodeStatus.COMPLETED
    validation: Optional[ValidationResult] = None
    failure_labels: List[FailureLabel] = Field(default_factory=list)
    severity: Optional[SeverityScore] = None
    latency_ms: float = 0.0
    cost_usd: float = 0.0
    usage: Optional[TokenUsage] = None
    had_error: bool = False
    recovered_from_error: bool = False
    loop_detected: bool = False
    metadata: Dict[str, Any] = Field(default_factory=dict)
    raw_artifact_paths: Dict[str, str] = Field(default_factory=dict)
    raw_logs: List[str] = Field(default_factory=list)
    error_message: Optional[str] = None
    trace_summary: Optional[str] = None
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    finished_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
