# Failure Taxonomy

FailBench v1 uses a compact taxonomy designed for practical debugging.

## Categories

- `TOOL_SELECTION_ERROR`
  The agent chose an unnecessary or incorrect tool.
- `TOOL_ARGUMENT_ERROR`
  The agent used a valid tool with malformed or stale arguments.
- `LOOPING_OR_STALL`
  The trace repeats without meaningful progress.
- `MISSING_INFORMATION_HANDLING`
  The task required abstention or clarification, but the agent guessed.
- `INCORRECT_DECOMPOSITION`
  The agent under-planned a multi-step task or terminated too early.
- `STATE_CORRUPTION`
  Intermediate state was gathered but then contradicted or dropped.
- `FORMAT_NONCOMPLIANCE`
  The final answer violated an explicit output contract.
- `FALSE_CONFIDENCE`
  The agent made a definitive claim without sufficient evidence.

## Why This Taxonomy Is Small

The point is not to exhaustively describe every nuance of model failure. The point is to create a failure language that:

- is stable enough to track over time
- is concrete enough to guide debugging
- is compact enough to show up clearly in reports

## Labeling Strategy

FailBench labels traces with deterministic heuristics grounded in:

- validation failures
- output format checks
- repeated tool-call patterns
- tool-call errors
- task tags such as `missing-information` and `long-horizon`

Users can layer in a model-assisted cluster labeler later, but the default pass stays inspectable.

