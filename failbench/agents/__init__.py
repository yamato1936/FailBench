"""Agent adapters and demo agents."""

from __future__ import annotations

from failbench.agents.base import AgentAdapter
from failbench.agents.codex_adapter import CodexAdapter, CodexAdapterProfile, build_codex_case_study_agents
from failbench.agents.demo_agents import build_demo_agents

try:  # pragma: no cover - exercised in integration usage
    from failbench.agents.langgraph_adapter import LangGraphAdapter, LangGraphAgentProfile, build_langgraph_case_study_agents
except ImportError:  # pragma: no cover - standard install keeps LangGraph optional
    LangGraphAdapter = None
    LangGraphAgentProfile = None

    def build_langgraph_case_study_agents():
        raise RuntimeError("LangGraph is not installed. Install FailBench with the `dev` extra to run the LangGraph case study.")


__all__ = [
    "AgentAdapter",
    "CodexAdapter",
    "CodexAdapterProfile",
    "LangGraphAdapter",
    "LangGraphAgentProfile",
    "build_codex_case_study_agents",
    "build_demo_agents",
    "build_langgraph_case_study_agents",
]
