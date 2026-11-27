# Phase 0B/0C — Separate Structural Migration, Canon Patch and Governance Repair

## Structural reconciliation — only after verified snapshot

- Enumerate deleted tracked paths against untracked numerical slug paths by stable ID and content similarity. Record source → destination, hash/diff, intended deletions and orphan files.
- Preserve `xyn-01-xyn` through `xyn-21-perf` stable IDs in runtime routing, task ledger and approvals unless a proven requirement demands different identity IDs. Numerical slugs are filesystem aliases.
- Reconcile generators, manifests, registry paths, `tests/` expectations and adapter compilation without blindly rewriting `AGENTS.md`. Treat existing `AGENTS.md` edits as a separate owner approval gate.
- Re-run tests *after* owner approves test execution and knows generated-cache effects. `PYTHONDONTWRITEBYTECODE=1` and pytest options can reduce but not guarantee no writes from tests; run in controlled workspace when appropriate.
- Use targeted staged commits only after reviewing exactly what is included. Never `git add -A` blindly on dirty tree with 454 untracked files.

## Canon alignment — separate patch

- Compare live registry and all source persona files with `canonical/OWNER_CANON_21.json`. Expected **reported** mismatches: 18 fusion trios; 21 surname fields. Recheck actual files before patch.
- Preserve stable IDs and role ownership. Use `display_name = Ritsuka` (not `Ritsuka Xyn`), `surname = null`, `surname_status = UNIDENTIFIED`, `academy_title = XYN` as conceptual target, mapped to existing schema only after examining consumers.
- Change canonical source first, then regenerate target runtime adapters using audited generator; review diff for accidental changes and historical aliases. Do not do blanket textual replacement of `Xyn` or `XYN`.
- Do NOT invent four unresolved fusion percentages, dorm membership or voice-register details that were previously undecided.
- Provenance: each changed field should link to owner decision and reference snapshot.

## Governance hardening — separate patch

- Trace authorization at every irreversible external side-effect call site (not just approval-store definition).
- Ensure independent Rinne QA for all specialist deliverables, including noncoding. Reika audits as required, not self-approval.
- Treat model text/verdict parsing as untrusted; validate strictly and test prompt-injection/format edge cases.
- Do not expand operational AUTONOMY or enable Social Plane tools.

## Commit and rollback discipline

One independently testable scope per change. Report owner-approved patch ID, file list, staged diff, commands, test actuals, independent reviewer and rollback. No force push/deploy without separate approval.
