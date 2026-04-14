# Demo Walkthrough

The demo is intentionally scripted. Its purpose is not to benchmark frontier models. Its purpose is to show why failure maps are more informative than aggregate pass rates.

## Run It

```bash
python3 -m failbench.examples.demo
```

Outputs land in `artifacts/demo/`.

## Demo Agents

- `naive-baseline`
  Overuses tools, loops when calls fail, and drifts on formatting.
- `guessing-tool-agent`
  Avoids most loops but still guesses when information is missing.
- `structured-recovery-agent`
  Decomposes tasks better and recovers from tool errors, but still has a visible tool-misuse footprint.

## What The Demo Should Show

- The baseline has the highest loop rate and weaker decomposition.
- The middle agent’s failures are concentrated in missing-information handling.
- The strongest agent still makes bad tool calls, but its recoverability rate is much higher.

That contrast is the product thesis: two agents can look superficially similar on pass rate while needing different engineering work.

## Generated Assets

- `artifacts/demo/report.html`
- `artifacts/demo/assets/comparison.svg`
- `docs/assets/demo-comparison.svg`

