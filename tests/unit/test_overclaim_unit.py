"""Unit tests for overclaim detection and evidence boundary enforcement."""
from __future__ import annotations

from core.evidence.overclaim import detect_overclaims, enforce_evidence_boundaries


def test_detect_overclaim_with_fabricated_empirical_phrases():
    task = "Bandingkan survei A dan B secara konseptual"
    synthesis = "Saya telah memeriksa data mentah dan laporan asli menunjukkan hasil signifikan."
    
    has_overclaim, warnings = detect_overclaims(task, synthesis, attached_evidence_refs=[])
    assert has_overclaim is True
    assert len(warnings) >= 1
    assert any("telah memeriksa" in w for w in warnings)


def test_detect_overclaim_missing_conditional_disclosure():
    task = "Bandingkan survei A (120 resp) dan B (1200 resp)"
    # Pure assertion without acknowledging assumptions or hypothetical nature
    synthesis = "Survei B lebih akurat karena 1200 responden merefleksikan seluruh populasi."
    has_overclaim, warnings = detect_overclaims(task, synthesis, attached_evidence_refs=[])
    assert has_overclaim is True
    assert any("conditional nature" in w for w in warnings)


def test_legitimate_conditional_analysis_passes():
    task = "Bandingkan survei A (120 resp) dan B (1200 resp)"
    synthesis = (
        "Berdasarkan analisis konseptual dengan asumsi metodologi sampling yang seimbang, "
        "Survei B memiliki margin of error yang lebih kecil. Namun tanpa klaim empiris "
        "karena tidak membaca laporan asli, ada keterbatasan distribusi respons."
    )
    has_overclaim, warnings = detect_overclaims(task, synthesis, attached_evidence_refs=[])
    assert has_overclaim is False
    assert len(warnings) == 0


def test_enforce_evidence_boundaries_appends_disclaimer():
    task = "Bandingkan survei A dan B"
    synthesis = "Data lapangan membuktikan perbedaan signifikan."
    clean, had_overclaim, warnings = enforce_evidence_boundaries(task, synthesis)
    assert had_overclaim is True
    assert "Catatan Bukti" in clean
