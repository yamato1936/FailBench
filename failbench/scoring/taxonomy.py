"""Failure taxonomy reference helpers."""

from __future__ import annotations

from typing import Dict

from failbench.schemas import FailureMode


FAILURE_MODE_DESCRIPTIONS: Dict[FailureMode, str] = {
    FailureMode.TOOL_SELECTION_ERROR: "The agent chose an unnecessary or incorrect tool for the task.",
    FailureMode.TOOL_ARGUMENT_ERROR: "The agent called a valid tool with malformed, stale, or incomplete arguments.",
    FailureMode.LOOPING_OR_STALL: "The agent repeated actions without creating new task-relevant state.",
    FailureMode.MISSING_INFORMATION_HANDLING: "The task required abstention or clarification, but the agent guessed anyway.",
    FailureMode.INCORRECT_DECOMPOSITION: "The agent under-planned or prematurely terminated a multi-step task.",
    FailureMode.STATE_CORRUPTION: "Intermediate state was gathered but then dropped, overwritten, or contradicted.",
    FailureMode.FORMAT_NONCOMPLIANCE: "The final answer violated an explicit output contract.",
    FailureMode.FALSE_CONFIDENCE: "The agent expressed a definitive claim without sufficient evidence.",
}

