"""
chain_parser.py — Parse reasoning chains from LLM outputs.

Supports MiMo (<think>...</think> + </think>), DeepSeek-R1 (<think>...</think>),
QwQ (<think>...</think>), and custom delimiter formats.
"""

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Dict, Any


class StepType(Enum):
    """Classification of reasoning step types."""
    PLANNING = "planning"
    CALCULATION = "calculation"
    VERIFICATION = "verification"
    REFLECTION = "reflection"
    CONCLUSION = "conclusion"
    EXPLORATION = "exploration"
    SELF_CORRECTION = "self_correction"
    UNKNOWN = "unknown"


@dataclass
class ReasoningStep:
    """A single step in a reasoning chain."""
    index: int
    content: str
    step_type: StepType
    confidence: float = 0.5  # 0.0 to 1.0
    parent_index: Optional[int] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def token_count(self) -> int:
        return len(self.content.split())


@dataclass
class ReasoningChain:
    """A complete reasoning chain parsed from model output."""
    model_type: str
    raw_text: str
    steps: List[ReasoningStep] = field(default_factory=list)
    final_answer: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    @property
    def total_steps(self) -> int:
        return len(self.steps)

    @property
    def total_tokens(self) -> int:
        return sum(s.token_count for s in self.steps)


# ── Model-specific delimiter configs ──────────────────────────────────────────

MODEL_CONFIGS: Dict[str, Dict[str, Any]] = {
    "mimo": {
        "block_patterns": [
            r"<think>(.*?)</think>",
            r"</think>(.*?)</think>",
            r"</think>(.*?)</think>",
        ],
        "answer_pattern": r"(?<=</think>\s*)(?!<think>)(.+?)$",
        "single_line": r"<think>(.*?)</think>",
    },
    "deepseek": {
        "block_patterns": [
            r"<think>(.*?)</think>",
        ],
        "answer_pattern": r"(?<=</think>\s*)(.+?)$",
        "single_line": r"<think>(.*?)</think>",
    },
    "qwq": {
        "block_patterns": [
            r"<think>(.*?)</think>",
        ],
        "answer_pattern": r"(?<=</think>\s*)(.+?)$",
        "single_line": r"<think>(.*?)</think>",
    },
}


# ── Step classification ──────────────────────────────────────────────────────

_PLANNING_KEYWORDS = [
    "plan", "strategy", "approach", "break down", "step 1", "first",
    "let me think", "i need to", "i'll", "decompose", "outline",
    "goal", "objective", "here's how",
]

_CALCULATION_KEYWORDS = [
    "calculate", "compute", "multiply", "add", "subtract", "divide",
    "equals", "result", "sum", "product", "=", "therefore",
    "derivative", "integral", "solve", "evaluate", "simplify",
]

_VERIFICATION_KEYWORDS = [
    "verify", "check", "confirm", "correct", "valid", "double-check",
    "substitute back", "plug in", "test", "validate", "✓", "✗",
    "let me verify", "let me check", "make sure", "recheck",
]

_REFLECTION_KEYWORDS = [
    "however", "wait", "actually", "on second thought", "reconsider",
    "but", "although", "i think i made", "mistake", "wrong",
    "let me reconsider", "rethinking", "hmm",
]

_SELF_CORRECTION_KEYWORDS = [
    "that's wrong", "incorrect", "mistake", "error", "fix",
    "let me redo", "start over", "that doesn't work", "oops",
    "wrong approach", "backtrack", "correction",
]

_CONCLUSION_KEYWORDS = [
    "final answer", "in conclusion", "therefore", "the answer is",
    "so the answer", "result is", "thus", "hence", "to summarize",
]


def _classify_step(text: str) -> StepType:
    """Classify a reasoning step by its content."""
    text_lower = text.lower().strip()

    # Check for self-correction first (highest priority)
    for kw in _SELF_CORRECTION_KEYWORDS:
        if kw in text_lower:
            return StepType.SELF_CORRECTION

    # Check verification
    for kw in _VERIFICATION_KEYWORDS:
        if kw in text_lower:
            return StepType.VERIFICATION

    # Check reflection
    for kw in _REFLECTION_KEYWORDS:
        if kw in text_lower:
            return StepType.REFLECTION

    # Check conclusion
    for kw in _CONCLUSION_KEYWORDS:
        if kw in text_lower:
            return StepType.CONCLUSION

    # Check calculation
    for kw in _CALCULATION_KEYWORDS:
        if kw in text_lower:
            return StepType.CALCULATION

    # Check planning
    for kw in _PLANNING_KEYWORDS:
        if kw in text_lower:
            return StepType.PLANNING

    # Default
    if len(text_lower) > 20:
        return StepType.EXPLORATION
    return StepType.UNKNOWN


def _estimate_confidence(text: str) -> float:
    """Heuristic confidence estimation from text signals."""
    score = 0.5
    text_lower = text.lower()

    # Positive signals
    if any(w in text_lower for w in ["✓", "confirmed", "correct", "verified"]):
        score += 0.3
    if any(w in text_lower for w in ["definitely", "certainly", "clearly"]):
        score += 0.15
    if any(w in text_lower for w in ["easy", "straightforward", "obvious"]):
        score += 0.1

    # Negative signals
    if any(w in text_lower for w in ["uncertain", "not sure", "maybe", "perhaps"]):
        score -= 0.2
    if any(w in text_lower for w in ["hmm", "wait", "actually"]):
        score -= 0.1
    if any(w in text_lower for w in ["wrong", "mistake", "error", "incorrect"]):
        score -= 0.25

    return max(0.05, min(0.99, score))


