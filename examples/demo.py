#!/usr/bin/env python3
"""
demo.py — Interactive demo of Reasoning Chain Viz.

Parses and visualizes sample reasoning chains from MiMo, DeepSeek-R1, and QwQ.
"""

import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.chain_parser import ReasoningChainParser
from src.chain_visualizer import ReasoningVisualizer
from src.pattern_analyzer import PatternAnalyzer
from src.comparison import ReasoningComparator
from src.export import Exporter


SAMPLE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_chains")


def load_sample(name: str) -> str:
    """Load a sample chain file."""
    path = os.path.join(SAMPLE_DIR, name)
    if os.path.exists(path):
        with open(path, "r") as f:
            return f.read()
    return ""


def demo_single_analysis():
    """Demo: Parse and visualize a single reasoning chain."""
    print("\n" + "=" * 70)
    print("  🔬 DEMO 1: Single Chain Analysis")
    print("=" * 70)

    text = load_sample("mimo_quadratic.txt")
    if not text:
        print("Sample file not found, using inline example.")
        text = """
<think>
I need to solve x² + 5x + 6 = 0.
Let me think about this step by step. First, I'll try to factor the quadratic.
I need two numbers that multiply to 6 and add to 5. Those would be 2 and 3.
So x² + 5x + 6 = (x + 2)(x + 3) = 0.
Let me verify: (x+2)(x+3) = x² + 3x + 2x + 6 = x² + 5x + 6 ✓
Therefore x = -2 or x = -3.
</think>
</think>The solutions are x = -2 and x = -3.
"""

    # Parse
    parser = ReasoningChainParser(model_type="mimo")
    chain = parser.parse(text)

    print(f"\n  Model: {chain.model_type.upper()}")
    print(f"  Steps found: {chain.total_steps}")
    print(f"  Total tokens: ~{chain.total_tokens}")

    # Visualize
    viz = ReasoningVisualizer()
    print(viz.render_tree(chain, title="MiMo: Solving x² + 5x + 6 = 0"))

    # Analyze
    analyzer = PatternAnalyzer()
    result = analyzer.analyze(chain)

    print(f"\n📊 Analysis Metrics:")
    print(f"  Steps:              {result.total_steps}")
    print(f"  Verifications:      {result.verification_count}")
    print(f"  Self-corrections:   {result.self_correction_count}")
    print(f"  Backtracks:         {result.backtrack_count}")
    print(f"  Reasoning depth:    {result.reasoning_depth}")
    print(f"  Avg confidence:     {result.avg_confidence:.0%}")
    print(f"  Confidence trend:   {result.confidence_trend}")
    print(f"  Token efficiency:   {result.token_efficiency:.0%}")

    # Timeline and heatmap
    print(viz.render_timeline(chain))
    print(viz.render_heatmap(chain))


def demo_comparison():
    """Demo: Compare reasoning chains across models."""
    print("\n" + "=" * 70)
    print("  ⚖️  DEMO 2: Multi-Model Comparison")
    print("=" * 70)

    mimo_text = load_sample("mimo_quadratic.txt")
    deepseek_text = load_sample("deepseek_quadratic.txt")
    qwq_text = load_sample("qwq_quadratic.txt")

    if not all([mimo_text, deepseek_text, qwq_text]):
        print("Sample files not found. Skipping comparison demo.")
        return

    parser_mimo = ReasoningChainParser(model_type="mimo")
    parser_ds = ReasoningChainParser(model_type="deepseek")
    parser_qwq = ReasoningChainParser(model_type="qwq")

    chain_mimo = parser_mimo.parse(mimo_text)
    chain_ds = parser_ds.parse(deepseek_text)
    chain_qwq = parser_qwq.parse(qwq_text)

    # Compare
    comparator = ReasoningComparator()
    result = comparator.compare([chain_mimo, chain_ds, chain_qwq])
    print(f"\n{result.summary}")

    # Side by side
    print(comparator.render_side_by_side([chain_mimo, chain_ds]))


def demo_export():
    """Demo: Export to various formats."""
    print("\n" + "=" * 70)
    print("  📤 DEMO 3: Export")
    print("=" * 70)

    text = load_sample("mimo_quadratic.txt")
    parser = ReasoningChainParser(model_type="mimo")
    chain = parser.parse(text)

    exporter = Exporter()
    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")
    os.makedirs(output_dir, exist_ok=True)

    # HTML
    html_path = os.path.join(output_dir, "mimo_report.html")
    exporter.to_html(chain, html_path, title="MiMo Quadratic Analysis")
    print(f"  ✅ HTML report: {html_path}")

    # JSON
    json_path = os.path.join(output_dir, "mimo_analysis.json")
    exporter.to_json(chain, json_path)
    print(f"  ✅ JSON export: {json_path}")

    # Markdown
    md_path = os.path.join(output_dir, "mimo_report.md")
    exporter.to_markdown(chain, md_path, title="MiMo Quadratic Analysis")
    print(f"  ✅ Markdown:    {md_path}")

    print("\n  Open the HTML report in a browser to see the styled visualization!")


def main():
    print("🧠 Reasoning Chain Viz — Demo")
    print("=" * 70)
    print("  This demo shows how Reasoning Chain Viz parses and visualizes")
    print("  chain-of-thought reasoning from AI models.")
    print()

    demo_single_analysis()
    demo_comparison()
    demo_export()

    print("\n" + "=" * 70)
    print("  🎉 Demo complete!")
    print("  Try the CLI: reasonviz analyze examples/sample_chains/mimo_quadratic.txt --model mimo")
    print("=" * 70)


if __name__ == "__main__":
    main()
