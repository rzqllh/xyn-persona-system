# QA report lint

`qa_report_lint.py` checks that a QA review is internally consistent before it goes to Ritsuka. It validates the review *document*, not the deliverable: a clean lint says the verdict is supported by the matrix and evidence cells, not that the behavior is correct. Use it after the review is written and before handoff.

Standard library only. Python 3.13.

## What it checks

| Rule | Fails when |
|---|---|
| `rows-valid` | Any matrix row is missing, has an empty criterion or empty test, uses a result token outside `PASS`, `FAIL`, `BLOCKED`, `NOT_TESTED`, or has evidence that does not resolve |
| `maker-checker` | `Maker:` and `Reviewer:` fields are missing or name the same persona |
| `verdict-present` | There is no `VERDICT: <token>` line with a canonical token |
| `verdict-consistent` | Any `FAIL` row lacks verdict `FAIL`; any `BLOCKED` row is not `BLOCKED` or `PASS_WITH_LIMITATIONS`; any `NOT_TESTED` row yields `PASS`; or `PASS` appears with no rows / non-PASS rows |

A `PASS` row with an empty evidence cell fails `rows-valid` (there is no separate "empty PASS" exemption: every row needs evidence).

## Review shape

```text
Maker: `05_xyn_kanade-backend`
Reviewer: `13_xyn_rinne-tester`

VERDICT: PASS_WITH_LIMITATIONS

| Criterion | Test | Result | Evidence |
|---|---|---|---|
| C1 refuses an unmanaged conflict | black-box no-force install | PASS | `evidence/c1_refused_exit.log` |
| C4 user-scope parity | isolated profile install | NOT_TESTED | `evidence/c4_scope.log` |
```

- Field names accepted: `Maker:`/`Made by:`/`Author:` and `Reviewer:`/`Reviewed by:`/`Checker:`.
- Result column accepts backticks; `` `PASS` `` normalizes to `PASS`.
- The verdict line accepts `VERDICT: X`, `**VERDICT: X**` or `` VERDICT `X` ``.

## Evidence cells

An evidence cell resolves in one of three ways:

1. A path in backticks such as `` `evidence/c1.log` `` that is a file under `--evidence-root`. Relative paths only; `..` and absolute paths are rejected so evidence cannot point outside the review bundle.
2. `block N` (for example `` `block 1` ``), meaning the Nth fenced block in the review. The block must contain a command line and at least one output line after it.
3. An inline cell that contains the recorded command, such as `` command `py -3.13 tests/x.py` exit 1 ``.

`--evidence-root` is the directory the relative paths are resolved against. Point it at the folder that contains `evidence/` and `receipts/` for the review (in the fixtures, `tools/fixtures`).

## Usage

Run from the competencies directory:

```text
py -3.13 tools/qa_report_lint.py tools/fixtures/clean_review.md --evidence-root tools/fixtures
py -3.13 tools/qa_report_lint.py tools/fixtures/defective_review.md --evidence-root tools/fixtures
py -3.13 tools/qa_report_lint.py tools/fixtures/clean_review.md --evidence-root tools/fixtures --json
```

Exit status is `0` for a valid review and `1` for an invalid one or a missing review file. `--json` prints `{review, verdict, maker, reviewer, valid, checks[], rows[]}`.

## Fixtures

- `fixtures/clean_review.md` is valid: every row resolves, maker and reviewer differ, and the single `NOT_TESTED` row is consistent with `PASS_WITH_LIMITATIONS`.
- `fixtures/defective_review.md` is invalid: it has a self-review (maker equals reviewer), a missing evidence file, an invalid result token and an empty evidence cell, and it claims `PASS`.
- `fixtures/evidence/` and `fixtures/receipts/` hold the log files the fixtures reference. `receipts/synthetic_stale.log` is included to show that a log from another commit is a weak reference; the lint cannot detect staleness, so the reviewer must.

## Self-test

```text
py -3.13 -m unittest tools/test_qa_report_lint.py -v
```

The suite covers row validity, empty PASS evidence, invalid result tokens, missing tests, self-review, the three verdict-consistency branches, inline command evidence, executed fenced blocks, tables inside fences, missing verdict lines and absolute evidence paths.

## Limits

The lint reads structure, not semantics. It cannot tell whether a PASS was honestly observed, whether the evidence file matches the candidate under review, or whether the test actually exercises the criterion. Those remain the reviewer's judgement. Use `xyn/dispatch_gate.py` `_check_qa` as the machine gate for the recorded dispatch; this tool validates the human-facing review document.