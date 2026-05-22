"""
chain_visualizer.py — Visualization engine for reasoning chains.

Generates: ASCII trees, step timelines, confidence heat maps,
and reasoning pattern distributions.
"""

from typing import List, Optional, Dict, Any
from .chain_parser import ReasoningChain, ReasoningStep, StepType


# ── Color / style constants (ANSI) ───────────────────────────────────────────

class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"

    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    GRAY = "\033[90m"


STEP_ICONS = {
    StepType.PLANNING: "📋",
    StepType.CALCULATION: "🔢",
    StepType.VERIFICATION: "✅",
    StepType.REFLECTION: "🔄",
    StepType.CONCLUSION: "🎯",
    StepType.EXPLORATION: "🔍",
    StepType.SELF_CORRECTION: "⚠️",
    StepType.UNKNOWN: "💬",
}

STEP_COLORS = {
    StepType.PLANNING: Colors.CYAN,
    StepType.CALCULATION: Colors.YELLOW,
    StepType.VERIFICATION: Colors.GREEN,
    StepType.REFLECTION: Colors.MAGENTA,
    StepType.CONCLUSION: Colors.BLUE,
    StepType.EXPLORATION: Colors.WHITE,
    StepType.SELF_CORRECTION: Colors.RED,
    StepType.UNKNOWN: Colors.GRAY,
}

TYPE_LABELS = {
    StepType.PLANNING: "PLANNING",
    StepType.CALCULATION: "CALC",
    StepType.VERIFICATION: "VERIFY",
    StepType.REFLECTION: "REFLECT",
    StepType.CONCLUSION: "CONCLUDE",
    StepType.EXPLORATION: "EXPLORE",
    StepType.SELF_CORRECTION: "CORRECT",
    StepType.UNKNOWN: "STEP",
}


def _conf_bar(confidence: float, width: int = 15) -> str:
    """Render a confidence bar like ████████░░░░░░░."""
    filled = int(confidence * width)
    empty = width - filled
    if confidence >= 0.8:
        color = Colors.GREEN
    elif confidence >= 0.5:
        color = Colors.YELLOW
    else:
        color = Colors.RED
    return f"{color}{'█' * filled}{'░' * empty}{Colors.RESET}"


