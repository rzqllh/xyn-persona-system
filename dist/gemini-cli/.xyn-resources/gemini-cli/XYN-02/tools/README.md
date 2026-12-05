# Spec linter

`spec_lint.py` is an original XYN, standard-library-only structural checker for Yukari requirement specs. It runs offline and exits `0` (no errors), `1` (errors found) or `2` (unreadable file). It does not judge correctness, feasibility or acceptance; only structure.

## Input format

Markdown with a requirement table whose header contains `ID | Source | Priority | Rule | Acceptance` (extra columns allowed). Priority values are `Required`, `Next`, `Deferred`, `Out`. Acceptance criteria are Gherkin blocks under an `AC-NN` heading, linked to requirements in at least one direction: the requirement's `Acceptance` cell names `AC-NN`, or the criterion names `R-NN`. Open decisions are `OD-N` (table row or heading); exclusions are `EX-NN`.

## Rules

| Code | Severity | Detects |
|---|---|---|
| `SPEC-001` | error | neither requirement rows nor `AC-NN` blocks found |
| `ID-002` | error | duplicate requirement ID |
| `REQ-002` | error | requirement without a source (an unsourced row is a proposal) |
| `REQ-003` | error | priority outside Required/Next/Deferred/Out |
| `REQ-004` | error | empty rule cell |
| `REQ-005` | error | empty acceptance cell |
| `REQ-006` | error | `Required` row acceptance names no `AC-NN` |
| `REQ-007` | error | row references an undefined `OD-N` |
| `NFR-001` | error | quality word (fast, reliable, secure, intuitive, ...) on a `Required` row without a metric/load/window and a measured acceptance |
| `AC-001` | error | criterion not linked to any `R-NN` in either direction |
| `AC-002` | error | missing or empty `Given`/`When`/`Then` step |
| `LINK-002` | error | criterion links an undefined requirement |
| `LINK-003` | warning | no requirement acceptance cell references this criterion |
| `LINK-004` | error | acceptance cell references an undefined `AC-NN` |
| `OD-001` | warning | open decision not referenced by any rule/acceptance cell |
| `OD-002` | error | open decision row lacks owner or impact/expiry fields |

## Usage

```
$env:PYTHONDONTWRITEBYTECODE=1
py -3.13 spec_lint.py fixtures/refund-approval.good.md
py -3.13 spec_lint.py fixtures/refund-approval.defects.md --json
```

## Fixtures

| File | Expected |
|---|---|
| `fixtures/refund-approval.good.md` | `PASS: 0 error(s), 0 warning(s)`, exit `0` |
| `fixtures/refund-approval.defects.md` | `FAIL: 7 error(s), 1 warning(s)`, exit `1`; duplicate `R-01`, unmeasured `quickly`, invalid priority `Must`, empty source, dangling `AC-02`, unknown `R-42`, empty `OD-1` owner/impact |

Observed run (2026-11-30, `py -3.13`):

```
PASS: 0 error(s), 0 warning(s) in ...fixtures/refund-approval.good.md
FAIL: 7 error(s), 1 warning(s) in ...fixtures/refund-approval.defects.md
```

Limits: the linter parses a fixed ID scheme and English Gherkin keywords; it does not resolve links across multiple files, read non-Markdown sources, or replace Rinne's independent review.
