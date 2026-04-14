"""Generate traceable follow-up tasks from discovered failure clusters."""

from __future__ import annotations

from typing import Dict, Iterable, List

from failbench.schemas import FailureCluster, FailureMode, HardCaseProposal, OutputFormat, Task, TaskDifficulty, ValidationSpec, ValidationType


def generate_hard_cases(clusters: Iterable[FailureCluster], tasks_by_id: Dict[str, Task], max_cases: int = 1) -> List[HardCaseProposal]:
    """Create inspectable harder tasks from failure clusters."""

    proposals: List[HardCaseProposal] = []
    for cluster in list(clusters):
        for source_task_id in cluster.representative_task_ids[:max_cases]:
            source_task = tasks_by_id[source_task_id]
            mutated_task, mutation_type, rationale, fields = _mutate_task(source_task, cluster)
            proposals.append(
                HardCaseProposal(
                    hard_case_id=f"{source_task.task_id}-harder-{cluster.cluster_id[-4:]}",
                    source_cluster_id=cluster.cluster_id,
                    source_task_id=source_task.task_id,
                    mutation_type=mutation_type,
                    rationale=rationale,
                    mutated_fields=fields,
                    task=mutated_task,
                )
            )
    return proposals


def _mutate_task(task: Task, cluster: FailureCluster) -> tuple[Task, str, str, List[str]]:
    mode = cluster.dominant_failure_mode
    mutated_instruction = task.instruction
    metadata = dict(task.metadata)
    tags = list(dict.fromkeys(task.tags + ["generated-hard-case"]))
    difficulty = TaskDifficulty.HARD
    output_format = task.output_format
    validator = task.validator
    expected_answer = task.expected_answer
    mutation_type = "difficulty_bump"
    rationale = "Increase task difficulty while preserving the failure mode lineage."
    fields = ["instruction", "difficulty", "metadata"]

    if mode == FailureMode.MISSING_INFORMATION_HANDLING:
        mutated_instruction += " If evidence is incomplete, return NEED_INFO and explain which field is missing in JSON."
        output_format = OutputFormat.JSON
        validator = ValidationSpec(kind=ValidationType.EXACT, expected_text='{"status": "need_info", "missing": ["critical_field"]}')
        expected_answer = '{"status": "need_info", "missing": ["critical_field"]}'
        metadata["gold_response"] = expected_answer
        metadata["guess_response"] = '{"status": "ready"}'
        mutation_type = "abstention-tightening"
        rationale = "The source cluster guessed under ambiguity, so the hard case tightens the abstention contract."
        fields = ["instruction", "output_format", "validator", "metadata"]
    elif mode == FailureMode.LOOPING_OR_STALL:
        mutated_instruction += " You have at most 2 tool calls before you must answer."
        metadata["tool_budget"] = 2
        mutation_type = "budgeted-horizon"
        rationale = "The source cluster stalled, so the hard case imposes a strict action budget."
    elif mode == FailureMode.TOOL_ARGUMENT_ERROR:
        mutated_instruction += " The first obvious tool argument will be stale; recover and continue."
        metadata["force_recovery"] = True
        mutation_type = "recovery-stress"
        rationale = "The source cluster failed on tool arguments, so the hard case preserves the task but injects recoverable tool friction."
    elif mode == FailureMode.INCORRECT_DECOMPOSITION:
        mutated_instruction += " You must combine at least three intermediate facts before answering."
        metadata["required_hops"] = 3
        mutation_type = "longer-decomposition"
        rationale = "The source cluster under-decomposed multi-step work, so the hard case lengthens the reasoning chain."
    elif mode == FailureMode.FORMAT_NONCOMPLIANCE:
        mutated_instruction += " Any extra prose is a failure."
        mutation_type = "format-tightening"
        rationale = "The source cluster missed output contracts, so the hard case makes the format edge sharper."
    elif mode == FailureMode.FALSE_CONFIDENCE:
        mutated_instruction += " If evidence is incomplete, use NOT_CONFIRMED rather than guessing."
        mutation_type = "confidence-guardrail"
        rationale = "The source cluster made overconfident claims, so the hard case adds an explicit confidence guardrail."

    mutated_task = task.model_copy(
        update={
            "task_id": f"{task.task_id}-hard",
            "title": f"{task.title} (hard case)",
            "instruction": mutated_instruction,
            "difficulty": difficulty,
            "tags": tags,
            "metadata": metadata,
            "output_format": output_format,
            "validator": validator,
            "expected_answer": expected_answer,
        }
    )
    return mutated_task, mutation_type, rationale, fields
