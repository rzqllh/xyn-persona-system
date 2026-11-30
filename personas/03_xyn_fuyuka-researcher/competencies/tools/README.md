# Evidence ledger checker

`evidence_ledger.py` is an original XYN, standard-library-only structural checker for a Fuyuka research note and its source ledger. It runs offline and exits `0` (no errors), `1` (errors found) or `2` (unreadable or unparseable input). It checks structure and labels, not whether a source genuinely supports a claim; that judgment stays with Rinne's independent review.

## Usage

```
py -3.13 evidence_ledger.py <note.md> --ledger <ledger.json|ledger.md> [--json]
```

`--json` emits a single JSON object with `counts`, `errors`, `warnings` and `pass`. On an unreadable input it emits `{"error": ..., "pass": false}` and exits `2`.

## Inputs

**Note** (markdown). Claims are `CLAIM:` blocks or a Markdown table whose header contains `claim` and `source`. Contradictions are `CONTRADICTION:` blocks or a table whose header contains `contradiction`, `claims` and `status`. The source ledger may live in the same file (its table is detected by header) or a separate file.

`CLAIM:` block fields (`key: value`; indented lines continue the value):

```
CLAIM: C-01
claim: v2.4 release announces network-backed export
source: S-01, S-02
confidence: high
state: Observed
locator: repo@a18:CHANGELOG.md#2.4
contradicts: C-04
resolution: K-01
```

`CONTRADICTION:` block fields: `claims` (exactly two claim IDs), `status` (`open`/`resolved`), optional `test` (discriminating test; required advice for `open`), optional `resolution`.

**Ledger** (JSON or Markdown table). JSON may be a list or `{"sources": [...]}`. Each source needs `id`, `type` (`primary`/`secondary`), `locator`, `date`, `accessed`; `title` and `license`/`auth` are recommended. Markdown rows must have `id` and `locator` headers plus the other fields.

## Rules

| Code | Severity | Detects |
|---|---|---|
| `SRC-001` | error | source type not `primary`/`secondary` |
| `SRC-002` | error | duplicate source id |
| `SRC-003` | error | missing or malformed `date` or `accessed` (expects a `YYYY-MM-DD`-like date) |
| `SRC-004` | error | missing source locator |
| `CLAIM-001` | error | duplicate claim id |
| `CLAIM-002` | error | claim has no source id |
| `CLAIM-003` | error | claim references an unknown source id |
| `CLAIM-004` | error | confidence not in `{high, medium, low, unknown}` |
| `CLAIM-005` | error | state not in `{Observed, Inference, Proposal, Unknown}` |
| `CLAIM-006` | error | `Observed` claim has no direct locator |
| `CLAIM-007` | warning | high confidence on a time-sensitive claim ("latest", "current", "recent"...) with no date/version |
| `CLAIM-008` | warning | claim has no stable ID |
| `CLAIM-009` | warning | `Observed` locator is not a resolvable path/URL/anchor |
| `CLAIM-010` | warning | `Unknown`-state claim carries confidence other than `unknown` |
| `PRIMARY-EXISTS` | warning | claim is supported only by `secondary` sources while `primary` sources exist in the ledger |
| `CONTRA-001` | error | contradiction does not name exactly two claim ids |
| `CONTRA-002` | error | contradiction status not `open`/`resolved` |
| `CONTRA-003` | error | `contradicts` or a contradiction record references an unknown claim |
| `CONTRA-004` | warning | `open` contradiction has no discriminating test |
| `CONTRA-005` | warning | claims contradict each other (one-way link) but no contradiction record declares it |

A conflict counts as **declared** when two claims name each other via `contradicts:` (or the link is symmetric), or a `K-NN` record/row lists both claim IDs. A one-way `contradicts` with no matching record is `CONTRA-005`.

`PRIMARY-EXISTS` is deliberately a warning: a secondary source can be the owning source for a sub-question the primary does not cover. The point is to confirm rather than default.

## Fixtures

| Note / ledger | Expected |
|---|---|
| `fixtures/fonts-privacy.clean.md` (text + ledger) | `PASS: 0 error(s), 0 warning(s)`, exit `0` |
| `fixtures/toolkitx.table-clean.md` + `fixtures/toolkitx.ledger-clean.json` (table form) | `PASS: 0 error(s), 0 warning(s)`, exit `0` |
| `fixtures/toolkitx.note-defects.md` + `fixtures/toolkitx.ledger-defects.json` | `FAIL: 10 error(s), 7 warning(s)`, exit `1` |

The defective pair exercises every error code and the undeclared-conflict, ephemeral-high-confidence, unresolved-locator, Unknown-with-confidence and primary-only-secondary warnings.

## Limits

- It is structural: a fabricated quote with a real-looking locator passes. Rinne verifies fit.
- It parses the documented `CLAIM:`/`CONTRADICTION:` keys and Markdown tables from one note plus one ledger; it does not resolve IDs across multiple files or fetch any locator.
- `Observed` directness is judged by the presence of a resolver-like locator, not by reading the source.
