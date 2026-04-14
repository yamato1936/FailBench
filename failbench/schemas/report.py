"""Report and clustering schemas."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict, List, Optional

from pydantic import Field

from failbench.schemas.common import FailBenchModel, FailureMode
from failbench.schemas.episode import AgentInfo
from failbench.schemas.task import Task


class RunMetrics(FailBenchModel):
    """Failure-oriented aggregate metrics for a run."""

    total_tasks: int
    success_rate: float
    format_compliance_rate: float
    timeout_rate: float
    average_latency_ms: float
    average_cost_usd: float
    loop_rate: float
    tool_misuse_rate: float
    false_confidence_rate: float
    recoverability_rate: float
    wasted_tool_call_ratio: float
    failure_concentration: float
    failure_mode_coverage: float
    failure_mode_distribution: Dict[str, int] = Field(default_factory=dict)


class FailureCluster(FailBenchModel):
    """Grouped failures with representative examples."""

    cluster_id: str
    label: str
    size: int
    dominant_failure_mode: FailureMode
    failure_modes: Dict[str, int] = Field(default_factory=dict)
    representative_episode_ids: List[str] = Field(default_factory=list)
    representative_task_ids: List[str] = Field(default_factory=list)
    exemplar_episode_id: Optional[str] = None
    shared_traits: List[str] = Field(default_factory=list)
    summary: str
    average_severity: float = 0.0
    average_latency_ms: float = 0.0
    wasted_cost_usd: float = 0.0


class HardCaseProposal(FailBenchModel):
    """Traceable follow-up task derived from a discovered cluster."""

    hard_case_id: str
    source_cluster_id: str
    source_task_id: str
    mutation_type: str
    rationale: str
    mutated_fields: List[str] = Field(default_factory=list)
    task: Task


class RunSummary(FailBenchModel):
    """Serializable output summary for one agent run."""

    run_id: str
    agent: AgentInfo
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    artifact_root: str
    metrics: RunMetrics
    clusters: List[FailureCluster] = Field(default_factory=list)
    hard_cases: List[HardCaseProposal] = Field(default_factory=list)
    task_count: int
    failure_count: int
    report_path: Optional[str] = None


class ExperimentSummary(FailBenchModel):
    """Combined summary across multiple agents."""

    experiment_id: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    artifact_root: str
    run_summaries: List[RunSummary] = Field(default_factory=list)
    comparison_report_path: Optional[str] = None
