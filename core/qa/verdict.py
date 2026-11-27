"""QA Verdict Definitions and Parser.

Parses explicit QA verdicts with full tolerance for Markdown formatting wrappers,
extracts reviewer rationale, and enforces structured verdict semantics.
"""
from __future__ import annotations

import enum
import re
from dataclasses import dataclass
from typing import Optional


class Verdict(str, enum.Enum):
    PASS = "PASS"
    PASS_WITH_LIMITATIONS = "PASS_WITH_LIMITATIONS"
    FAIL = "FAIL"
    NOT_TESTED = "NOT_TESTED"
    BLOCKED = "BLOCKED"


_VERDICT_PATTERN = re.compile(
    r"(?i)^\s*[#*_\-`>\s]*\b(?:verdict|vonis)\b[*_`\s]*[:=][*_`\s]*"
    r"\b(PASS_WITH_LIMITATIONS|PASS|FAIL|NOT_TESTED|BLOCKED)\b[*_`\s\.]*$"
)


def explicit_qa_verdict(text: str) -> Optional[str]:
    """Extract an explicit QA verdict token from reviewer output.
    
    Supports:
        VERDICT: PASS
        **VERDICT:** PASS_WITH_LIMITATIONS
        ### Verdict: FAIL
        *Verdict:* NOT_TESTED
        Verdict: BLOCKED
    Rejects:
        - Inline text quotes like 'Fuyuka wrote: VERDICT: PASS'
        - Code blocks or embedded variables
    Returns normalized uppercase string, or None if no explicit verdict found.
    """
    if not text:
        return None
    in_code_block = False
    for line in text.splitlines():
        line_clean = line.strip()
        if line_clean.startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block or not line_clean:
            continue
        match = _VERDICT_PATTERN.match(line_clean)
        if match:
            raw = match.group(1).upper()
            for member in Verdict:
                if raw == member.value:
                    return member.value
    return None


def qa_has_reasoning(text: str, verdict: str) -> bool:
    """Check if reviewer output contains substantive rationale beyond the verdict line."""
    if not text or not verdict:
        return False
    # Remove verdict line and markdown formatting
    lines = [
        line.strip()
        for line in text.splitlines()
        if not re.search(r"(?i)\bverdict\b", line) and line.strip()
    ]
    cleaned = " ".join(lines)
    # Require at least 20 characters of rationale
    return len(cleaned) >= 20


@dataclass(frozen=True)
class QAResponse:
    verdict: Optional[Verdict]
    raw_text: str
    reviewer: str
    has_reasoning: bool
    is_passing: bool

    @classmethod
    def from_text(cls, text: str, reviewer: str) -> QAResponse:
        v_str = explicit_qa_verdict(text)
        verdict = Verdict(v_str) if v_str else None
        reasoning = qa_has_reasoning(text, v_str) if v_str else False
        is_passing = verdict in (Verdict.PASS, Verdict.PASS_WITH_LIMITATIONS) and reasoning
        return cls(
            verdict=verdict,
            raw_text=text,
            reviewer=reviewer,
            has_reasoning=reasoning,
            is_passing=is_passing,
        )
