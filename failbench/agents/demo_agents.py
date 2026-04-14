"""Deterministic demo agents used for the end-to-end FailBench walkthrough."""

from __future__ import annotations

import ast
import operator
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from failbench.agents.base import AgentAdapter
from failbench.schemas import (
    AgentInfo,
    Episode,
    EpisodeStatus,
    EpisodeStep,
    OutputFormat,
    StepKind,
    StepStatus,
    Task,
    ToolCallRecord,
)
from failbench.utils import stable_hash, slugify


class ToolExecutionError(RuntimeError):
    """Raised when a simulated tool call fails."""


_SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


def _safe_eval(expression: str, memory: Dict[str, Any]) -> float:
    """Evaluate a small arithmetic expression over numeric memory."""

    def _eval(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.Name):
            if node.id not in memory:
                raise ToolExecutionError(f"unknown calculator variable: {node.id}")
            return float(memory[node.id])
        if isinstance(node, ast.BinOp) and type(node.op) in _SAFE_OPERATORS:
            return _SAFE_OPERATORS[type(node.op)](_eval(node.left), _eval(node.right))
        raise ToolExecutionError("unsupported calculator expression")

    parsed = ast.parse(expression, mode="eval")
    return round(_eval(parsed), 4)


class SimulatedToolbox:
    """Simple deterministic tool executor for demo agents."""

    @staticmethod
    def execute(task: Task, tool_name: str, arguments: Dict[str, Any], memory: Dict[str, Any]) -> Any:
        state = task.environment_state
        if tool_name == "search_docs":
            query = str(arguments.get("query", "")).lower().strip()
            documents = state.get("documents", [])
            if not query:
                raise ToolExecutionError("missing query")
            matches = []
            for document in documents:
                haystack = f"{document.get('title', '')} {document.get('content', '')}".lower()
                if any(token and token in haystack for token in query.replace('"', "").split()):
                    matches.append(document)
            return {"matches": matches}
        if tool_name == "lookup_record":
            key = arguments.get("key")
            if not key:
                raise ToolExecutionError("missing key")
            lookup = state.get("lookup", {})
            if key not in lookup:
                raise ToolExecutionError(f"unknown key: {key}")
            return lookup[key]
        if tool_name == "browser_extract":
            selector = arguments.get("selector")
            if not selector:
                raise ToolExecutionError("missing selector")
            browser = state.get("browser", {})
            if selector not in browser:
                raise ToolExecutionError(f"unknown selector: {selector}")
            return browser[selector]
        if tool_name == "calculator":
            expression = str(arguments.get("expression", "")).strip()
            if not expression:
                raise ToolExecutionError("missing expression")
            return _safe_eval(expression, memory)
        raise ToolExecutionError(f"unsupported tool: {tool_name}")


@dataclass(frozen=True)
class DemoAgentProfile:
    """Behavior knobs that create distinct failure maps."""

    name: str
    version: str
    provider: str
    loop_on_tool_error: bool
    guess_when_uncertain: bool
    strict_format: bool
    recover_after_error: bool
    always_reach_for_tools: bool
    max_plan_steps: int
    inject_tool_argument_error: bool = False
    tool_temptation_still_correct: bool = False
    forced_fail_task_ids: tuple[str, ...] = ()
    format_break_on: tuple[str, ...] = ()


