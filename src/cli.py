#!/usr/bin/env python3
"""
cli.py — Command-line interface for Reasoning Chain Viz.
"""

import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.chain_parser import ReasoningChainParser
from src.chain_visualizer import ReasoningVisualizer
from src.pattern_analyzer import PatternAnalyzer
from src.comparison import ReasoningComparator
from src.export import Exporter


def cmd_analyze(args):
    """Analyze a single reasoning chain."""
    with open(args.file, "r") as f:
        text = f.read()

    parser = ReasoningChainParser(model_type=args.model or "auto")
    chain = parser.parse(text)

    viz = ReasoningVisualizer(use_color=not args.no_color)
    analyzer = PatternAnalyzer()

    if args.output:
        exporter = Exporter()
        ext = os.path.splitext(args.output)[1].lower()
        if ext == ".html":
            exporter.to_html(chain, args.output, title=args.title or f"Analysis — {chain.model_type.upper()}")
        elif ext == ".json":
            exporter.to_json(chain, args.output)
        elif ext == ".md":
            exporter.to_markdown(chain, args.output, title=args.title)
        print(f"Exported to {args.output}")
    else:
        print(viz.render_full_report(chain))

    result = analyzer.analyze(chain)
    print(f"\n💡 {result.pattern_summary}")


def cmd_compare(args):
    """Compare two reasoning chains."""
    with open(args.file1, "r") as f:
        text1 = f.read()
    with open(args.file2, "r") as f:
        text2 = f.read()

    parser1 = ReasoningChainParser(model_type=args.model1 or "auto")
    parser2 = ReasoningChainParser(model_type=args.model2 or "auto")

    chain1 = parser1.parse(text1)
    chain2 = parser2.parse(text2)

    comparator = ReasoningComparator()
    result = comparator.compare([chain1, chain2])
    print(result.summary)
    print(comparator.render_side_by_side([chain1, chain2]))


def cmd_report(args):
    """Generate an HTML report."""
    with open(args.file, "r") as f:
        text = f.read()

    parser = ReasoningChainParser(model_type=args.model or "auto")
    chain = parser.parse(text)

    output = args.output or "report.html"
    exporter = Exporter()
    exporter.to_html(chain, output, title=args.title or f"Report — {chain.model_type.upper()}")
    print(f"Report saved to {output}")


def cmd_demo(args):
    """Run the demo."""
    demo_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "examples", "demo.py")
    if os.path.exists(demo_path):
        import subprocess
        subprocess.run([sys.executable, demo_path])
    else:
        print("Demo files not found.")


def main():
    parser = argparse.ArgumentParser(
        prog="reasonviz",
        description="🧠 Reasoning Chain Viz — Visualize How AI Thinks",
    )
    subparsers = parser.add_subparsers(dest="command")

    # analyze
    p_analyze = subparsers.add_parser("analyze", help="Analyze a single reasoning chain")
    p_analyze.add_argument("file", help="Path to model output file")
    p_analyze.add_argument("--model", "-m", help="Model type (mimo, deepseek, qwq, auto)")
    p_analyze.add_argument("--output", "-o", help="Output file (HTML/JSON/MD)")
    p_analyze.add_argument("--title", "-t", help="Report title")
    p_analyze.add_argument("--no-color", action="store_true", help="Disable ANSI colors")
    p_analyze.set_defaults(func=cmd_analyze)

    # compare
    p_compare = subparsers.add_parser("compare", help="Compare two reasoning chains")
    p_compare.add_argument("file1", help="First model output file")
    p_compare.add_argument("file2", help="Second model output file")
    p_compare.add_argument("--model1", help="First model type")
    p_compare.add_argument("--model2", help="Second model type")
    p_compare.set_defaults(func=cmd_compare)

    # report
    p_report = subparsers.add_parser("report", help="Generate HTML report")
    p_report.add_argument("file", help="Model output file")
    p_report.add_argument("--model", "-m", help="Model type")
    p_report.add_argument("--output", "-o", default="report.html", help="Output HTML path")
    p_report.add_argument("--title", "-t", help="Report title")
    p_report.set_defaults(func=cmd_report)

    # demo
    p_demo = subparsers.add_parser("demo", help="Run interactive demo")
    p_demo.set_defaults(func=cmd_demo)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        return

    args.func(args)


if __name__ == "__main__":
    main()
