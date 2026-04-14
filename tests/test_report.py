from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from failbench.agents import build_demo_agents
from failbench.runner import ExperimentRunner
from failbench.tasks import load_seed_suite


class ReportTests(unittest.TestCase):
    def test_html_report_contains_run_name(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            runner = ExperimentRunner(base_output_dir=tmpdir, resume=False)
            summary = runner.run([build_demo_agents()[2]], load_seed_suite()[:5], experiment_name="report-smoke")
            html = Path(summary.comparison_report_path).read_text(encoding="utf-8")
            self.assertIn("structured-recovery-agent", html)
            self.assertIn("FailBench shows how agents fail", html)


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