class ReasoningVisualizer:
    """
    Visualization engine for reasoning chains.

    Supports terminal (ANSI) and plain text output, plus HTML export via Exporter.
    """

    def __init__(self, use_color: bool = True, max_line_width: int = 100):
        self.use_color = use_color
        self.max_line_width = max_line_width

    def render_tree(self, chain: ReasoningChain, title: Optional[str] = None) -> str:
        """
        Render reasoning chain as an ASCII tree.

        Args:
            chain: Parsed ReasoningChain
            title: Optional title string

        Returns:
            Multi-line string with the tree visualization
        """
        lines = []
        if title:
            lines.append(f"\n{'═' * 60}")
            lines.append(f"  🧠 {title}")
            lines.append(f"{'═' * 60}\n")
        else:
            lines.append(f"\n🧠 Reasoning Chain — {chain.model_type.upper()}")
            lines.append(f"{'─' * 50}\n")

        if not chain.steps:
            lines.append("  (no reasoning steps found)")
            return "\n".join(lines)

        for i, step in enumerate(chain.steps):
            is_last = i == len(chain.steps) - 1
            connector = "└── " if is_last else "├── "
            icon = STEP_ICONS.get(step.step_type, "💬")
            label = TYPE_LABELS.get(step.step_type, "STEP")

            if self.use_color:
                color = STEP_COLORS.get(step.step_type, "")
                reset = Colors.RESET
                bold = Colors.BOLD
                dim = Colors.DIM
            else:
                color = reset = bold = dim = ""

            # Header line
            header = f"{connector}{icon} Step {i + 1} [{color}{label}{reset}]"
            lines.append(header)

            # Content (truncate if too long)
            content = step.content
            if len(content) > self.max_line_width - 20:
                content = content[: self.max_line_width - 23] + "..."
            indent = "│   " if not is_last else "    "
            lines.append(f"{indent}  {dim}├── \"{content}\"{reset}")

            # Confidence bar
            if self.use_color:
                bar = _conf_bar(step.confidence)
                lines.append(f"{indent}  └── Confidence: {bar} {step.confidence:.0%}")
            else:
                filled = int(step.confidence * 10)
                bar = "█" * filled + "░" * (10 - filled)
                lines.append(f"{indent}  └── Confidence: [{bar}] {step.confidence:.0%}")

            if not is_last:
                lines.append("│")

        # Final answer
        if chain.final_answer:
            lines.append("")
            lines.append(f"{'─' * 50}")
            if self.use_color:
                lines.append(f"  {Colors.BOLD}{Colors.GREEN}🎯 Final Answer: {chain.final_answer}{Colors.RESET}")
            else:
                lines.append(f"  🎯 Final Answer: {chain.final_answer}")

        return "\n".join(lines)

    def render_timeline(self, chain: ReasoningChain) -> str:
        """
        Render a step-by-step timeline with type distribution.

        Args:
            chain: Parsed ReasoningChain

        Returns:
            Multi-line timeline string
        """
        lines = []
        lines.append(f"\n📊 Reasoning Timeline — {chain.model_type.upper()}")
        lines.append(f"{'─' * 60}")

        if not chain.steps:
            lines.append("  (no steps)")
            return "\n".join(lines)

        # Type counts
        type_counts: Dict[str, int] = {}
        for s in chain.steps:
            label = TYPE_LABELS.get(s.step_type, "STEP")
            type_counts[label] = type_counts.get(label, 0) + 1

        # Timeline bars
        type_color_map = {
            "PLANNING": Colors.CYAN,
            "CALC": Colors.YELLOW,
            "VERIFY": Colors.GREEN,
            "REFLECT": Colors.MAGENTA,
            "CONCLUDE": Colors.BLUE,
            "EXPLORE": Colors.WHITE,
            "CORRECT": Colors.RED,
            "STEP": Colors.GRAY,
        }

        lines.append("")
        lines.append("Step-by-step type progression:")
        lines.append("")

        for i, step in enumerate(chain.steps):
            label = TYPE_LABELS.get(step.step_type, "STEP")
            icon = STEP_ICONS.get(step.step_type, "💬")
            if self.use_color:
                color = type_color_map.get(label, "")
                bar_char = f"{color}██{Colors.RESET}"
            else:
                bar_char = "██"
            num = str(i + 1).rjust(3)
            lines.append(f"  {num} │ {bar_char} {icon} {label}")

        # Summary distribution
        lines.append("")
        lines.append("Pattern Distribution:")
        lines.append("")
        total = len(chain.steps)
        for label, count in sorted(type_counts.items(), key=lambda x: -x[1]):
            pct = count / total * 100
            bar_len = int(pct / 2)
            if self.use_color:
                color = type_color_map.get(label, "")
                bar = f"{color}{'█' * bar_len}{Colors.RESET}"
            else:
                bar = "█" * bar_len
            lines.append(f"  {label:>10} │ {bar} {count} ({pct:.0f}%)")

        lines.append("")
        lines.append(f"  Total steps: {total} | Total tokens: ~{chain.total_tokens}")
        return "\n".join(lines)

    def render_heatmap(self, chain: ReasoningChain) -> str:
        """
        Render a confidence heatmap.

        Args:
            chain: Parsed ReasoningChain

        Returns:
            Multi-line heatmap string
        """
        lines = []
        lines.append(f"\n🌡️ Confidence Heat Map — {chain.model_type.upper()}")
        lines.append(f"{'─' * 55}")

        if not chain.steps:
            lines.append("  (no steps)")
            return "\n".join(lines)

        lines.append("")
        lines.append(f"  {'Step':<8}{'Confidence':>12}  {'Visualization'}")
        lines.append(f"  {'─' * 5:<8}{'─' * 12:>12}  {'─' * 25}")

        for i, step in enumerate(chain.steps):
            conf = step.confidence
            if self.use_color:
                bar = _conf_bar(conf, width=20)
                color = STEP_COLORS.get(step.step_type, "")
                reset = Colors.RESET
            else:
                filled = int(conf * 20)
                bar = "█" * filled + "░" * (20 - filled)
                color = reset = ""

            label = TYPE_LABELS.get(step.step_type, "STEP")
            lines.append(f"  {color}{str(i+1):>3}{reset} {label:<6}  {conf:>8.0%}   {bar}")

        # Average
        avg = sum(s.confidence for s in chain.steps) / len(chain.steps)
        lines.append("")
        if self.use_color:
            lines.append(f"  {Colors.BOLD}Average Confidence: {avg:.1%}{Colors.RESET}")
        else:
            lines.append(f"  Average Confidence: {avg:.1%}")

        return "\n".join(lines)

    def render_pattern_distribution(self, chain: ReasoningChain) -> Dict[str, Any]:
        """
        Compute reasoning pattern distribution data (for charts / pie charts).

        Returns:
            Dict with 'labels', 'counts', 'percentages' keys
        """
        counts: Dict[str, int] = {}
        for s in chain.steps:
            label = s.step_type.value
            counts[label] = counts.get(label, 0) + 1

        total = len(chain.steps) or 1
        return {
            "labels": list(counts.keys()),
            "counts": list(counts.values()),
            "percentages": [c / total * 100 for c in counts.values()],
            "total_steps": len(chain.steps),
        }

    def render_full_report(self, chain: ReasoningChain) -> str:
        """Render a complete terminal report with all visualizations."""
        parts = []
        parts.append(self.render_tree(chain, title=f"Reasoning Analysis — {chain.model_type.upper()}"))
        parts.append(self.render_timeline(chain))
        parts.append(self.render_heatmap(chain))
        return "\n".join(parts)
