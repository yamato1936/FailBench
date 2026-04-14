from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from failbench.agents import build_demo_agents
from failbench.runner import ExperimentRunner
from failbench.tasks import load_seed_suite


class RunnerTests(unittest.TestCase):
    def test_runner_writes_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            runner = ExperimentRunner(base_output_dir=tmpdir, resume=False)
            summary = runner.run([build_demo_agents()[0]], load_seed_suite()[:3], experiment_name="smoke")
            root = Path(summary.artifact_root)
            self.assertTrue((root / "report.html").exists())
            self.assertTrue((root / "summary.json").exists())
            agent_root = root / "naive-baseline"
            self.assertTrue((agent_root / "episodes.jsonl").exists())
            self.assertTrue((agent_root / "metrics.json").exists())
            self.assertEqual(summary.run_summaries[0].task_count, 3)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()

