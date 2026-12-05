# Regression at the failure boundary, write-up, and prevention

A fix that is not locked down is a fix that will come back. This reference is the closing half of the investigation: placing the regression test at the **right boundary**, proving it fails before and passes after, writing a report a reviewer can audit, and reducing the chance the same class returns.

Upstream method this refines: Superpowers `defense-in-depth.md` (make the bad state structurally impossible) and `xyeena-debug` result envelope + `superior-debugging` repair/report sections.

## 1. The right seam is the failure boundary, not the nearest file

A regression test earns trust only if it exercises the **real bug pattern as it occurred at its call site**. Choose the seam deliberately:

| Is the bug... | Correct seam lives at... | A shallow seam that gives false confidence |
|---|---|---|
| Wrong parsed value | The parser/serializer boundary that owned the contract | The display formatter that happens to call it |
| Empty-collection crash | The consumer that must accept empty input, **or** the producer if empty is illegal | A guard inserted at the crash line |
| Cross-layer corruption | The lowest layer where the value first diverges | A unit test of one middle layer with pre-cleaned input |
| Concurrency loss | A barrier-coordinated two-actor test on the shared key | A single-threaded test with sleeps |
| Multi-caller requirement | A test with both callers | A single-caller unit test |

If **no** seam exercises the real pattern, that is not a reason to test shallow — it is a **finding**: the architecture prevents locking the bug down. Record it, and hand it to the owning engineer (or Reika for contested-claim review) as a structural risk. Do not manufacture false confidence.

## 2. Prove the test is real

Before trusting the regression guard:

1. Write the test from the **minimised** repro. Assert the **exact** expected value, not "no exception" and not "truthy".
2. Watch it **fail** on the defective revision, for the **right reason** (the asserted symptom, not an import error or a setup crash).
3. If you forced the failure by mutating code/fixture, diff the mutated file against a pristine copy to prove the mutation actually landed.
4. Apply the smallest repair at the owning boundary.
5. Watch it **pass**.
6. Re-run the **original, un-minimised** loop (Phase 1 command) — the real scenario, not only the reduced one.
7. Run a **neighbouring valid case** to catch the fix breaking adjacent behaviour. Keep a **clean module** / passing control green at every step so the suite itself is proven working ([local fixture](../tools/fixtures)).

A test that has never been seen red is unproven; a test that reds for a different reason is testing the wrong thing.

## 3. Defence in depth, but not by scattering checks

After the cause is fixed at the owning boundary, decide **which echoes** of it deserve a guard (Superpowers `defense-in-depth.md`):

- entry validation at the public boundary,
- the domain rule that owns the invariant,
- an environment guard for the dangerous context (e.g. refuse a destructive operation outside the intended directory),
- a debug/telemetry signal for structural misuse.

Add a layer only where the bad state could otherwise re-enter through a path the primary fix does not cover. Blanket `try/except` and validation at the crash site are **not** depth; they are symptom suppression.

## 4. The forensic report (deliverable contract)

Emit a `FORENSIC_REPORT` with these sections, each either evidenced or explicitly `NOT_TESTED`:

```text
FORENSIC_REPORT
1. Symptom        — observed vs expected, literal output, scope, frequency
2. Reproduction   — the exact command + revision + runtime + seed recipe + flake rate
3. Hypothesis ledger — hypotheses, predictions, probes, observed, verdict (incl. ruled-out)
4. Root-cause chain — trigger → root cause → amplifier → symptom; the isolated first-bad revision/step
5. Repair         — files/line, owning boundary, why it addresses the mechanism; mitigations kept separate
6. Verification   — before/after on the same repro, regression guard (seen red then green), neighbour case, exit codes
7. Limits         — untested environments, uncovered variants, production vs local
8. Prevention     — guard layers, telemetry added, class-level fix
9. Handoff        — owning engineer, Rinne QA, Sae if security-relevant
```

Rules for the report:

- Distinguish **Observed** (ran and saw), **Inference** (deduced), **Proposal** (recommended), **Unknown** (not checked). Never present an inference as an observation.
- Cite the revision the evidence ran on; stale revision = stale evidence.
- Keep mitigation (restart, retry, restart-on-cron, cache clear) separate from repair. A mitigation without the cause named is a debt note, not a fix.
- State explicitly if the bug is production-only; a local pass does not close a production incident.

## 5. Prevention: close the class, not just the instance

- **Regression guard at the boundary** (section 1) — the instance is locked.
- **Invariant made impossible** — a type that cannot be empty where empty is illegal, a constructor that rejects the bad value, a constraint at the store. Prefer making the bad state unrepresentable over checking for it everywhere.
- **Observability** — a metric/log that makes the *next* occurrence visible before a user reports it; a counter of the failure class.
- **Architectural signal** — three or more failed repairs that each reveal a new problem in a different place is an architecture problem, not a hypothesis problem (Superpowers `systematic-debugging.md` Phase 4.5). Stop patching; raise the structural change with the owner.
- **Inherit the lesson** — when the cause was a missing seam, a missing test ability, or a shared-state coupling, put that into the prevention plan so the next engineer inherits the reason, not just the patch.

## Failure boundaries

- **No correct seam** — document it and raise as a structural risk; do not claim regression coverage you did not achieve.
- **Fix verified only locally** — say so; production-only classes stay open.
- **Causality contested** — route to Reika for independent adjudication; do not force closure.
- **Test flakes after the fix** — the guard is not a guard; stabilize it (seed recipe) or mark the area `NOT_TESTED` until stable.