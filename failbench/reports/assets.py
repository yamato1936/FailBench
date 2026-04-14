"""Export lightweight SVG visuals for README and docs."""

from __future__ import annotations

from pathlib import Path

from failbench.schemas import ExperimentSummary
from failbench.utils import ensure_dir


def write_comparison_svg(summary: ExperimentSummary, output_path: Path) -> None:
    """Render a compact SVG comparison card across demo agents."""

    ensure_dir(output_path.parent)
    width = 920
    height = 120 + 120 * max(len(summary.run_summaries), 1)
    rows = []
    for index, run in enumerate(summary.run_summaries):
        y = 90 + index * 120
        success_width = int(280 * run.metrics.success_rate)
        loop_width = int(280 * run.metrics.loop_rate)
        missing_width = int(280 * run.metrics.false_confidence_rate)
        rows.append(
            f"""
            <text x="40" y="{y}" font-size="18" font-family="Georgia, serif" fill="#1f2933">{run.agent.name}</text>
            <text x="40" y="{y + 24}" font-size="12" font-family="Menlo, monospace" fill="#52606d">success {run.metrics.success_rate:.1%} | loop {run.metrics.loop_rate:.1%} | false confidence {run.metrics.false_confidence_rate:.1%}</text>
            <rect x="320" y="{y - 18}" width="280" height="16" rx="8" fill="#e6ecf2" />
            <rect x="320" y="{y - 18}" width="{success_width}" height="16" rx="8" fill="#2f855a" />
            <text x="610" y="{y - 5}" font-size="11" font-family="Menlo, monospace" fill="#2f855a">success</text>
            <rect x="320" y="{y + 10}" width="280" height="12" rx="6" fill="#f4d7c6" />
            <rect x="320" y="{y + 10}" width="{loop_width}" height="12" rx="6" fill="#c05621" />
            <text x="610" y="{y + 20}" font-size="11" font-family="Menlo, monospace" fill="#c05621">loop rate</text>
            <rect x="320" y="{y + 34}" width="280" height="12" rx="6" fill="#f8e6a0" />
            <rect x="320" y="{y + 34}" width="{missing_width}" height="12" rx="6" fill="#b7791f" />
            <text x="610" y="{y + 44}" font-size="11" font-family="Menlo, monospace" fill="#b7791f">false confidence</text>
            """
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
    <rect width="100%" height="100%" fill="#f7f3ec" />
    <text x="40" y="42" font-size="28" font-family="Georgia, serif" fill="#12212f">FailBench demo comparison</text>
    <text x="40" y="66" font-size="14" font-family="Menlo, monospace" fill="#52606d">Cluster failures. Inspect representative cases. Generate harder follow-up tasks.</text>
    {''.join(rows)}
    </svg>"""
    output_path.write_text(svg, encoding="utf-8")

