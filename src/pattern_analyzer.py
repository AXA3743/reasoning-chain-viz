"""
pattern_analyzer.py — Analyze reasoning patterns in chains of thought.

Metrics: self-correction frequency, backtracking, verification loops,
depth of reasoning, token efficiency.
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from .chain_parser import ReasoningChain, ReasoningStep, StepType


@dataclass
class AnalysisResult:
    """Complete analysis of a reasoning chain."""
    total_steps: int
    total_tokens: int
    verification_count: int
    backtrack_count: int
    self_correction_count: int
    planning_count: int
    calculation_count: int
    reflection_count: int
    conclusion_count: int
    exploration_count: int
    reasoning_depth: int
    avg_confidence: float
    min_confidence: float
    max_confidence: float
    confidence_trend: str  # "increasing", "decreasing", "stable", "volatile"
    token_efficiency: float
    longest_step_tokens: int
    shortest_step_tokens: int
    verification_loops: int  # consecutive verify steps
    phase_distribution: Dict[str, float]
    pattern_summary: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_steps": self.total_steps,
            "total_tokens": self.total_tokens,
            "verification_count": self.verification_count,
            "backtrack_count": self.backtrack_count,
            "self_correction_count": self.self_correction_count,
            "planning_count": self.planning_count,
            "calculation_count": self.calculation_count,
            "reflection_count": self.reflection_count,
            "conclusion_count": self.conclusion_count,
            "exploration_count": self.exploration_count,
            "reasoning_depth": self.reasoning_depth,
            "avg_confidence": self.avg_confidence,
            "min_confidence": self.min_confidence,
            "max_confidence": self.max_confidence,
            "confidence_trend": self.confidence_trend,
            "token_efficiency": self.token_efficiency,
            "longest_step_tokens": self.longest_step_tokens,
            "shortest_step_tokens": self.shortest_step_tokens,
            "verification_loops": self.verification_loops,
            "phase_distribution": self.phase_distribution,
            "pattern_summary": self.pattern_summary,
        }


def _count_type(steps: List[ReasoningStep], step_type: StepType) -> int:
    return sum(1 for s in steps if s.step_type == step_type)


def _compute_depth(steps: List[ReasoningStep]) -> int:
    """
    Compute reasoning depth: longest chain of dependent reasoning steps.
    A dependency exists when a step builds on the previous one
    (heuristic: consecutive non-verification steps in same "thread").
    """
    if not steps:
        return 0
    max_depth = 1
    current_depth = 1
    for i in range(1, len(steps)):
        prev = steps[i - 1]
        curr = steps[i]
        # Consider it a continuation if the step types build on each other
        build_pairs = {
            (StepType.PLANNING, StepType.CALCULATION),
            (StepType.CALCULATION, StepType.CALCULATION),
            (StepType.CALCULATION, StepType.VERIFICATION),
            (StepType.EXPLORATION, StepType.CALCULATION),
            (StepType.REFLECTION, StepType.SELF_CORRECTION),
            (StepType.SELF_CORRECTION, StepType.CALCULATION),
        }
        if (prev.step_type, curr.step_type) in build_pairs:
            current_depth += 1
            max_depth = max(max_depth, current_depth)
        elif curr.step_type == StepType.VERIFICATION:
            # Verification doesn't break depth
            current_depth += 1
            max_depth = max(max_depth, current_depth)
        else:
            current_depth = 1
    return max_depth


def _count_verification_loops(steps: List[ReasoningStep]) -> int:
    """Count sequences of 2+ consecutive verification steps."""
    loops = 0
    in_loop = False
    for s in steps:
        if s.step_type == StepType.VERIFICATION:
            if in_loop:
                loops += 1
            in_loop = True
        else:
            in_loop = False
    return loops


def _confidence_trend(steps: List[ReasoningStep]) -> str:
    """Determine the overall trend in confidence across steps."""
    if len(steps) < 3:
        return "stable"
    confs = [s.confidence for s in steps]
    first_half = sum(confs[: len(confs) // 2]) / (len(confs) // 2)
    second_half = sum(confs[len(confs) // 2 :]) / (len(confs) - len(confs) // 2)
    diff = second_half - first_half
    # Also check volatility
    diffs = [abs(confs[i] - confs[i - 1]) for i in range(1, len(confs))]
    avg_diff = sum(diffs) / len(diffs)

    if avg_diff > 0.2:
        return "volatile"
    if diff > 0.1:
        return "increasing"
    if diff < -0.1:
        return "decreasing"
    return "stable"


def _generate_summary(result: "AnalysisResult") -> str:
    """Generate a human-readable summary of the analysis."""
    parts = []
    parts.append(f"Chain has {result.total_steps} steps with ~{result.total_tokens} tokens.")

    if result.verification_count > 0:
        parts.append(f"Model verified its work {result.verification_count} time(s).")
    if result.self_correction_count > 0:
        parts.append(f"Detected {result.self_correction_count} self-correction(s).")
    if result.backtrack_count > 0:
        parts.append(f"Backtracked {result.backtrack_count} time(s).")

    parts.append(f"Reasoning depth: {result.reasoning_depth}.")
    parts.append(f"Average confidence: {result.avg_confidence:.0%} ({result.confidence_trend} trend).")
    parts.append(f"Token efficiency: {result.token_efficiency:.0%}.")

    # Characterization
    if result.verification_count >= 3:
        parts.append("Characterization: THOROUGH verifier.")
    elif result.self_correction_count >= 2:
        parts.append("Characterization: Frequent self-corrector.")
    elif result.planning_count >= 2:
        parts.append("Characterization: Careful planner.")
    elif result.total_steps <= 3:
        parts.append("Characterization: Efficient/direct reasoner.")
    else:
        parts.append("Characterization: Standard reasoning pattern.")

    return " ".join(parts)


class PatternAnalyzer:
    """
    Analyze reasoning patterns and compute metrics from a ReasoningChain.

    Usage:
        analyzer = PatternAnalyzer()
        result = analyzer.analyze(chain)
        print(result.to_dict())
    """

    def analyze(self, chain: ReasoningChain) -> AnalysisResult:
        """
        Perform full analysis on a reasoning chain.

        Args:
            chain: Parsed ReasoningChain

        Returns:
            AnalysisResult with all metrics
        """
        steps = chain.steps
        if not steps:
            return AnalysisResult(
                total_steps=0, total_tokens=0,
                verification_count=0, backtrack_count=0,
                self_correction_count=0, planning_count=0,
                calculation_count=0, reflection_count=0,
                conclusion_count=0, exploration_count=0,
                reasoning_depth=0, avg_confidence=0,
                min_confidence=0, max_confidence=0,
                confidence_trend="stable", token_efficiency=0,
                longest_step_tokens=0, shortest_step_tokens=0,
                verification_loops=0,
                phase_distribution={},
                pattern_summary="Empty chain — no reasoning detected.",
            )

        token_counts = [s.token_count for s in steps]
        confidences = [s.confidence for s in steps]

        # Count backtracks: reflection followed by self-correction
        backtrack_count = 0
        for i in range(1, len(steps)):
            if steps[i].step_type == StepType.SELF_CORRECTION:
                backtrack_count += 1
            elif (steps[i - 1].step_type == StepType.REFLECTION and
                  steps[i].step_type in (StepType.CALCULATION, StepType.PLANNING)):
                backtrack_count += 1

        # Phase distribution
        type_counts = {}
        for s in steps:
            type_counts[s.step_type.value] = type_counts.get(s.step_type.value, 0) + 1
        total = len(steps)
        phase_dist = {k: v / total * 100 for k, v in type_counts.items()}

        # Token efficiency: non-verification tokens / total
        non_verify_tokens = sum(
            s.token_count for s in steps
            if s.step_type not in (StepType.VERIFICATION, StepType.REFLECTION)
        )
        total_tokens = sum(token_counts) or 1
        token_eff = non_verify_tokens / total_tokens

        result = AnalysisResult(
            total_steps=len(steps),
            total_tokens=total_tokens,
            verification_count=_count_type(steps, StepType.VERIFICATION),
            backtrack_count=backtrack_count,
            self_correction_count=_count_type(steps, StepType.SELF_CORRECTION),
            planning_count=_count_type(steps, StepType.PLANNING),
            calculation_count=_count_type(steps, StepType.CALCULATION),
            reflection_count=_count_type(steps, StepType.REFLECTION),
            conclusion_count=_count_type(steps, StepType.CONCLUSION),
            exploration_count=_count_type(steps, StepType.EXPLORATION),
            reasoning_depth=_compute_depth(steps),
            avg_confidence=sum(confidences) / len(confidences),
            min_confidence=min(confidences),
            max_confidence=max(confidences),
            confidence_trend=_confidence_trend(steps),
            token_efficiency=token_eff,
            longest_step_tokens=max(token_counts),
            shortest_step_tokens=min(token_counts),
            verification_loops=_count_verification_loops(steps),
            phase_distribution=phase_dist,
            pattern_summary="",  # filled below
        )
        result.pattern_summary = _generate_summary(result)
        return result
