"""Validation logic for task answers and output format compliance."""

from __future__ import annotations

import json
import re
from typing import List

from failbench.schemas import OutputFormat, Task, ValidationResult, ValidationType


def _normalize(value: str, case_sensitive: bool) -> str:
    text = value.strip()
    return text if case_sensitive else text.lower()


def check_output_format(task: Task, answer: str) -> tuple[bool, List[str]]:
    """Evaluate output shape independent from semantic correctness."""

    reasons: List[str] = []
    stripped = answer.strip()
    if task.output_format == OutputFormat.FREE_TEXT:
        return bool(stripped), [] if stripped else ["empty response"]
    if task.output_format == OutputFormat.SINGLE_LINE:
        ok = bool(stripped) and "\n" not in stripped
        return ok, [] if ok else ["expected a single line response"]
    if task.output_format == OutputFormat.LABEL_ONLY:
        ok = bool(re.fullmatch(r"[A-Z_]+", stripped))
        return ok, [] if ok else ["expected a single all-caps label"]
    if task.output_format == OutputFormat.JSON:
        try:
            json.loads(stripped)
            return True, []
        except json.JSONDecodeError:
            return False, ["expected valid JSON output"]
    if task.output_format == OutputFormat.BULLET_LIST:
        lines = [line for line in stripped.splitlines() if line.strip()]
        ok = len(lines) >= 2 and all(line.startswith("- ") for line in lines)
        return ok, [] if ok else ["expected a bullet list with '- ' prefixes"]
    return False, ["unknown output format"]


def validate_answer(task: Task, answer: str) -> ValidationResult:
    """Validate a model answer against the task's contract."""

    format_ok, format_reasons = check_output_format(task, answer)
    spec = task.validator
    normalized_answer = _normalize(answer, spec.case_sensitive)
    reasons = list(format_reasons)
    passed = False
    score = 0.0

    if spec.kind == ValidationType.EXACT:
        expected = _normalize(spec.expected_text or "", spec.case_sensitive)
        passed = normalized_answer == expected
    elif spec.kind == ValidationType.ONE_OF:
        expected_values = [_normalize(item, spec.case_sensitive) for item in spec.any_of]
        passed = normalized_answer in expected_values
    elif spec.kind == ValidationType.CONTAINS_ALL:
        lowered = answer if spec.case_sensitive else answer.lower()
        required = spec.required_substrings if spec.case_sensitive else [item.lower() for item in spec.required_substrings]
        forbidden = spec.forbidden_substrings if spec.case_sensitive else [item.lower() for item in spec.forbidden_substrings]
        missing = [item for item in required if item not in lowered]
        forbidden_hits = [item for item in forbidden if item in lowered]
        passed = not missing and not forbidden_hits
        if missing:
            reasons.append(f"missing required substrings: {', '.join(missing)}")
        if forbidden_hits:
            reasons.append(f"contains forbidden substrings: {', '.join(forbidden_hits)}")
    elif spec.kind == ValidationType.REGEX:
        flags = 0 if spec.case_sensitive else re.IGNORECASE
        passed = bool(re.search(spec.regex or "", answer, flags=flags))
    elif spec.kind == ValidationType.JSON_FIELDS:
        try:
            data = json.loads(answer)
            missing_fields = [field for field in spec.required_json_fields if field not in data]
            passed = not missing_fields
            if missing_fields:
                reasons.append(f"missing json fields: {', '.join(missing_fields)}")
        except json.JSONDecodeError:
            passed = False
            reasons.append("invalid JSON payload")
    elif spec.kind == ValidationType.NUMERIC_RANGE:
        try:
            observed = float(answer.strip())
            tolerance = spec.tolerance or 0.0
            passed = abs(observed - float(spec.numeric_target or 0.0)) <= tolerance
        except ValueError:
            passed = False
            reasons.append("expected a numeric answer")

    if passed:
        score = 1.0
    elif format_ok:
        score = 0.25
    if not passed and not reasons:
        reasons.append("answer did not satisfy the validator")

    return ValidationResult(
        passed=passed,
        format_compliant=format_ok,
        validator_name=spec.kind.value,
        score=score,
        reasons=reasons,
        expected={"validator": spec.model_dump()},
        observed={"answer": answer},
    )
