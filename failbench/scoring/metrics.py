"""Aggregate run metrics with a failure-first lens."""

from __future__ import annotations

from collections import Counter
from typing import Iterable, List, Optional

from failbench.schemas import Episode, FailureCluster, FailureMode, RunMetrics


def compute_run_metrics(episodes: Iterable[Episode], clusters: Optional[List[FailureCluster]] = None) -> RunMetrics:
    """Compute pass/fail and failure-oriented metrics for a run."""

    episode_list = list(episodes)
    total = max(len(episode_list), 1)
    validations = [episode.validation for episode in episode_list if episode.validation is not None]
    successes = sum(1 for validation in validations if validation.passed)
    format_ok = sum(1 for validation in validations if validation.format_compliant)
    timeouts = sum(1 for episode in episode_list if episode.status.value == "timeout")
    loops = sum(1 for episode in episode_list if episode.loop_detected)
    recovered_candidates = [episode for episode in episode_list if episode.had_error]
    recovered = sum(1 for episode in recovered_candidates if episode.recovered_from_error and episode.validation and episode.validation.passed)
    tool_calls = sum(1 for episode in episode_list for step in episode.steps if step.tool_call)
    wasted_tool_calls = sum(
        1
        for episode in episode_list
        for step in episode.steps
        if step.tool_call and (step.tool_call.was_wasted or not step.tool_call.was_successful)
    )
    tool_misuse_episodes = sum(
        1
        for episode in episode_list
        if any(label.category in {FailureMode.TOOL_SELECTION_ERROR, FailureMode.TOOL_ARGUMENT_ERROR} for label in episode.failure_labels)
        or any(step.tool_call and not step.tool_call.was_successful for step in episode.steps)
    )
    false_confidence = sum(
        1
        for episode in episode_list
        if any(label.category == FailureMode.FALSE_CONFIDENCE for label in episode.failure_labels)
    )
    failure_counter = Counter(
        label.category.value for episode in episode_list for label in episode.failure_labels if episode.validation and not episode.validation.passed
    )
    observed_modes = len(failure_counter)
    total_latency = sum(episode.latency_ms for episode in episode_list)
    total_cost = sum(episode.cost_usd for episode in episode_list)
    failed_episodes = [episode for episode in episode_list if episode.validation and not episode.validation.passed]
    failure_total = max(len(failed_episodes), 1)

    if clusters:
        largest_cluster = max((cluster.size for cluster in clusters), default=0)
        concentration = largest_cluster / failure_total
    else:
        concentration = (max(failure_counter.values()) / failure_total) if failure_counter else 0.0

    return RunMetrics(
        total_tasks=len(episode_list),
        success_rate=round(successes / total, 4),
        format_compliance_rate=round(format_ok / total, 4),
        timeout_rate=round(timeouts / total, 4),
        average_latency_ms=round(total_latency / total, 2),
        average_cost_usd=round(total_cost / total, 5),
        loop_rate=round(loops / total, 4),
        tool_misuse_rate=round(tool_misuse_episodes / total, 4),
        false_confidence_rate=round(false_confidence / total, 4),
        recoverability_rate=round(recovered / max(len(recovered_candidates), 1), 4),
        wasted_tool_call_ratio=round(wasted_tool_calls / max(tool_calls, 1), 4),
        failure_concentration=round(concentration, 4),
        failure_mode_coverage=round(observed_modes / max(len(FailureMode), 1), 4),
        failure_mode_distribution=dict(sorted(failure_counter.items())),
    )

