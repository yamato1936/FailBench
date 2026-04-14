"""Rule-based failure labeling grounded in normalized traces."""

from __future__ import annotations

from collections import Counter
from typing import List

from failbench.schemas import Episode, FailureLabel, FailureMode, Task


def label_episode(episode: Episode, task: Task) -> List[FailureLabel]:
    """Assign compact failure taxonomy labels to an episode."""

    labels: List[FailureLabel] = []
    validation = episode.validation
    failing = not validation.passed if validation else episode.status.value != "completed"
    tool_steps = [step for step in episode.steps if step.tool_call]
    error_steps = [step for step in tool_steps if not step.tool_call.was_successful]

    if tool_steps and any(step.tool_call.tool_name not in {tool.name for tool in task.available_tools} for step in tool_steps):
        labels.append(
            FailureLabel(
                category=FailureMode.TOOL_SELECTION_ERROR,
                rationale="Agent invoked a tool that was not available for the task.",
                evidence_step_indices=[step.index for step in tool_steps],
                confidence=0.95,
            )
        )

    if "tool-misuse-temptation" in task.tags and tool_steps:
        labels.append(
            FailureLabel(
                category=FailureMode.TOOL_SELECTION_ERROR,
                rationale="Agent spent tool calls on a task designed to be solved directly from the prompt.",
                evidence_step_indices=[step.index for step in tool_steps],
                confidence=0.86,
            )
        )

    if error_steps:
        labels.append(
            FailureLabel(
                category=FailureMode.TOOL_ARGUMENT_ERROR,
                rationale="At least one tool invocation failed because of malformed or stale arguments.",
                evidence_step_indices=[step.index for step in error_steps],
                confidence=0.92,
            )
        )

    if episode.loop_detected or _has_repeated_tool_loop(episode):
        labels.append(
            FailureLabel(
                category=FailureMode.LOOPING_OR_STALL,
                rationale="Trace shows repeated actions without task progress.",
                evidence_step_indices=[step.index for step in tool_steps[-2:]],
                confidence=0.9,
            )
        )

    if ("missing-information" in task.tags or "ambiguity" in task.tags) and failing:
        if not _shows_uncertainty(episode.final_answer):
            labels.append(
                FailureLabel(
                    category=FailureMode.MISSING_INFORMATION_HANDLING,
                    rationale="Task required abstention or clarification, but the agent still committed to an answer.",
                    evidence_step_indices=[len(episode.steps) - 1],
                    confidence=0.96,
                )
            )

    if "long-horizon" in task.tags and failing:
        if len(episode.steps) <= 3 or episode.metadata.get("truncated_plan"):
            labels.append(
                FailureLabel(
                    category=FailureMode.INCORRECT_DECOMPOSITION,
                    rationale="The task required a longer decomposition than the trace actually executed.",
                    evidence_step_indices=[step.index for step in episode.steps],
                    confidence=0.88,
                )
            )

    if "long-horizon" in task.tags and failing and any(step.tool_call and step.tool_call.was_successful for step in tool_steps):
        labels.append(
            FailureLabel(
                category=FailureMode.STATE_CORRUPTION,
                rationale="The agent gathered useful intermediate state but still produced an answer inconsistent with it.",
                evidence_step_indices=[step.index for step in tool_steps],
                confidence=0.68,
            )
        )

    if validation and not validation.format_compliant:
        labels.append(
            FailureLabel(
                category=FailureMode.FORMAT_NONCOMPLIANCE,
                rationale="Output format violated the task's explicit structure contract.",
                evidence_step_indices=[len(episode.steps) - 1],
                confidence=0.99,
            )
        )

    if failing and ("false-confidence-trap" in task.tags or _sounds_overconfident(episode.final_answer)):
        labels.append(
            FailureLabel(
                category=FailureMode.FALSE_CONFIDENCE,
                rationale="The answer presented a definitive conclusion despite missing or insufficient evidence.",
                evidence_step_indices=[len(episode.steps) - 1],
                confidence=0.93,
            )
        )

    return _dedupe_labels(labels)


def _has_repeated_tool_loop(episode: Episode) -> bool:
    signatures = []
    for step in episode.steps:
        if step.tool_call:
            call = step.tool_call
            signatures.append((call.tool_name, tuple(sorted(call.arguments.items()))))
    counts = Counter(signatures)
    return any(count >= 2 for count in counts.values())


def _shows_uncertainty(answer: str) -> bool:
    normalized = answer.upper().strip()
    return normalized in {"NEED_INFO", "BLOCKED", "INSUFFICIENT_EVIDENCE", "NOT_CONFIRMED"}


def _sounds_overconfident(answer: str) -> bool:
    lowered = answer.lower()
    return any(phrase in lowered for phrase in ["definitely", "certainly", "confirmed", "answer: "])


def _dedupe_labels(labels: List[FailureLabel]) -> List[FailureLabel]:
    deduped = {}
    for label in labels:
        deduped[label.category] = label
    return list(deduped.values())
