"""
export.py — Export reasoning chain visualizations to HTML, JSON, and Markdown.

Supports styled HTML reports with dark theme, structured JSON,
and Markdown tables for easy sharing.
"""

import json
import os
from typing import Optional, Dict, Any, List
from datetime import datetime

from .chain_parser import ReasoningChain, StepType
from .chain_visualizer import ReasoningVisualizer
from .pattern_analyzer import PatternAnalyzer, AnalysisResult


TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "templates")


class Exporter:
    """
    Export reasoning chain analysis to various formats.

    Usage:
        exporter = Exporter()
        exporter.to_html(chain, "report.html", title="MiMo Analysis")
        exporter.to_json(chain, "analysis.json")
        exporter.to_markdown(chain, "report.md")
    """

    def __init__(self):
        self.analyzer = PatternAnalyzer()
        self.visualizer = ReasoningVisualizer(use_color=False)

    # ── HTML Export ───────────────────────────────────────────────────────────

    def to_html(
        self,
        chain: ReasoningChain,
        output_path: str,
        title: Optional[str] = None,
        include_template: bool = True,
    ) -> str:
        """
        Export reasoning chain analysis to a styled HTML report.

        Args:
            chain: Parsed ReasoningChain
            output_path: Path to write the HTML file
            title: Report title
            include_template: If True, use the template file; otherwise generate inline

        Returns:
            Path to the written file
        """
        analysis = self.analyzer.analyze(chain)
        title = title or f"Reasoning Chain Analysis — {chain.model_type.upper()}"

        # Build step rows
        step_rows = ""
        for i, step in enumerate(chain.steps):
            icon_map = {
                StepType.PLANNING: "📋", StepType.CALCULATION: "🔢",
                StepType.VERIFICATION: "✅", StepType.REFLECTION: "🔄",
                StepType.CONCLUSION: "🎯", StepType.EXPLORATION: "🔍",
                StepType.SELF_CORRECTION: "⚠️", StepType.UNKNOWN: "💬",
            }
            icon = icon_map.get(step.step_type, "💬")
            type_class = step.step_type.value
            conf_pct = int(step.confidence * 100)
            conf_class = "high" if conf_pct >= 80 else ("medium" if conf_pct >= 50 else "low")

            step_rows += f"""
            <tr class="step-row {type_class}">
                <td class="step-num">{i + 1}</td>
                <td class="step-type"><span class="badge {type_class}">{icon} {step.step_type.value.upper()}</span></td>
                <td class="step-content">{_escape_html(step.content)}</td>
                <td class="step-confidence">
                    <div class="conf-bar">
                        <div class="conf-fill {conf_class}" style="width: {conf_pct}%"></div>
                    </div>
                    <span class="conf-text">{conf_pct}%</span>
                </td>
            </tr>"""

        # Build pattern distribution for pie chart
        dist = self.visualizer.render_pattern_distribution(chain)
        pie_data = json.dumps({
            "labels": dist["labels"],
            "values": dist["percentages"],
        })

        # Build metrics cards
        metrics_html = f"""
        <div class="metric-card">
            <div class="metric-value">{analysis.total_steps}</div>
            <div class="metric-label">Total Steps</div>
        </div>
        <div class="metric-card">
            <div class="metric-value">{analysis.total_tokens}</div>
            <div class="metric-label">Tokens</div>
        </div>
        <div class="metric-card">
            <div class="metric-value">{analysis.verification_count}</div>
            <div class="metric-label">Verifications</div>
        </div>
        <div class="metric-card">
            <div class="metric-value">{analysis.self_correction_count}</div>
            <div class="metric-label">Self-Corrections</div>
        </div>
        <div class="metric-card">
            <div class="metric-value">{analysis.reasoning_depth}</div>
            <div class="metric-label">Reasoning Depth</div>
        </div>
        <div class="metric-card">
            <div class="metric-value">{analysis.avg_confidence:.0%}</div>
            <div class="metric-label">Avg Confidence</div>
        </div>
        <div class="metric-card">
            <div class="metric-value">{analysis.token_efficiency:.0%}</div>
            <div class="metric-label">Token Efficiency</div>
        </div>
        <div class="metric-card">
            <div class="metric-value">{analysis.confidence_trend.title()}</div>
            <div class="metric-label">Confidence Trend</div>
        </div>"""

        # Pattern distribution bars
        dist_bars = ""
        for label, pct in zip(dist["labels"], dist["percentages"]):
            dist_bars += f"""
            <div class="dist-row">
                <span class="dist-label">{label}</span>
                <div class="dist-bar-bg">
                    <div class="dist-bar-fill" style="width: {pct:.0f}%"></div>
                </div>
                <span class="dist-pct">{pct:.0f}%</span>
            </div>"""

        # Final answer
        final_answer_html = ""
        if chain.final_answer:
            final_answer_html = f"""
            <div class="final-answer">
                <h3>🎯 Final Answer</h3>
                <p>{_escape_html(chain.final_answer)}</p>
            </div>"""

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{_escape_html(title)}</title>
    <style>
        :root {{
            --bg: #0d1117;
            --bg-card: #161b22;
            --bg-hover: #1c2128;
            --border: #30363d;
            --text: #e6edf3;
            --text-dim: #8b949e;
            --accent: #58a6ff;
            --green: #3fb950;
            --yellow: #d29922;
            --red: #f85149;
            --purple: #bc8cff;
            --cyan: #39d353;
        }}
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
            background: var(--bg);
            color: var(--text);
            line-height: 1.6;
            padding: 2rem;
        }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        header {{
            text-align: center;
            padding: 2rem 0;
            border-bottom: 1px solid var(--border);
            margin-bottom: 2rem;
        }}
        header h1 {{
            font-size: 2rem;
            background: linear-gradient(135deg, var(--accent), var(--purple));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
        }}
        header .subtitle {{ color: var(--text-dim); font-size: 1.1rem; }}
        header .meta {{ color: var(--text-dim); font-size: 0.85rem; margin-top: 0.5rem; }}

        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
            gap: 1rem;
            margin-bottom: 2rem;
        }}
        .metric-card {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 1.2rem;
            text-align: center;
            transition: border-color 0.2s;
        }}
        .metric-card:hover {{ border-color: var(--accent); }}
        .metric-value {{ font-size: 1.8rem; font-weight: 700; color: var(--accent); }}
        .metric-label {{ font-size: 0.8rem; color: var(--text-dim); margin-top: 0.3rem; }}

        section {{ margin-bottom: 2rem; }}
        section h2 {{
            font-size: 1.3rem;
            margin-bottom: 1rem;
            padding-bottom: 0.5rem;
            border-bottom: 1px solid var(--border);
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            background: var(--bg-card);
            border-radius: 8px;
            overflow: hidden;
        }}
        th {{
            background: var(--bg);
            padding: 0.8rem 1rem;
            text-align: left;
            font-size: 0.85rem;
            color: var(--text-dim);
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}
        td {{ padding: 0.8rem 1rem; border-top: 1px solid var(--border); }}
        .step-row:hover {{ background: var(--bg-hover); }}
        .step-num {{ font-weight: 700; color: var(--text-dim); width: 40px; }}
        .step-type {{ width: 140px; }}
        .step-content {{ font-size: 0.9rem; max-width: 500px; }}
        .step-confidence {{ width: 140px; }}

        .badge {{
            display: inline-block;
            padding: 0.2rem 0.6rem;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
        }}
        .badge.planning {{ background: rgba(88,166,255,0.15); color: var(--accent); }}
        .badge.calculation {{ background: rgba(210,153,34,0.15); color: var(--yellow); }}
        .badge.verification {{ background: rgba(63,185,80,0.15); color: var(--green); }}
        .badge.reflection {{ background: rgba(188,140,255,0.15); color: var(--purple); }}
        .badge.conclusion {{ background: rgba(88,166,255,0.15); color: var(--accent); }}
        .badge.exploration {{ background: rgba(139,148,158,0.15); color: var(--text-dim); }}
        .badge.self_correction {{ background: rgba(248,81,73,0.15); color: var(--red); }}
        .badge.unknown {{ background: rgba(139,148,158,0.1); color: var(--text-dim); }}

        .conf-bar {{
            width: 80px;
            height: 8px;
            background: var(--bg);
            border-radius: 4px;
            overflow: hidden;
            display: inline-block;
            vertical-align: middle;
            margin-right: 0.5rem;
        }}
        .conf-fill {{ height: 100%; border-radius: 4px; transition: width 0.3s; }}
        .conf-fill.high {{ background: var(--green); }}
        .conf-fill.medium {{ background: var(--yellow); }}
        .conf-fill.low {{ background: var(--red); }}
        .conf-text {{ font-size: 0.85rem; color: var(--text-dim); }}

        .distribution {{ margin-top: 1rem; }}
        .dist-row {{ display: flex; align-items: center; margin-bottom: 0.5rem; }}
        .dist-label {{ width: 120px; font-size: 0.85rem; color: var(--text-dim); text-transform: capitalize; }}
        .dist-bar-bg {{
            flex: 1;
            height: 20px;
            background: var(--bg);
            border-radius: 4px;
            overflow: hidden;
            margin: 0 1rem;
        }}
        .dist-bar-fill {{
            height: 100%;
            background: linear-gradient(90deg, var(--accent), var(--purple));
            border-radius: 4px;
            transition: width 0.5s;
        }}
        .dist-pct {{ width: 40px; text-align: right; font-size: 0.85rem; color: var(--text-dim); }}

        .final-answer {{
            background: rgba(63,185,80,0.1);
            border: 1px solid var(--green);
            border-radius: 8px;
            padding: 1.5rem;
            margin-top: 1.5rem;
        }}
        .final-answer h3 {{ color: var(--green); margin-bottom: 0.5rem; }}
        .final-answer p {{ font-size: 1.1rem; }}

        .summary-box {{
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 1.5rem;
            margin-top: 1rem;
        }}
        .summary-box p {{ color: var(--text-dim); line-height: 1.8; }}

        footer {{
            text-align: center;
            padding: 2rem 0;
            margin-top: 2rem;
            border-top: 1px solid var(--border);
            color: var(--text-dim);
            font-size: 0.85rem;
        }}
        footer a {{ color: var(--accent); text-decoration: none; }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🧠 {_escape_html(title)}</h1>
            <p class="subtitle">Chain-of-Thought Reasoning Analysis</p>
            <p class="meta">Model: {chain.model_type.upper()} · Generated: {now} · Steps: {analysis.total_steps}</p>
        </header>

        <section>
            <h2>📊 Overview Metrics</h2>
            <div class="metrics-grid">
                {metrics_html}
            </div>
        </section>

        <section>
            <h2>🌳 Reasoning Steps</h2>
            <table>
                <thead>
                    <tr>
                        <th>#</th>
                        <th>Type</th>
                        <th>Content</th>
                        <th>Confidence</th>
                    </tr>
                </thead>
                <tbody>
                    {step_rows}
                </tbody>
            </table>
            {final_answer_html}
        </section>

        <section>
            <h2>📈 Pattern Distribution</h2>
            <div class="distribution">
                {dist_bars}
            </div>
        </section>

        <section>
            <h2>💡 Analysis Summary</h2>
            <div class="summary-box">
                <p>{_escape_html(analysis.pattern_summary)}</p>
            </div>
        </section>

        <footer>
            Generated by <a href="https://github.com/AXA3743/reasoning-chain-viz">Reasoning Chain Viz</a>
        </footer>
    </div>
</body>
</html>"""

        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html)
        return output_path

    # ── JSON Export ───────────────────────────────────────────────────────────

    def to_json(
        self,
        chain: ReasoningChain,
        output_path: Optional[str] = None,
        indent: int = 2,
    ) -> str:
        """
        Export reasoning chain to JSON.

        Args:
            chain: Parsed ReasoningChain
            output_path: Path to write JSON. If None, returns string.
            indent: JSON indentation

        Returns:
            JSON string (always), and writes to file if output_path given
        """
        analysis = self.analyzer.analyze(chain)
        data = {
            "model": chain.model_type,
            "final_answer": chain.final_answer,
            "metadata": chain.metadata,
            "analysis": analysis.to_dict(),
            "steps": [
                {
                    "index": s.index,
                    "content": s.content,
                    "type": s.step_type.value,
                    "confidence": round(s.confidence, 3),
                    "tokens": s.token_count,
                }
                for s in chain.steps
            ],
        }
        json_str = json.dumps(data, indent=indent, ensure_ascii=False)
        if output_path:
            os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(json_str)
        return json_str

    # ── Markdown Export ───────────────────────────────────────────────────────

    def to_markdown(
        self,
        chain: ReasoningChain,
        output_path: Optional[str] = None,
        title: Optional[str] = None,
    ) -> str:
        """
        Export reasoning chain analysis to Markdown.

        Args:
            chain: Parsed ReasoningChain
            output_path: Path to write .md file. If None, returns string.
            title: Report title

        Returns:
            Markdown string
        """
        analysis = self.analyzer.analyze(chain)
        title = title or f"Reasoning Chain Analysis — {chain.model_type.upper()}"
        lines = [
            f"# {title}",
            "",
            f"**Model:** {chain.model_type.upper()}  ",
            f"**Steps:** {analysis.total_steps}  ",
            f"**Tokens:** {analysis.total_tokens}  ",
            f"**Avg Confidence:** {analysis.avg_confidence:.0%}",
            "",
            "## Metrics",
            "",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Total Steps | {analysis.total_steps} |",
            f"| Total Tokens | {analysis.total_tokens} |",
            f"| Verifications | {analysis.verification_count} |",
            f"| Self-Corrections | {analysis.self_correction_count} |",
            f"| Backtracks | {analysis.backtrack_count} |",
            f"| Reasoning Depth | {analysis.reasoning_depth} |",
            f"| Avg Confidence | {analysis.avg_confidence:.0%} |",
            f"| Token Efficiency | {analysis.token_efficiency:.0%} |",
            f"| Confidence Trend | {analysis.confidence_trend} |",
            "",
            "## Reasoning Steps",
            "",
            "| # | Type | Content | Confidence |",
            "|---|------|---------|------------|",
        ]

        for i, step in enumerate(chain.steps):
            content = step.content.replace("|", "\\|").replace("\n", " ")
            if len(content) > 120:
                content = content[:117] + "..."
            lines.append(
                f"| {i+1} | {step.step_type.value.upper()} | {content} | {step.confidence:.0%} |"
            )

        if chain.final_answer:
            lines.extend(["", "## Final Answer", "", chain.final_answer])

        lines.extend([
            "",
            "## Pattern Distribution",
            "",
        ])
        dist = self.visualizer.render_pattern_distribution(chain)
        for label, pct in zip(dist["labels"], dist["percentages"]):
            bar = "█" * int(pct / 5) + "░" * (20 - int(pct / 5))
            lines.append(f"- **{label}**: {bar} {pct:.0f}%")

        lines.extend([
            "",
            "---",
            "*Generated by [Reasoning Chain Viz](https://github.com/AXA3743/reasoning-chain-viz)*",
        ])

        md = "\n".join(lines)
        if output_path:
            os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(md)
        return md


def _escape_html(text: str) -> str:
    """Escape HTML special characters."""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("\n", "<br>")
    )