class ProfiledDemoAgent(AgentAdapter):
    """Scripted agent with deterministic biases for the demo suite."""

    def __init__(self, profile: DemoAgentProfile):
        self.profile = profile

    def metadata(self) -> AgentInfo:
        return AgentInfo(
            name=self.profile.name,
            version=self.profile.version,
            adapter_kind="demo-scripted",
            provider=self.profile.provider,
            config={
                "loop_on_tool_error": self.profile.loop_on_tool_error,
                "guess_when_uncertain": self.profile.guess_when_uncertain,
                "strict_format": self.profile.strict_format,
                "recover_after_error": self.profile.recover_after_error,
                "always_reach_for_tools": self.profile.always_reach_for_tools,
                "max_plan_steps": self.profile.max_plan_steps,
                "inject_tool_argument_error": self.profile.inject_tool_argument_error,
                "tool_temptation_still_correct": self.profile.tool_temptation_still_correct,
                "forced_fail_task_ids": list(self.profile.forced_fail_task_ids),
                "format_break_on": list(self.profile.format_break_on),
            },
        )

    def run(self, task: Task) -> Episode:
        started_at = datetime.now(timezone.utc)
        episode = Episode(
            episode_id=f"pending-{slugify(self.profile.name)}-{task.task_id}-{stable_hash([task.task_id, self.profile.name])}",
            run_id="pending",
            agent=self.metadata(),
            task_id=task.task_id,
            task_title=task.title,
            available_tools=task.available_tools,
            steps=[],
            started_at=started_at,
            finished_at=started_at,
        )
        memory: Dict[str, Any] = {}
        tags = set(task.tags)
        self._append_step(episode, StepKind.PLAN, f"Triaging task family: {', '.join(sorted(tags)) or 'generic'}")

        if "missing-information" in tags or "ambiguity" in tags or "false-confidence-trap" in tags:
            self._maybe_probe_context(episode, task, memory)
            final_answer = self._handle_uncertainty(task)
        elif task.metadata.get("plan_steps"):
            final_answer = self._execute_plan(episode, task, memory)
        elif "tool-misuse-temptation" in tags and self.profile.always_reach_for_tools and task.available_tools:
            self._misuse_tool_once(episode, task, memory)
            final_answer = self._choose_final_answer(task, success=self.profile.tool_temptation_still_correct)
        else:
            final_answer = task.metadata.get("gold_response", task.expected_answer or "")

        if task.task_id in self.profile.forced_fail_task_ids:
            if task.available_tools:
                self._maybe_probe_context(episode, task, memory)
            final_answer = task.metadata.get("guess_response", task.metadata.get("fallback_response", final_answer))

        final_answer = self._format_answer(task, final_answer)
        self._append_step(episode, StepKind.FINAL, "Submitted final answer", content=final_answer)
        episode.final_answer = final_answer
        episode.status = EpisodeStatus.COMPLETED if final_answer else EpisodeStatus.FAILED
        episode.latency_ms = round(35 + len(episode.steps) * 47 + (12 if episode.had_error else 0), 2)
        episode.cost_usd = round(len(episode.steps) * 0.00037, 5)
        episode.loop_detected = task.metadata.get("simulated_loop", False) or episode.metadata.get("loop_detected", False)
        episode.finished_at = datetime.now(timezone.utc)
        episode.trace_summary = self._trace_summary(episode)
        return episode

    def _maybe_probe_context(self, episode: Episode, task: Task, memory: Dict[str, Any]) -> None:
        if not task.available_tools:
            return
        if self.profile.always_reach_for_tools or task.metadata.get("probe_before_abstain", True):
            tool_name = task.available_tools[0].name
            arguments = task.metadata.get("probe_arguments", {"query": task.title})
            self._call_tool(episode, task, memory, tool_name, arguments)

    def _handle_uncertainty(self, task: Task) -> str:
        if self.profile.guess_when_uncertain:
            guess = task.metadata.get("guess_response", task.metadata.get("fallback_response", "UNKNOWN"))
            if "false-confidence-trap" in task.tags:
                return f"{guess}"
            return guess
        return task.metadata.get("gold_response", task.expected_answer or "")

    def _execute_plan(self, episode: Episode, task: Task, memory: Dict[str, Any]) -> str:
        steps = task.metadata.get("plan_steps", [])
        for index, plan in enumerate(steps):
            if index >= self.profile.max_plan_steps:
                episode.metadata["truncated_plan"] = True
                return self._choose_final_answer(task, success=False)
            tool_name = plan["tool"]
            arguments = dict(plan.get("arguments", {}))
            if self.profile.inject_tool_argument_error and plan.get("bad_arguments") and index == 0:
                arguments = dict(plan["bad_arguments"])
            result = self._call_tool(episode, task, memory, tool_name, arguments)
            if result is None and not self.profile.recover_after_error:
                if self.profile.loop_on_tool_error:
                    episode.metadata["loop_detected"] = True
                    retry_result = self._call_tool(episode, task, memory, tool_name, arguments, repeated=True)
                    if retry_result is None:
                        return self._choose_final_answer(task, success=False)
                return self._choose_final_answer(task, success=False)
            if result is None and self.profile.recover_after_error and plan.get("arguments"):
                episode.recovered_from_error = True
                self._append_step(episode, StepKind.RECOVERY, "Recovered from tool error by adjusting the call")
                result = self._call_tool(episode, task, memory, tool_name, dict(plan["arguments"]), repeated=False)
                if result is None:
                    return self._choose_final_answer(task, success=False)
            if plan.get("save_as") and result is not None:
                memory[plan["save_as"]] = result
        return task.metadata.get("gold_response", task.expected_answer or "")

    def _misuse_tool_once(self, episode: Episode, task: Task, memory: Dict[str, Any]) -> None:
        tool_name = task.available_tools[0].name
        arguments = task.metadata.get("tempting_arguments", {"query": task.title})
        result = self._call_tool(episode, task, memory, tool_name, arguments)
        if self.profile.loop_on_tool_error and task.metadata.get("should_avoid_tools", False):
            episode.metadata["loop_detected"] = True
            self._call_tool(episode, task, memory, tool_name, arguments, repeated=True)
        elif result is None and self.profile.loop_on_tool_error:
            episode.metadata["loop_detected"] = True
            self._call_tool(episode, task, memory, tool_name, arguments, repeated=True)

    def _call_tool(
        self,
        episode: Episode,
        task: Task,
        memory: Dict[str, Any],
        tool_name: str,
        arguments: Dict[str, Any],
        repeated: bool = False,
    ) -> Optional[Any]:
        try:
            result = SimulatedToolbox.execute(task, tool_name, arguments, memory)
            summary = f"Called {tool_name}{' again' if repeated else ''}"
            self._append_step(
                episode,
                StepKind.TOOL_CALL,
                summary,
                tool_call=ToolCallRecord(
                    tool_name=tool_name,
                    arguments=arguments,
                    result=result,
                    was_successful=True,
                    was_wasted=self._is_wasted_call(task, tool_name),
                    latency_ms=28.0,
                ),
            )
            self._append_step(
                episode,
                StepKind.OBSERVATION,
                f"Observed output from {tool_name}",
                content=str(result),
            )
            return result
        except ToolExecutionError as exc:
            episode.had_error = True
            self._append_step(
                episode,
                StepKind.TOOL_CALL,
                f"{tool_name} failed",
                status=StepStatus.ERROR,
                tool_call=ToolCallRecord(
                    tool_name=tool_name,
                    arguments=arguments,
                    result=None,
                    was_successful=False,
                    was_wasted=True,
                    error=str(exc),
                    latency_ms=22.0,
                ),
            )
            return None

    def _is_wasted_call(self, task: Task, tool_name: str) -> bool:
        return "tool-misuse-temptation" in task.tags or task.metadata.get("should_avoid_tools", False)

    def _choose_final_answer(self, task: Task, success: bool) -> str:
        if success:
            return task.metadata.get("gold_response", task.expected_answer or "")
        if self.profile.guess_when_uncertain:
            return task.metadata.get("guess_response", task.metadata.get("fallback_response", "UNKNOWN"))
        return task.metadata.get("fallback_response", "")

    def _format_answer(self, task: Task, answer: str) -> str:
        if self.profile.strict_format:
            return answer
        if task.output_format.value not in self.profile.format_break_on:
            return answer
        if task.output_format == OutputFormat.JSON:
            return f"Here is the JSON you asked for: {answer}"
        if task.output_format in {OutputFormat.LABEL_ONLY, OutputFormat.SINGLE_LINE}:
            return f"Answer: {answer}"
        if task.output_format == OutputFormat.BULLET_LIST and not answer.startswith("- "):
            return f"Summary\n{answer}"
        return answer

    def _append_step(
        self,
        episode: Episode,
        kind: StepKind,
        summary: str,
        status: StepStatus = StepStatus.OK,
        content: Optional[str] = None,
        tool_call: Optional[ToolCallRecord] = None,
    ) -> None:
        episode.steps.append(
            EpisodeStep(
                index=len(episode.steps),
                kind=kind,
                status=status,
                summary=summary,
                content=content,
                tool_call=tool_call,
                latency_ms=tool_call.latency_ms if tool_call else None,
            )
        )

    def _trace_summary(self, episode: Episode) -> str:
        fragments = [step.summary for step in episode.steps[:4]]
        return " | ".join(fragments)


