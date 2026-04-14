"""Agent adapter contract."""

from __future__ import annotations

from abc import ABC, abstractmethod

from failbench.schemas import AgentInfo, Episode, Task


class AgentAdapter(ABC):
    """Minimal vendor-neutral adapter interface for FailBench."""

    @abstractmethod
    def run(self, task: Task) -> Episode:
        """Execute one task and return a normalized episode."""

    @abstractmethod
    def metadata(self) -> AgentInfo:
        """Return stable agent identity and configuration metadata."""

