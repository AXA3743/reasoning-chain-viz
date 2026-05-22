"""
comparison.py — Compare reasoning chains between different models.

Side-by-side comparison showing divergences, verification patterns,
backtracking behavior, and overall reasoning strategies.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Tuple, Optional
from .chain_parser import ReasoningChain, StepType
from .pattern_analyzer import PatternAnalyzer, AnalysisResult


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


@dataclass
class ComparisonResult:
    """Result of comparing two or more reasoning chains."""
    models: List[str]
    analyses: List[AnalysisResult]
    chains: List[ReasoningChain]
    divergence_points: List[Dict[str, Any]] = field(default_factory=list)
    summary: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "models": self.models,
            "metrics": {
                m: a.to_dict() for m, a in zip(self.models, self.analyses)
            },
            "divergence_points": self.divergence_points,
            "summary": self.summary,
        }


class ReasoningComparator:
    """
    Compare reasoning chains across multiple models.

    Usage:
        comparator = ReasoningComparator()
        result = comparator.compare([chain1, chain2, chain3])
        print(result.summary)
    """

    def __init__(self):
        self.analyzer = PatternAnalyzer()

    def compare(self, chains: List[ReasoningChain]) -> ComparisonResult:
        """
        Compare multiple reasoning chains.

        Args:
            chains: List of ReasoningChain objects from different models

        Returns:
            ComparisonResult with side-by-side analysis
        """
        if len(chains) < 2:
            raise ValueError("Need at least 2 chains to compare")

        analyses = [self.analyzer.analyze(c) for c in chains]
        models = [c.model_type.upper() for c in chains]

        result = ComparisonResult(
            models=models,
            analyses=analyses,
            chains=chains,
        )

        # Find divergence points
        result.divergence_points = self._find_divergences(chains)
        result.summary = self._generate_summary(result)

        return result

    def _find_divergences(self, chains: List[ReasoningChain]) -> List[Dict[str, Any]]:
        """
        Find where reasoning strategies diverge between models.

        Returns list of divergence points with descriptions.
        """
        divergences = []
        analyses = [self.analyzer.analyze(c) for c in chains]
        models = [c.model_type for c in chains]

        # Compare step counts
        step_counts = [a.total_steps for a in analyses]
        if max(step_counts) - min(step_counts) > 2:
            most_steps = models[step_counts.index(max(step_counts))]
            least_steps = models[step_counts.index(min(step_counts))]
            divergences.append({
                "type": "step_count",
                "description": f"{most_steps} uses significantly more reasoning steps "
                               f"({max(step_counts)}) than {least_steps} ({min(step_counts)})",
            })

        # Compare verification patterns
        verify_counts = [a.verification_count for a in analyses]
        if max(verify_counts) > 0 and min(verify_counts) == 0:
            most_verify = models[verify_counts.index(max(verify_counts))]
            no_verify = [models[i] for i, v in enumerate(verify_counts) if v == 0]
            divergences.append({
                "type": "verification",
                "description": f"{most_verify} verifies its work ({max(verify_counts)} times) "
                               f"while {', '.join(no_verify)} don't verify at all",
            })

        # Compare self-correction
        corrections = [a.self_correction_count for a in analyses]
        if max(corrections) > 0 and min(corrections) == 0:
            most_correct = models[corrections.index(max(corrections))]
            divergences.append({
                "type": "self_correction",
                "description": f"{most_correct} self-corrects ({max(corrections)} times) "
                               f"while other(s) don't",
            })

        # Compare confidence
        confs = [a.avg_confidence for a in analyses]
        if max(confs) - min(confs) > 0.15:
            most_conf = models[confs.index(max(confs))]
            least_conf = models[confs.index(min(confs))]
            divergences.append({
                "type": "confidence",
                "description": f"{most_conf} has higher average confidence "
                               f"({max(confs):.0%}) vs {least_conf} ({min(confs):.0%})",
            })

        # Compare reasoning depth
        depths = [a.reasoning_depth for a in analyses]
        if max(depths) - min(depths) > 2:
            deepest = models[depths.index(max(depths))]
            shallowest = models[depths.index(min(depths))]
            divergences.append({
                "type": "depth",
                "description": f"{deepest} reasons deeper (depth {max(depths)}) "
                               f"vs {shallowest} (depth {min(depths)})",
            })

        return divergences

    def _generate_summary(self, result: ComparisonResult) -> str:
        """Generate human-readable comparison summary."""
        parts = []
        models = result.models
        analyses = result.analyses

        parts.append(f"Comparison: {' vs '.join(models)}\n")

        # Step counts
        parts.append("Steps: " + " | ".join(
            f"{m}={a.total_steps}" for m, a in zip(models, analyses)
        ))

        # Verifications
        parts.append("Verifications: " + " | ".join(
            f"{m}={a.verification_count}" for m, a in zip(models, analyses)
        ))

        # Self-corrections
        parts.append("Self-corrections: " + " | ".join(
            f"{m}={a.self_correction_count}" for m, a in zip(models, analyses)
        ))

        # Confidence
        parts.append("Avg confidence: " + " | ".join(
            f"{m}={a.avg_confidence:.0%}" for m, a in zip(models, analyses)
        ))

        # Characterization
        parts.append("\nCharacterizations:")
        for m, a in zip(models, analyses):
            parts.append(f"  {m}: {a.pattern_summary.split('Characterization: ')[-1] if 'Characterization:' in a.pattern_summary else 'N/A'}")

        if result.divergence_points:
            parts.append(f"\nKey divergences ({len(result.divergence_points)}):")
            for d in result.divergence_points:
                parts.append(f"  • {d['description']}")

        return "\n".join(parts)

    def render_side_by_side(self, chains: List[ReasoningChain], max_steps: int = 15) -> str:
        """
        Render reasoning chains side by side in terminal.

        Args:
            chains: List of 2 chains to compare
            max_steps: Maximum steps to show

        Returns:
            Formatted side-by-side string
        """
        if len(chains) != 2:
            return "Side-by-side view supports exactly 2 chains."

        c1, c2 = chains[0], chains[1]
        m1 = c1.model_type.upper()
        m2 = c2.model_type.upper()
        col_w = 35

        lines = []
        lines.append(f"\n⚖️ Side-by-Side: {m1} vs {m2}")
        lines.append(f"{'═' * (col_w * 2 + 7)}")
        lines.append(f"  {'Step':<6} {'Type':<12} {'Conf':>5}  │  {'Type':<12} {'Conf':>5}  {'Step':<6}")
        lines.append(f"  {'─' * 6} {'─' * 12} {'─' * 5}  │  {'─' * 12} {'─' * 5}  {'─' * 6}")

        max_len = max(len(c1.steps), len(c2.steps), max_steps)
        for i in range(min(max_len, max_steps)):
            s1 = c1.steps[i] if i < len(c1.steps) else None
            s2 = c2.steps[i] if i < len(c2.steps) else None

            if s1:
                icon1 = STEP_ICONS.get(s1.step_type, "💬")
                t1 = s1.step_type.value[:10]
                conf1 = f"{s1.confidence:.0%}"
            else:
                icon1 = " "
                t1 = "—"
                conf1 = "—"

            if s2:
                icon2 = STEP_ICONS.get(s2.step_type, "💬")
                t2 = s2.step_type.value[:10]
                conf2 = f"{s2.confidence:.0%}"
            else:
                icon2 = " "
                t2 = "—"
                conf2 = "—"

            lines.append(
                f"  {str(i+1).rjust(4)}. {icon1} {t1:<10} {conf1:>5}  │  {icon2} {t2:<10} {conf2:>5}  {str(i+1).ljust(4)}."
            )

        return "\n".join(lines)
