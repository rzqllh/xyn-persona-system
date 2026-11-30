# Phase F · Verification and handoff

**Status: PARTIAL.** This report records verification of the Phase F portable export from commit `bb2fd9db73d519b08525680a09354cf1198ce503`. Production authorization and independent acceptance remained open. See the [current handoff](../handoff/CURRENT.md) for the active competency candidate.

## Status per check

| Check | Status | Evidence |
| --- | --- | --- |
| Full suite | `LIVE_PASS` | Pytest collected and passed 325 tests. The run also passed 65 unittest subtests, for 390 total outcomes. JUnit records 390 outcomes with zero failures, errors, or skips. The concise run log is `pytest-summary.txt`; the detailed progress log and JUnit report are `pytest-final.txt` and `pytest-final.xml`, all in `%TEMP%/xyn-phase-f-evidence-b4318dcddccf443b8d7a7013b09b0168`. |
| Install matrix, Windows | `LIVE_PASS` | Seven tests passed across 16 target/scope cells. Log: `%TEMP%/xyn-phase-f-evidence-b4318dcddccf443b8d7a7013b09b0168/matrix-windows-final.txt`. |
| Install matrix, Ubuntu WSL | `LIVE_PASS` | Seven tests passed across 16 target/scope cells on the same candidate archive. Log: `%TEMP%/xyn-phase-f-evidence-b4318dcddccf443b8d7a7013b09b0168/matrix-wsl-final.txt`. |
| Runtime, adapter, persona and portable checks | `STATIC_PASS` | Checks reported 46 runtime artifacts, 494 deterministic adapters across eight targets, 21/21 complete personas, and 8/8 portable targets. See `static-final.txt` in the external evidence directory. |
| Public release scan | `STATIC_PASS` | Exact candidate scan passed with 1,184 source files and no credentials. Evidence: `static-final.txt` in the external evidence directory. |
| Manifest and governance | `STATIC_PASS` | Manifest verified 1,212 files. Governance generator reported zero drift. Evidence: `static-final.txt` in the external evidence directory. |
| AGY consultation via Windows Terminal | `STATIC_PASS` | Windows Terminal had `WT_SESSION=True`, AGY CLI 1.5.20, and the two read-only turns captured in `agy-dialogue.txt` each have `AGY_EXIT_1=0` and `AGY_EXIT_2=0`. A separate initial inspection attempt in `agy-consultation.txt` timed out with exit 3. This is consultation evidence only and does not prove native specialist dispatch or host governance enforcement. |
| Independent QA | `PASS_WITH_LIMITATIONS` | Rinne independently audited the final handoff and matching archive. Verdict and provenance notes are in external `VERIFICATION.txt`. |
| Production release authorization | `NOT_VERIFIED` | `PASS-to-Handler` does not authorize release. The engine records `release_authorized: false`. |

The external `VERIFICATION.txt` in the evidence directory above identifies the Phase F archive by its Git tree and SHA-256. Both Windows and Ubuntu WSL matrices and the full suite ran from that archive. The evidence directory is under the current user's `%TEMP%` and is not part of the portable package.

## Token estimate

Baseline `dist/single-file/XYN.md` was 26,687 bytes, estimated at **7,625 / 8,896 tokens** using bytes / 3.5 and bytes / 3.0. The export contained 23,288 bytes, estimated at **6,654 / 7,763 tokens** by the same method. These are estimates, not host tokenizer measurements. [Baseline comparison](BASELINE-COMPARISON.md) · [C-build](C-BUILD.md#stance-card-dan-budget)

## Release constraints and unresolved decisions

**Observed.** Phase E leaves the checker mapping for Reika as maker `PROVISIONAL`, with Sae and Kaname in the proposed pair. Five borderline network tools remain `net:none` pending owner decision. Stage 0 preflight, caller business decision at Stage 4, and Handler decision/execution at Stages 5–6 remain outside the tested automated path. [Phase E](PHASE-E.md) · [Runtime decisions](RUNTIME-DECISIONS.md)

**Observed.** `PASS-to-Handler` hands off an admission result and retains `release_authorized: false`. Required rollback and performance evidence do not replace Handler approval. Enterprise release also depends on outstanding certificates and tokens, live host checks, and the owner's explicit Handler decision.

**Proposal, not implemented.** Adopt Sae and Kaname as Reika's default independent checker pair subject to per-artifact independence, and establish a technical specialist-to-Ritsuka handoff using existing verdicts and evidence references. Keep host watchdog thresholds as a proposal until validated in the host. [Phase E](PHASE-E.md#keputusan-owner--reika-sebagai-maker) · [C-build](C-BUILD.md#handoff-satu-pintu-dan-phase-e) · [Phase D](PHASE-D.md#unknown)

## Invocation examples

```text
xyn Trace the worker retry path
xyn @kanade Trace the worker retry path
xyn review
```

Governance CLI examples and evidence requirements are documented in [USAGE.md](../../USAGE.md).
