"""End-to-end demo for FailBench."""

from __future__ import annotations

from pathlib import Path

from failbench.agents import build_demo_agents
from failbench.runner import ExperimentRunner
from failbench.tasks import load_synthetic_core_suite
from failbench.utils import ensure_dir


def main() -> None:
    """Run the reproducible FailBench demo."""

    repo_root = Path.cwd()
    ensure_dir(repo_root / "docs" / "assets")
    runner = ExperimentRunner(base_output_dir=repo_root / "artifacts", resume=False)
    summary = runner.run(build_demo_agents(), load_synthetic_core_suite(), experiment_name="demo")
    source_svg = repo_root / "artifacts" / "demo" / "assets" / "comparison.svg"
    target_svg = repo_root / "docs" / "assets" / "demo-comparison.svg"
    if source_svg.exists():
        target_svg.write_text(source_svg.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"FailBench demo complete. Report: {summary.comparison_report_path}")


if __name__ == "__main__":
    main()
