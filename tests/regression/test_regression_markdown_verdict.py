"""Regression test: Markdown-wrapped PASS_WITH_LIMITATIONS verdict parsing.

In earlier versions, a stricter regex failed to match verdicts wrapped in Markdown,
marking legitimate passing evaluations as NOT_TESTED.
"""
from __future__ import annotations

from core.qa.verdict import Verdict, explicit_qa_verdict, qa_has_reasoning


def test_markdown_wrapped_pass_with_limitations_recognized():
    reviewer_output = (
        "## Evaluasi Independen\n\n"
        "Analisis perbandingan sudah mencakup pertimbangan ukuran sampel dan margin of error. "
        "Karena tidak ada dataset empiris mentah yang disertakan, kesimpulan tetap valid "
        "sebagai penalaran konseptual bersyarat.\n\n"
        "**VERDICT:** **PASS_WITH_LIMITATIONS**\n"
    )

    verdict = explicit_qa_verdict(reviewer_output)
    assert verdict == "PASS_WITH_LIMITATIONS"
    assert verdict != "NOT_TESTED"
    assert qa_has_reasoning(reviewer_output, verdict) is True


def test_triple_hash_verdict_recognized():
    reviewer_output = (
        "Pengujian telah dilakukan secara menyeluruh terhadap semua batasan sistem.\n\n"
        "### Verdict: PASS\n"
    )
    verdict = explicit_qa_verdict(reviewer_output)
    assert verdict == "PASS"
