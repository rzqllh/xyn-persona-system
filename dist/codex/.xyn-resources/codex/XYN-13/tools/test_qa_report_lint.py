"""Self-test for qa_report_lint. Run from the competencies directory:

    py -3.13 -m unittest tools/test_qa_report_lint.py -v
"""
from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qa_report_lint as lint  # noqa: E402

HEADER = "| Criterion | Test | Result | Evidence |\n|---|---|---|---|\n"


def write(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


class ReviewCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "evidence").mkdir()
        (self.root / "evidence" / "c1.log").write_text("command: py -3.13 tests/x.py\nexit: 0\n", encoding="utf-8")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def review(self, verdict: str = "PASS", maker: str = "05_xyn_kanade-backend",
               reviewer: str = "13_xyn_rinne-tester", rows: str = "", extra: str = "") -> Path:
        body = (
            "# Review\n\n"
            f"Maker: `{maker}`\nReviewer: `{reviewer}`\n\n"
            f"VERDICT: {verdict}\n\n"
            f"{HEADER}{rows}\n{extra}"
        )
        return write(self.root / "review.md", body)

    def run_lint(self, path: Path, *flags: str) -> tuple[int, dict, str]:
        out = io.StringIO()
        with redirect_stdout(out):
            code = lint.main([str(path), "--evidence-root", str(self.root), *flags])
        payload = {}
        if "--json" in flags:
            payload = json.loads(out.getvalue())
        return code, payload, out.getvalue()

    def failed_rules(self, payload: dict) -> list[str]:
        return [item["reason"].split(":", 1)[0] for item in payload["checks"] if not item["ok"]]

    def test_clean_review_is_valid(self) -> None:
        rows = "| C1 install exits nonzero | black-box refused install | PASS | `evidence/c1.log` |\n"
        code, payload, _ = self.run_lint(self.review(rows=rows), "--json")
        self.assertEqual(code, 0)
        self.assertTrue(payload["valid"])

    def test_unresolved_evidence_fails(self) -> None:
        rows = "| C1 install exits nonzero | black-box refused install | PASS | `evidence/absent.log` |\n"
        code, payload, _ = self.run_lint(self.review(rows=rows), "--json")
        self.assertEqual(code, 1)
        self.assertIn("row", self.failed_rules(payload))

    def test_empty_pass_evidence_fails(self) -> None:
        rows = "| C1 install exits nonzero | black-box refused install | PASS | |\n"
        code, payload, _ = self.run_lint(self.review(rows=rows), "--json")
        self.assertEqual(code, 1)
        self.assertFalse(payload["valid"])

    def test_invalid_result_token_fails(self) -> None:
        rows = "| C1 install exits nonzero | black-box refused install | ok | `evidence/c1.log` |\n"
        code, payload, _ = self.run_lint(self.review(rows=rows), "--json")
        self.assertEqual(code, 1)
        self.assertIn("row", self.failed_rules(payload))

    def test_missing_test_column_fails(self) -> None:
        rows = "| C1 install exits nonzero |  | PASS | `evidence/c1.log` |\n"
        code, payload, _ = self.run_lint(self.review(rows=rows), "--json")
        self.assertEqual(code, 1)
        self.assertIn("row", self.failed_rules(payload))

    def test_maker_equals_reviewer_fails(self) -> None:
        rows = "| C1 install exits nonzero | black-box refused install | PASS | `evidence/c1.log` |\n"
        code, payload, _ = self.run_lint(
            self.review(maker="13_xyn_rinne-tester", rows=rows), "--json")
        self.assertEqual(code, 1)
        self.assertIn("maker-checker", self.failed_rules(payload))

    def test_verdict_fail_required_when_row_fails(self) -> None:
        rows = "| C1 install exits nonzero | black-box refused install | FAIL | `evidence/c1.log` |\n"
        code, payload, _ = self.run_lint(self.review(verdict="PASS", rows=rows), "--json")
        self.assertEqual(code, 1)
        self.assertIn("verdict-consistent", self.failed_rules(payload))
        code, payload, _ = self.run_lint(self.review(verdict="FAIL", rows=rows), "--json")
        self.assertEqual(code, 0)
        self.assertTrue(payload["valid"])

    def test_not_tested_rules_out_pass(self) -> None:
        rows = "| C1 install exits nonzero | black-box refused install | NOT_TESTED | `evidence/c1.log` |\n"
        code, payload, _ = self.run_lint(self.review(verdict="PASS", rows=rows), "--json")
        self.assertEqual(code, 1)
        self.assertIn("verdict-consistent", self.failed_rules(payload))
        code, _, _ = self.run_lint(self.review(verdict="PASS_WITH_LIMITATIONS", rows=rows), "--json")
        self.assertEqual(code, 0)

    def test_blocked_requires_blocked_or_limitations(self) -> None:
        rows = "| C1 install exits nonzero | black-box refused install | BLOCKED | `evidence/c1.log` |\n"
        code, payload, _ = self.run_lint(self.review(verdict="PASS", rows=rows), "--json")
        self.assertEqual(code, 1)
        self.assertIn("verdict-consistent", self.failed_rules(payload))
        code, _, _ = self.run_lint(self.review(verdict="BLOCKED", rows=rows), "--json")
        self.assertEqual(code, 0)

    def test_inline_command_output_satisfies_evidence(self) -> None:
        rows = (
            "| C1 install exits nonzero | black-box refused install | PASS | command `py -3.13 tests/x.py` exit 1 |\n"
        )
        code, payload, _ = self.run_lint(self.review(rows=rows), "--json")
        self.assertEqual(code, 0, payload)

    def test_table_inside_fence_is_not_parsed(self) -> None:
        inner = "```markdown\n| Criterion | Test | Result | Evidence |\n|---|---|---|---|\n| C9 example | demo | PASS | |\n```\n"
        rows = "| C1 install exits nonzero | black-box refused install | PASS | `evidence/c1.log` |\n"
        code, payload, _ = self.run_lint(self.review(rows=rows, extra=inner), "--json")
        self.assertEqual(code, 0, payload)
        self.assertEqual(len(payload["rows"]), 1)

    def test_fenced_block_with_executed_output_satisfies_evidence(self) -> None:
        rows = "| C1 install exits nonzero | black-box refused install | PASS | block 1 |\n"
        extra = "```text\npy -3.13 tests/x.py\nexit: 1\ninstall refused\n```\n"
        code, _, _ = self.run_lint(self.review(rows=rows, extra=extra), "--json")
        self.assertEqual(code, 0)
        blank = "```text\nno command here\n```\n"
        code, _, _ = self.run_lint(self.review(rows=rows, extra=blank), "--json")
        self.assertEqual(code, 1)

    def test_missing_verdict_line_fails(self) -> None:
        path = write(self.root / "review.md",
                     "Maker: `a`\nReviewer: `b`\n\n" + HEADER +
                     "| C1 install exits nonzero | black-box refused install | PASS | `evidence/c1.log` |\n")
        code, payload, _ = self.run_lint(path, "--json")
        self.assertEqual(code, 1)
        self.assertIn("verdict-present", self.failed_rules(payload))

    def test_consistent_verdict_does_not_mask_a_broken_row(self) -> None:
        rows = "| C1 install exits nonzero | black-box refused install | PASS | `evidence/absent.log` |\n"
        code, payload, _ = self.run_lint(self.review(verdict="PASS", rows=rows), "--json")
        self.assertEqual(code, 1)
        failed = self.failed_rules(payload)
        self.assertIn("row", failed)
        self.assertNotIn("verdict-consistent", failed)

    def test_absolute_evidence_path_fails(self) -> None:
        absolute = (self.root / "evidence" / "c1.log").as_posix()
        rows = f"| C1 install exits nonzero | black-box refused install | PASS | `{absolute}` |\n"
        code, _, _ = self.run_lint(self.review(rows=rows), "--json")
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()