"""Unit tests for QA verdict parsing, markdown resilience, and rationale checking."""
from __future__ import annotations

import pytest
from core.qa.verdict import QAResponse, Verdict, explicit_qa_verdict, qa_has_reasoning


@pytest.mark.parametrize(
    "raw_text,expected",
    [
        ("Analisis lengkap.\nVERDICT: PASS", "PASS"),
        ("Penjelasan detail.\nVERDICT: PASS_WITH_LIMITATIONS", "PASS_WITH_LIMITATIONS"),
        ("Ada error fatal.\nVERDICT: FAIL", "FAIL"),
        ("Belum bisa dieksekusi.\nVERDICT: NOT_TESTED", "NOT_TESTED"),
        ("Terkunci keamanan.\nVERDICT: BLOCKED", "BLOCKED"),
        # Markdown variations
        ("Catatan review...\n**VERDICT:** PASS", "PASS"),
        ("Catatan review...\n### Verdict: PASS_WITH_LIMITATIONS", "PASS_WITH_LIMITATIONS"),
        ("Catatan review...\n*Verdict:* `FAIL`", "FAIL"),
        ("Catatan review...\n> VERDICT: NOT_TESTED", "NOT_TESTED"),
        ("Catatan review...\n**Verdict:** **BLOCKED**", "BLOCKED"),
        # Case insensitivity
        ("Review selesai.\nverdict: pass_with_limitations", "PASS_WITH_LIMITATIONS"),
        ("Review selesai.\nVerdict: Fail", "FAIL"),
    ],
)
def test_explicit_qa_verdict_parsing(raw_text: str, expected: str):
    assert explicit_qa_verdict(raw_text) == expected


def test_explicit_qa_verdict_unparseable():
    assert explicit_qa_verdict("Jawaban ini bagus sekali tapi tidak ada token verdict.") is None
    assert explicit_qa_verdict("") is None


def test_qa_has_reasoning():
    good = (
        "Secara metodologis asumsi sudah tepat, namun ada keterbatasan pada ukuran sampel.\n"
        "VERDICT: PASS_WITH_LIMITATIONS"
    )
    assert qa_has_reasoning(good, "PASS_WITH_LIMITATIONS")

    too_short = "OK.\nVERDICT: PASS"
    assert not qa_has_reasoning(too_short, "PASS")


def test_qa_response_dataclass():
    text = (
        "Metodologi sampling dan batasan hipotesis sudah dijelaskan dengan baik.\n"
        "VERDICT: PASS"
    )
    res = QAResponse.from_text(text, "13_xyn_rinne-tester")
    assert res.verdict == Verdict.PASS
    assert res.reviewer == "13_xyn_rinne-tester"
    assert res.has_reasoning is True
    assert res.is_passing is True

    fail_text = "Data tidak memadai sama sekali.\nVERDICT: FAIL"
    res_fail = QAResponse.from_text(fail_text, "13_xyn_rinne-tester")
    assert res_fail.verdict == Verdict.FAIL
    assert res_fail.is_passing is False
