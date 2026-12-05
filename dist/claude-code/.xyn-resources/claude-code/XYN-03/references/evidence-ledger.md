# Evidence ledger

The ledger is the reviewable record that makes every claim checkable and feeds the deterministic checker. Two artifacts: a **source ledger** and a **claim ledger**, plus **contradiction records**. Keep them in one note file or split source ledger into JSON; the checker accepts either.

## Why a ledger

Prose hides gaps. A quote without a locator, a claim with no source, an `Observed` label backed by a deduction, two conflicting numbers merged into "around X" - all read fine in sentences and fail under structure. The ledger forces the gaps into the open so Rinne reviews evidence, not vibes.

## Source ledger

One entry per source. JSON (object or list, or wrapped in `{"sources": [...]}`):

```json
{
  "sources": [
    {
      "id": "S-01",
      "type": "primary",
      "locator": "repo@a18:CHANGELOG.md#2.4",
      "title": "Toolkit X changelog at v2.4 tag",
      "date": "2026-03-14",
      "accessed": "2026-11-30",
      "license": "MIT (LICENSE)"
    }
  ]
}
```

Markdown table form is also accepted when the header names the fields:

```markdown
| ID | Type | Locator | Title | Date | Accessed | License |
|---|---|---|---|---|---|---|
| S-01 | primary | repo@a18:CHANGELOG.md#2.4 | Toolkit X changelog v2.4 | 2026-03-14 | 2026-11-30 | MIT |
```

Field rules:

| Field | Required | Rule |
|---|---|---|
| `id` | yes | Unique `S-NN` (any stable token works; `S-NN` documented) |
| `type` | yes | `primary` or `secondary` |
| `locator` | yes | Resolvable: `repo@commit:path#anchor`, `url#section`, `doc vX p.N`; not a bare file name |
| `date` | yes | Source's own date/version date |
| `accessed` | yes | When inspected (humans and models both need it) |
| `title` | no | Short label |
| `license`/`auth` | no but recommended | Redistribution/authorization state |

## Claim ledger

Rows (any Markdown table with `claim` and `source` columns) or `CLAIM:` blocks. Block form makes long claims read well:

```markdown
CLAIM: C-01
claim: v2.4 release announces network-backed export
source: S-01
confidence: high
state: Observed
locator: repo@a18:CHANGELOG.md#2.4
contradicts:
resolution:

CLAIM: C-04
claim: offline export works in 2.4
source: S-01
confidence: low
state: Unknown
locator:
contradicts:
resolution:
```

Field rules:

| Field | Required | Rule |
|---|---|---|
| `id` | recommended | Unique `C-NN`; auto-assigned if absent, but stable IDs survive revision better |
| `claim` | yes | One sentence; carry version/date/scope where it drifts |
| `sources` | yes | One or more `S-NN` that resolve in the source ledger (`source:`/`sources:`, comma-separated) |
| `confidence` | yes | `high`, `medium`, `low` or `unknown` (`confidence: medium`) |
| `state` | yes | `Observed`, `Inference`, `Proposal` or `Unknown` (`state: Observed`) |
| `locator` | for `Observed` | Direct locator; an `Observed` claim without one fails the checker |
| `contradicts` | with conflicts | `C-NN` of a claim this one conflicts with |
| `resolution` | with conflicts | `K-NN` of a contradiction record that resolves/declares it |

Row form (header must contain `claim` and `source`):

```markdown
| ID | Claim | Source | Confidence | State | Locator | Contradicts | Resolution |
|---|---|---|---|---|---|---|---|
| C-01 | ... | S-01 | high | Observed | repo@a18:... | | |
```

## Contradiction records

A contradiction is first-class, never a footnote that quietly picks a side.

```markdown
CONTRADICTION: K-01
claims: C-02, C-05
scope test: default branch vs v2.4 tag
status: resolved
resolution: v2.4 lacks offline mode; main-branch feature is unreleased (C-05 wins for "v2.4")
discriminating test:
```

Or a row in a table whose header contains `contradiction` and `claim` (links the involved claims by ID). Status `open` requires a discriminating test and an owner; status `resolved` requires the resolution rule.

For a `contradicts` link to be considered declared, either:

- both claims name each other via `contradicts:`, or
- a `K-NN` record or contradiction row references both claim IDs.

A one-way `contradicts` link with no matching record is reported as a warning, because it usually means the merge was written before the conflict was actually resolved.

## Primary-vs-secondary rule

When a claim is sourced only by `secondary` rows, but the source ledger contains any `primary` source, the checker emits a warning `PRIMARY-EXISTS`. It cannot always know whether that primary actually covers the claim, so this is a prompt to confirm: either cite the primary, or justify in the report why the secondary is the owning source (the primary may not own that sub-question). A justified secondary is allowed; an unjustified one is the exact failure the rule catches.

## Keeping the ledger honest

- One claim per sentence; split compound sentences whose parts have different sources.
- Rewrite a claim when its source changes scope, rather than stretching the old claim to fit.
- When new evidence supersedes a claim, keep the ID and add the replacement link; do not edit the old claim into the new one as if it always said that.
- Obey the checker, not the checker's silence: `PASS` means the structure is valid, not that any source truly supports any claim.
