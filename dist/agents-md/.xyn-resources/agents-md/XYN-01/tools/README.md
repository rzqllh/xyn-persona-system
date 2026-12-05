# Dispatch plan linter

`dispatch_plan_lint.py` is an original XYN, standard-library-only validator for a routing / reconciliation plan JSON. It runs offline, resolves personas through the same registry the runtime uses (`core/routing/roster.py`), and judges structure and governance rules only. It does not judge whether a deliverable is *correct* — that is the reviewer's job — and it is not a substitute for Rinne's independent QA.

Exit codes: `0` no errors, `1` errors found, `2` unreadable/malformed plan or roster.

## Usage

```
$env:PYTHONDONTWRITEBYTECODE=1
py -3.13 dispatch_plan_lint.py fixtures/retry-import.clean.json
py -3.13 dispatch_plan_lint.py fixtures/retry-import.defects.json --json
```

The repo root is auto-detected from the script's location (looks for `core/routing/roster.py` and `personas/registry.json`). For a different root, pass `--repo <path>`.

## Plan shape

```jsonc
{
  "task": { "id": "...", "tier": "TIER_2_FEATURE", "reviewer_status": "CANONICAL" },
  "waves": [
    {
      "id": "W0-spec",
      "lead": "yukari",                     // canonical handle / slug / id / first name
      "support": ["kotone"],                // <= 2, distinct
      "deliverables": [
        {
          "id": "D0-requirements",
          "maker": "yukari",
          "artifact": "docs/requirements.md@r1",
          "reviewer": "rinne",              // must equal get_reviewer_for(maker)
          "reviewer_status": "CANONICAL",   // or PROVISIONAL (warned)
          "verdict": "PASS",                // see taxonomy
          "reason": "..."                   // required unless PASS / PASS_WITH_LIMITATIONS
        }
      ],
      "execution": [
        { "node": "D0-requirements", "mode": "NATIVE",
          "child_thread_id": "01a9...", "trace_path": "traces/W0.json" }
      ]
    }
  ],
  "reconciliations": [
    { "deliverable": "D0-requirements", "reviewer": "rinne", "verdict": "PASS", "reason": "..." }
  ],
  "gate": { "status": "BOUNCE", "target_chain": "1C", "reason": "..." }
}
```

Persona fields accept any spelling `roster.normalize_profile_id` accepts (handle, stable id like `xyn-05-be`, slug, first name). Bounds: one lead per wave, up to two support, no duplicate persona per wave, max depth 2 is a runtime property (the linter bounds concurrency, not depth). `execution` and `reviewer_status` may also appear at the plan root or on a wave.

## Rules

| Code | Severity | Detects |
|---|---|---|
| `SCHEMA-001…010` | error | root not an object; `waves`/`support`/`deliverables`/`execution`/`reconciliation` wrong type; missing wave id |
| `WAVE-001` | error | wave has no lead |
| `WAVE-003` | error | duplicate wave id |
| `WAVE-SUPPORT-COUNT` | error | more than 2 support specialists |
| `WAVE-TOO-MANY` | error | more than one lead + two support personas |
| `WAVE-DUPLICATE` | error | same persona twice in a wave |
| `WAVE-LEAD-COUNT` | error | `extra_leads` present (one lead per wave) |
| `WAVE-MAKER-NOT-MEMBER` | error | a deliverable's maker is not a member of its wave |
| `PERSONA-001/002` | error | lead / support not canonical (`'lead'` placeholder included) |
| `DELIVERABLE-001` | error | maker not canonical |
| `DELIVERABLE-002` | error | reconciliation names an undefined or duplicate deliverable |
| `CHECKER-001` | error | reviewer ≠ `get_reviewer_for(maker)` |
| `CHECKER-002` | error | maker reviews their own deliverable |
| `CHECKER-IS-WAVE-MEMBER` | error | wave support (a maker) used as the checker |
| `CHECKER-003` | error | reviewer not canonical |
| `VERDICT-001` | error | verdict outside `PASS / PASS_WITH_LIMITATIONS / FAIL / BLOCKED / NOT_TESTED` |
| `VERDICT-002` | error | `FAIL / BLOCKED / NOT_TESTED` without a non-empty reason |
| `EXEC-001` | error | `NATIVE` without `child_thread_id` |
| `EXEC-002` | error | `NATIVE` without `trace_path` |
| `EXEC-003` | error | mode outside `NATIVE / DIRECT_PROFILE / ASSISTED / NOT_VERIFIED` |
| `REVIEWER-STATUS-001` | warning | reviewer mapping `PROVISIONAL` (D-5 unresolved) — surfaced, not resolved |
| `REVIEWER-STATUS-002` | error | `reviewer_status` value not `CANONICAL` / `PROVISIONAL` |

All rules fail closed. A reviewer that happens to be a documented D-5 candidate under a PROVISIONAL mapping (e.g. Reika reviewing Rinne) does **not** count as a clean pass: the linter emits `REVIEWER-STATUS-001`. The mapping itself is not changed.

## Fixtures

| File | Expected |
|---|---|
| `fixtures/retry-import.clean.json` | `PASS: 0 error(s), 1 warning(s)` (one PROVISIONAL D-5 surface), exit `0` |
| `fixtures/retry-import.defects.json` | `FAIL: 14 error(s), 0 warning(s)`, exit `1`; 3 support in one wave, self-review, wrong reviewer, wave-member checker, `FAIL`/`NOT_TESTED` without reason, maker outside wave, `NATIVE` without trace path, out-of-taxonomy verdict `MAYBE` |

Observed runs are recorded verbatim in `../PROVENANCE.md` under **Executed evidence**.

## Limits

- Validates one plan file; it does not follow artifact paths, check that a revision exists, or read traces.
- `child_thread_id` / `trace_path` are checked for presence only. A non-empty fabricated trace still passes — resolving that is the reviewer's and the controller's evidence discipline, not a structural check.
- Vocabulary is the canonical roster; invented specialists or extra reviewer roles are rejected by design.