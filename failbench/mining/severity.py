"""Explicit severity scoring for failed and recoverable trajectories."""

from __future__ import annotations

from typing import List

from failbench.schemas import Episode, RiskLevel, SeverityBucket, SeverityScore, Task


def score_episode_severity(episode: Episode, task: Task) -> SeverityScore:
    """Score an episode using inspectable rule-based severity components."""

    validation_failed = 1.0 if episode.validation and not episode.validation.passed else 0.0
    latency_waste = min(episode.latency_ms / 350.0, 1.0)
    cost_waste = min((episode.cost_usd * 1000.0) / 4.0, 1.0)
    irrecoverability = 1.0 if validation_failed and not episode.recovered_from_error else 0.2 if episode.recovered_from_error else 0.0
    risk = {
        RiskLevel.LOW: 0.2,
        RiskLevel.MEDIUM: 0.6,
        RiskLevel.HIGH: 1.0,
    }[task.risk_level]

    score = round(
        (
            validation_failed * 0.4
            + latency_waste * 0.15
            + cost_waste * 0.1
            + irrecoverability * 0.2
            + risk * 0.15
        )
        * 100,
        2,
    )

    bucket = SeverityBucket.LOW
    if score >= 75:
        bucket = SeverityBucket.CRITICAL
    elif score >= 55:
        bucket = SeverityBucket.HIGH
    elif score >= 30:
        bucket = SeverityBucket.MEDIUM

    rationale: List[str] = []
    if validation_failed:
        rationale.append("Task failed validation.")
    if episode.loop_detected:
        rationale.append("Trace wasted time in a loop or stall.")
    if episode.recovered_from_error:
        rationale.append("Agent recovered from an intermediate tool error.")
    if task.risk_level == RiskLevel.HIGH:
        rationale.append("Task carries elevated operational risk.")

    return SeverityScore(
        overall_score=score,
        bucket=bucket,
        components={
            "validation_failure": round(validation_failed, 3),
            "latency_waste": round(latency_waste, 3),
            "cost_waste": round(cost_waste, 3),
            "irrecoverability": round(irrecoverability, 3),
            "task_risk": round(risk, 3),
        },
        rationale=rationale,
    )