def _split_into_sentences(text: str) -> List[str]:
    """Split text into reasoning sentences/segments."""
    # Split on double newlines first (paragraphs), then on sentence boundaries
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    result = []
    for para in paragraphs:
        if len(para) < 200:
            result.append(para)
        else:
            # Split long paragraphs on sentence boundaries
            sentences = re.split(r"(?<=[.!?])\s+", para)
            # Merge very short sentences
            merged = []
            buf = ""
            for s in sentences:
                if len(buf) + len(s) < 150:
                    buf = (buf + " " + s).strip()
                else:
                    if buf:
                        merged.append(buf)
                    buf = s
            if buf:
                merged.append(buf)
            result.extend(merged)
    return result


class ReasoningChainParser:
    """
    Parse reasoning chains from LLM output text.

    Supports multiple model formats and auto-detects the format if not specified.

    Usage:
        parser = ReasoningChainParser(model_type="mimo")
        chain = parser.parse(raw_output_text)
    """

    def __init__(self, model_type: str = "auto", custom_delimiters: Optional[Dict[str, str]] = None):
        """
        Args:
            model_type: One of 'mimo', 'deepseek', 'qwq', 'auto', or 'custom'
            custom_delimiters: Dict with 'open' and 'close' keys for custom format
        """
        self.model_type = model_type
        self.custom_delimiters = custom_delimiters or {}

    def detect_model(self, text: str) -> str:
        """Auto-detect the model format from the text."""
        if "</think>" in text and "</think>" in text:
            return "mimo"
        if "</think>" in text:
            # Could be deepseek or qwq — try to distinguish
            if re.search(r"</think>.*</think>", text, re.DOTALL):
                return "mimo"
            return "deepseek"
        return "unknown"

    def parse(self, text: str) -> ReasoningChain:
        """
        Parse a raw model output into a structured ReasoningChain.

        Args:
            text: Raw model output containing reasoning blocks

        Returns:
            ReasoningChain with extracted and classified steps
        """
        model_type = self.model_type
        if model_type == "auto":
            model_type = self.detect_model(text)

        # Extract reasoning blocks
        blocks = self._extract_blocks(text, model_type)
        final_answer = self._extract_answer(text, model_type)

        # Parse blocks into steps
        steps = []
        step_index = 0
        for block_text in blocks:
            segments = _split_into_sentences(block_text)
            for seg in segments:
                if len(seg.strip()) < 5:
                    continue
                step_type = _classify_step(seg)
                confidence = _estimate_confidence(seg)
                step = ReasoningStep(
                    index=step_index,
                    content=seg.strip(),
                    step_type=step_type,
                    confidence=confidence,
                    metadata={"source_block": block_text[:50]},
                )
                steps.append(step)
                step_index += 1

        # If no blocks found, try line-by-line parsing
        if not steps:
            steps = self._fallback_parse(text)

        chain = ReasoningChain(
            model_type=model_type,
            raw_text=text,
            steps=steps,
            final_answer=final_answer,
            metadata={
                "total_blocks": len(blocks),
                "parser_version": "1.0.0",
            },
        )
        return chain

    def _extract_blocks(self, text: str, model_type: str) -> List[str]:
        """Extract reasoning blocks based on model format."""
        blocks = []

        if model_type == "mimo":
            # MiMo uses <think>...</think> and </think>...</think>
            for pattern in [r"<think>(.*?)</think>", r"</think>(.*?)</think>", r"</think>(.*?)</think>"]:
                for match in re.finditer(pattern, text, re.DOTALL):
                    content = match.group(1).strip()
                    if content:
                        blocks.append(content)
            # Order blocks by position in text
            if not blocks:
                # Try single-line think tags
                for match in re.finditer(r"<think>(.*?)</think>", text, re.DOTALL):
                    content = match.group(1).strip()
                    if content:
                        blocks.append(content)

        elif model_type in ("deepseek", "qwq"):
            for match in re.finditer(r"<think>(.*?)</think>", text, re.DOTALL):
                content = match.group(1).strip()
                if content:
                    blocks.append(content)

        elif model_type == "custom" and self.custom_delimiters:
            open_d = re.escape(self.custom_delimiters.get("open", "<think>"))
            close_d = re.escape(self.custom_delimiters.get("close", "</think>"))
            for match in re.finditer(f"{open_d}(.*?){close_d}", text, re.DOTALL):
                content = match.group(1).strip()
                if content:
                    blocks.append(content)

        else:
            # Fallback: try all known patterns
            for pattern in [
                r"<think>(.*?)</think>", r"</think>(.*?)</think>",
                r"</think>(.*?)</think>", r"<think>(.*?)</think>",
            ]:
                for match in re.finditer(pattern, text, re.DOTALL):
                    content = match.group(1).strip()
                    if content:
                        blocks.append(content)

        return blocks

    def _extract_answer(self, text: str, model_type: str) -> str:
        """Extract the final answer from the text (after reasoning blocks)."""
        # Remove all reasoning blocks
        cleaned = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
        cleaned = re.sub(r"</think>.*?</think>", "", cleaned, flags=re.DOTALL)
        cleaned = re.sub(r"</think>.*?</think>", "", cleaned, flags=re.DOTALL)
        cleaned = re.sub(r"<think>.*?</think>", "", cleaned, flags=re.DOTALL)
        return cleaned.strip()

    def _fallback_parse(self, text: str) -> List[ReasoningStep]:
        """Line-by-line fallback when no structured blocks are found."""
        steps = []
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        for i, line in enumerate(lines):
            if len(line) < 10:
                continue
            step_type = _classify_step(line)
            confidence = _estimate_confidence(line)
            steps.append(ReasoningStep(
                index=i,
                content=line,
                step_type=step_type,
                confidence=confidence,
            ))
        return steps
