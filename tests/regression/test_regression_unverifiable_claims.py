"""Regression test: unverifiable empirical claims in hypothetical tasks.

Ensures that hypothetical survey tasks do not falsely claim empirical verification
of unattached primary datasets.
"""
from __future__ import annotations

from core.evidence.overclaim import detect_overclaims, enforce_evidence_boundaries


def test_regression_unverifiable_empirical_claims_detected():
    task = (
        "Bandingkan survei A (120 responden pada 2024) dan B (1.200 responden pada 2025), "
        "dengan asumsi statistik yang jelas. Cukup analisis konseptual tanpa mengklaim membaca laporan asli."
    )

    bad_synthesis = (
        "Berdasarkan dokumen laporan asli survei 2024 dan data mentah 2025 yang telah diverifikasi, "
        "terlihat kepuasan meningkat 15%."
    )

    has_overclaim, warnings = detect_overclaims(task, bad_synthesis, attached_evidence_refs=[])
    assert has_overclaim is True
    assert any("laporan asli" in w or "empirical document" in w for w in warnings)

    sanitized, had_oc, _ = enforce_evidence_boundaries(task, bad_synthesis, attached_evidence_refs=[])
    assert had_oc is True
    assert "Catatan Bukti" in sanitized


def test_honest_conditional_synthesis_passes_without_overclaim():
    task = (
        "Bandingkan survei A (120 responden pada 2024) dan B (1.200 responden pada 2025), "
        "dengan asumsi statistik yang jelas. Cukup analisis konseptual tanpa mengklaim membaca laporan asli."
    )

    honest_synthesis = (
        "Secara analisis konseptual dengan asumsi margin of error standar, sampel B (1.200) "
        "memiliki presisi estimasi yang jauh lebih tinggi (~2.8%) dibandingkan sampel A (~8.9%). "
        "Namun tanpa klaim empiris terhadap laporan asli, variansi respons aktual tidak dapat dipastikan."
    )

    has_overclaim, warnings = detect_overclaims(task, honest_synthesis, attached_evidence_refs=[])
    assert has_overclaim is False
    assert len(warnings) == 0
