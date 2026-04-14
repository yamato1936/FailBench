"""Utility helpers for artifact writing and deterministic IDs."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, List, Sequence

from pydantic import BaseModel


def utc_timestamp() -> str:
    """Return a compact UTC timestamp for run and artifact IDs."""

    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def slugify(value: str) -> str:
    """Create a stable filesystem-safe slug."""

    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "item"


def stable_hash(parts: Sequence[str], length: int = 10) -> str:
    """Build a short stable hash from a sequence of strings."""

    digest = hashlib.sha1("||".join(parts).encode("utf-8")).hexdigest()
    return digest[:length]


def ensure_dir(path: Path) -> Path:
    """Create a directory if it does not exist."""

    path.mkdir(parents=True, exist_ok=True)
    return path


def model_to_dict(model: BaseModel) -> dict:
    """Convert a Pydantic model into a JSON-ready dictionary."""

    return model.model_dump(mode="json")


def write_json(path: Path, payload: object) -> None:
    """Write a JSON payload with stable formatting."""

    ensure_dir(path.parent)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")


def write_jsonl(path: Path, items: Iterable[object]) -> None:
    """Write a full JSONL file."""

    ensure_dir(path.parent)
    with path.open("w", encoding="utf-8") as handle:
        for item in items:
            handle.write(json.dumps(item, sort_keys=True))
            handle.write("\n")


def append_jsonl(path: Path, item: object) -> None:
    """Append a single JSONL item."""

    ensure_dir(path.parent)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(item, sort_keys=True))
        handle.write("\n")


def read_jsonl(path: Path) -> List[dict]:
    """Read a JSONL file if it exists."""

    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]