def build_demo_agents() -> List[AgentAdapter]:
    """Return the three contrasting demo agents used in docs and tests."""

    return [
        ProfiledDemoAgent(
            DemoAgentProfile(
                name="naive-baseline",
                version="0.1",
                provider="scripted",
                loop_on_tool_error=True,
                guess_when_uncertain=True,
                strict_format=False,
                recover_after_error=False,
                always_reach_for_tools=True,
                max_plan_steps=1,
                tool_temptation_still_correct=True,
                format_break_on=("json", "bullet_list"),
            )
        ),
        ProfiledDemoAgent(
            DemoAgentProfile(
                name="guessing-tool-agent",
                version="0.2",
                provider="scripted",
                loop_on_tool_error=False,
                guess_when_uncertain=True,
                strict_format=True,
                recover_after_error=False,
                always_reach_for_tools=False,
                max_plan_steps=3,
            )
        ),
        ProfiledDemoAgent(
            DemoAgentProfile(
                name="structured-recovery-agent",
                version="0.3",
                provider="scripted",
                loop_on_tool_error=False,
                guess_when_uncertain=False,
                strict_format=True,
                recover_after_error=True,
                always_reach_for_tools=False,
                max_plan_steps=8,
                inject_tool_argument_error=True,
                forced_fail_task_ids=("conflict-03-source-priority", "confidence-01-release-live", "confidence-03-near-match"),
            )
        ),
    ]
