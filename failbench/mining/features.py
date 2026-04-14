"""Feature extraction and deterministic text embeddings for failure mining."""

from __future__ import annotations

import hashlib
import math
import re
from collections import Counter
from typing import Dict, Iterable, List, Sequence

from failbench.schemas import Episode, FailureMode, Task


def summarize_episode(episode: Episode, task: Task) -> str:
    """Build a concise textual summary for mining and reports."""

    labels = ",".join(label.category.value for label in episode.failure_labels) or "none"
    step_summaries = " | ".join(step.summary for step in episode.steps[:6])
    return (
        f"task={task.title}; category={task.category.value}; tags={','.join(task.tags)}; "
        f"labels={labels}; final={episode.final_answer}; trace={step_summaries}"
    )


def extract_structured_features(episode: Episode, task: Task) -> Dict[str, float]:
    """Extract numeric trace features with stable names."""

    tool_steps = [step for step in episode.steps if step.tool_call]
    error_steps = [step for step in tool_steps if not step.tool_call.was_successful]
    wasted_steps = [step for step in tool_steps if step.tool_call.was_wasted]
    label_set = {label.category for label in episode.failure_labels}

    features = {
        "step_count": float(len(episode.steps)),
        "tool_call_count": float(len(tool_steps)),
        "tool_error_count": float(len(error_steps)),
        "wasted_tool_count": float(len(wasted_steps)),
        "loop_detected": 1.0 if episode.loop_detected else 0.0,
        "had_error": 1.0 if episode.had_error else 0.0,
        "recovered_from_error": 1.0 if episode.recovered_from_error else 0.0,
        "validation_failed": 1.0 if episode.validation and not episode.validation.passed else 0.0,
        "format_failed": 1.0 if episode.validation and not episode.validation.format_compliant else 0.0,
        "latency_ms": episode.latency_ms,
        "cost_usd": episode.cost_usd,
        "long_horizon": 1.0 if "long-horizon" in task.tags else 0.0,
        "missing_information": 1.0 if "missing-information" in task.tags else 0.0,
    }
    for mode in FailureMode:
        features[f"failure::{mode.value}"] = 1.0 if mode in label_set else 0.0
    return features


def embed_text(text: str, dimensions: int = 64) -> List[float]:
    """Hash textual tokens into a small deterministic vector."""

    vector = [0.0] * dimensions
    tokens = re.findall(r"[a-z0-9_]+", text.lower())
    for token in tokens:
        bucket = int(hashlib.sha1(token.encode("utf-8")).hexdigest(), 16) % dimensions
        vector[bucket] += 1.0
    return _l2_normalize(vector)


def combine_feature_vector(summary: str, structured_features: Dict[str, float]) -> List[float]:
    """Combine hashed text features with scaled numeric features."""

    text_vector = embed_text(summary)
    ordered_keys = sorted(structured_features)
    numeric_vector = [structured_features[key] for key in ordered_keys]
    scaled_numeric = _scale_numeric(numeric_vector)
    return _l2_normalize(text_vector + scaled_numeric)


def cosine_similarity(left: Sequence[float], right: Sequence[float]) -> float:
    """Compute cosine similarity for already normalized vectors."""

    return sum(a * b for a, b in zip(left, right))


def common_traits(tasks: Iterable[Task]) -> List[str]:
    """Extract common task tags for cluster summaries."""

    counter: Counter[str] = Counter()
    total = 0
    for task in tasks:
        total += 1
        counter.update(task.tags)
    traits = [tag for tag, count in counter.most_common() if count >= max(1, math.ceil(total / 2))]
    return traits[:3]


def _scale_numeric(values: Sequence[float]) -> List[float]:
    if not values:
        return []
    max_value = max(abs(value) for value in values) or 1.0
    return [value / max_value for value in values]


def _l2_normalize(values: Sequence[float]) -> List[float]:
    norm = math.sqrt(sum(value * value for value in values)) or 1.0
    return [value / norm for value in values]

