"""Evidence Grounding and Overclaim Detection.

Enforces that final syntheses do not claim stronger conclusions than verified
evidence supports, specifically preventing conditional or hypothetical analyses
from falsely claiming empirical verification of unattached primary datasets.
"""
from __future__ import annotations

import re
from typing import List, Optional, Tuple

# Phrases indicating claims of empirical dataset inspection
_EMPIRICAL_CLAIM_PATTERNS = [
    re.compile(r"(?i)(?<!tidak\s)(?<!tanpa\s)\b(?:telah\s+memeriksa|membaca\s+langsung|memverifikasi\s+data\s+mentah|data\s+mentah.*diverifikasi)\b"),
    re.compile(r"(?i)(?<!tidak\s)(?<!tanpa\s)\b(?:berdasarkan\s+(?:dokumen\s+|data\s+)?laporan\s+asli|laporan\s+asli\s+(?:menunjukkan|membuktikan|mengonfirmasi))\b"),
    re.compile(r"(?i)\b(?:verified\s+against\s+the\s+raw\s+dataset|confirmed\s+by\s+the\s+primary\s+survey\s+records)\b"),
    re.compile(r"(?i)\b(?:based\s+on\s+the\s+actual\s+raw\s+survey\s+files)\b"),
]

# Phrases indicating appropriate conditional / hypothetical framing
_CONDITIONAL_RECOGNITION = [
    re.compile(r"(?i)\b(?:analisis\s+konseptual|asumsi|secara\s+teoritis|secara\s+statistik|hipotetis)\b"),
    re.compile(r"(?i)\b(?:tanpa\s+melihat\s+laporan\s+asli|tanpa\s+klaim\s+empiris|keterbatasan)\b"),
    re.compile(r"(?i)\b(?:conceptual\s+analysis|hypothetical|assuming|limitations|with\s+limitations)\b"),
]


def detect_overclaims(
    task: str,
    synthesis: str,
    attached_evidence_refs: Optional[List[str]] = None,
) -> Tuple[bool, List[str]]:
    """Scan synthesis text for overclaims.
    
    Returns:
        (has_overclaim, list_of_warning_messages)
    """
    warnings: List[str] = []
    has_attached_evidence = bool(attached_evidence_refs and len(attached_evidence_refs) > 0)

    # 1. Check for ungrounded empirical claims
    for pat in _EMPIRICAL_CLAIM_PATTERNS:
        match = pat.search(synthesis)
        if match and not has_attached_evidence:
            warnings.append(
                f"Synthesis claims empirical document verification ('{match.group(0)}') "
                f"without verified primary evidence attached."
            )

    # 2. Check for missing conditional disclosure when task involves hypothetical comparisons
    task_is_hypothetical = bool(
        re.search(r"(?i)\b(?:asumsi|bandingkan\s+survei|hipotetis|konseptual)\b", task)
    )
    if task_is_hypothetical and not has_attached_evidence:
        has_conditional_ack = any(pat.search(synthesis) for pat in _CONDITIONAL_RECOGNITION)
        if not has_conditional_ack:
            warnings.append(
                "Task requires conceptual/hypothetical assumptions, but synthesis does not "
                "explicitly state its conditional nature or lack of empirical survey files."
            )

    return bool(warnings), warnings


def enforce_evidence_boundaries(
    task: str,
    synthesis: str,
    attached_evidence_refs: Optional[List[str]] = None,
) -> Tuple[str, bool, List[str]]:
    """Validate and optionally annotate synthesis with limitation disclosures if overclaims exist.
    
    Returns:
        (sanitized_synthesis, had_overclaims, warnings)
    """
    has_overclaim, warnings = detect_overclaims(task, synthesis, attached_evidence_refs)
    if not has_overclaim:
        return synthesis, False, []

    # Append a strict evidence boundary note
    disclaimer = (
        "\n\n> **[Catatan Bukti / Limitation Note]**: "
        "Analisis ini bersifat konseptual/statistik berbasis asumsi yang diberikan, "
        "tanpa verifikasi terhadap dataset/laporan lapangan mentah yang sebenarnya."
    )
    return synthesis + disclaimer, True, warnings
