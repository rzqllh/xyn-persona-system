# XYN development checkpoint — 2026-12-01

## Purpose and current state

Use this note to resume from the current `persona-agent-project` checkout without repeating the work below. The active branch is `portable/v3`, with HEAD `38bc600a31609ce187cf0b93add14928000b5c73`. The worktree has extensive uncommitted changes. Preserve them and inspect ownership before editing. No commit was made in this checkpoint.

Product development is **not complete**. No production release is authorized. The portable packaging and security-scan milestone passes; persona integration acceptance, host/runtime coverage, and several real-task evaluations remain incomplete.

## Why this took so long

- The initial packaging filter removed full upstream snapshots before runtime references had been reconciled. We had to distinguish maintenance copies from the smaller set of methods and resources personas actually load.
- Source, generated distribution files, audit fixtures, and ignored `build/` outputs changed at the same time. Some reviewers opened the archive checkout or a different workspace and reported files missing that were present in the canonical sandbox checkout.
- Review caught real gaps after implementation, including broken runtime references, an omitted optional host-specific reference, a forged demo role header, absent test inputs, and generated-file drift. Each new correction invalidated some earlier evidence.
- Historical test counts mixed pytest collection with JUnit subtest outcomes. Blind task packets also promised source data that was not present, so several evaluations could only demonstrate synthetic fixtures or report a blocker.
- Dispatch evidence has multiple layers. A successful route command or a specialist thread does not by itself satisfy the repository gate's run evidence, pre-dispatch approvals, independent review, and accepted checkpoint requirements.

## Changes and verified results

- Packaging now retains the eight distribution targets and bundles the upstream files explicitly referenced by local competencies, their linked Markdown dependencies, and their source-attributed licenses. The resolver selected 404 unique upstream files, about 2.8 MB before replication across targets. Upstream maintenance snapshots remain at the repository root.
- The optional Impeccable host-hook paragraph is adapted in Miori's portable copy. The raw upstream file remains unchanged. This hook is not used by Miori's local design workflow.
- `python -m tools.generators.build_adapters --check` returned `VERIFY 5782 deterministic adapters across 8 targets`.
- `python -m tools.validators.verify_portable` passed, checking 4,951 non-Hermes files across the seven applicable targets, with no leak findings.
- `python -m tools.validators.scan_public_release` passed, scanning 10,161 Git-inventoried paths. The direct-script entry point also passed. Scanner tests passed 11/11. It checks source files by content across extensions, validates font structures, and fails closed on unsafe paths or Git inventory errors.
- The coordinated targeted suite reported 36 passed and 1 skipped because Windows could not create a symlink. The full pytest run reached 100% and showed the same symlink skip, but its process exit code and concise pass total were not captured. Treat the full-suite result as **not independently verified**.
- Candidate r2 collected 335 pytest tests. The current tree collected 371. There were four added modules, no removed modules, and three existing modules gained seven tests. The four added modules contribute 26 tests. The 404 value in the old JUnit report counted subtest outcomes and was not pytest collection.
- W27 remains **BLOCKED** by `python -m xyn verify-dispatch build/w28-dispatch-gate/ledger-w27.json --phase w29 --phase w30 --phase w31`. Its trace has no completed `spawn_agent` call. The evidence supports `NOT_DISPATCHED`, not `NATIVE`.
- The public-release scan is clean, but the separate `python -m tools.maintenance.upstream check` gate fails because `upstream/licenses/ui-styling/LICENSE.txt` is present and hashed in the manifest, yet is also recorded as a nested license under `ui-ux-pro-max`. Reconcile this inventory duplication without deleting either tracked license or weakening the check.
- The previous attempt to recover Antigravity inventory changes found no pre-existing Git edit. A generated inventory version was restored away and its exact bytes could not be recovered. Keep the disclosure from the prior handoff: no verified pre-existing edit was found; generated output was lost and cannot be reconstructed byte-for-byte from captured evidence.

## Blind task evaluations completed in this checkpoint

All artifacts are under ignored `build/w25-blind/results/`. These are task-level samples, not blanket acceptance of a persona or proof of production readiness. “QA” below refers only to the listed task review.

| Persona | Embedded local kit and task result | Independent QA | Boundary or open item |
|---|---|---|---|
| XYN-01 Ritsuka | Coordinated W25-01-B with requirements, security, API proposal, and a local shift-board demo. Five demo checks passed. | Rinne and Reika returned `PASS_WITH_LIMITATIONS`. | Overall `BOUNCE`. Caller-forgeable `X-Demo-Role` PATCH returned HTTP 200. Cancellation route/fixture absent. Stage 0 was not completed before dispatch; Tier 2 checkpoint rejected `FAIL`; product constraints and ADR evidence remain unknown. |
| XYN-02 Yukari | W25-02-B produced prioritized scope, dependencies, owner decisions, and acceptance criteria. Linter reported 0 errors and 0 warnings. | No independent review of this blind task recorded. | Workshop-specific source inputs and owner decisions were not available; do not treat retrospective review as approval. |
| XYN-03 Fuyuka | W25-03-B report and evidence ledger calculated check-ins down 12.5% and unique visitors up about 10.7% from figures in the brief. Checker passed eight claims. | No independent review of this blind task recorded. | Raw CSV and newsletter source were absent. Cause remains unknown; calculations are conditional on brief-provided values. |
| XYN-04 Miori | W25-04-B runnable visual prototype rendered at 1280×800 and 390×844. Focus survived incoming assignment; claim interaction updated the lane/count. Design lint and documented contrast pairs passed. | Independent QA not recorded. | Reduced-motion and assistive-technology behavior were not tested. No live hotline feed or persistence. |
| XYN-05 Kanade | W25-05-B SQLite service passed three tests for 12 concurrent clients/one seat, the 300-second expiry boundary, and reading persisted state from another process. | Independent QA not recorded. | Does not test PostgreSQL locking or killing/restarting the server process; no production/auth claims. |
| XYN-06 Kotone | W25-06-B v1/v2 contract adapter passed seven tests for Wh conversion, decimal preservation, old-client compatibility, and incompatible input rejection. | Independent QA not recorded. | Schema/adapter fixture only. Real API/server/client rollout untested. |
| XYN-07 Hibiki | W25-07-B roster passed four Node tests and browser checks at 1280×800 and 390×844 for stale responses, filter selection, optimistic rollback, and focus restoration. | Independent QA not recorded. | Mock service only. UI checker emitted seven size warnings and two informational notices. |
| XYN-08 Tamaki | W25-08-B synthetic SQLite run processed 80,000 loans in 16 batches. It created 80,000 history rows, with zero null classifications or invariant mismatches. Rollback and indexed report plan were exercised. | Independent QA not recorded. | PostgreSQL unavailable. Concurrent writer transactions and PostgreSQL `EXPLAIN ANALYZE` remain untested. |
| XYN-09 Kotoha | W25-09-B deterministic mock harness produced 27/27 final schema-valid results, 12/12 answerable decisions, 15/15 expected abstentions, and 0/27 effect calls. | Independent QA not recorded. | Mock transport only. No real model/provider or timeout enforcement measurement. |
| XYN-10 Ritsuko | W25-10-B local simulator failed the candidate health gate and recovered app 1.1 while retaining append-only schema level 5. Automatic and manual rollback runs completed. | Independent QA not recorded. | Simulated state only; no actual staging service, traffic, or dependencies. |
| XYN-11 Tsumugi | W25-11-B interruption-after-commit scenario returned the original receipt on same-key retry and rejected changed payload reuse. | Independent QA not recorded. | In-memory, in-process fixture. Persistence, HTTP behavior, and multiprocess concurrency untested. |
| XYN-12 Mayu | W25-12-B absent source fixture replaced by a labelled synthetic barrier reproduction. Defective interleaving reproduced 20/20 times; serialized comparison held the count in 20/20 runs. | Independent QA not recorded. | Production root cause remains unknown because the promised source and dataset were absent. |
| XYN-13 Rinne | W25-13-B correctly reported `BLOCKED` because candidate, requirements, and baseline receipts were absent. | Reika independently returned `PASS_WITH_LIMITATIONS`. | No browser behavior or accessibility test possible without the candidate. |
| XYN-14 Reika | W25-14-B sampled eight files from the 747-file Antigravity CLI target; five matched selected upstream manifest entries. Redistribution suitability is `BLOCKED`. | Current independent review not completed. | Policy and selected-file evidence packet absent. Upstream inventory gate fails on the duplicate/nested license record; broad manifest check timed out and is `NOT_TESTED`. |
| XYN-15 Sae | Competency kit exists; no new blind task completed in this checkpoint. | Not tested for this checkpoint. | Prior fixture evidence is limited; live authorization/provider coverage remains incomplete. |
| XYN-16 Kaname | Competency kit exists; no new blind task completed in this checkpoint. | Not tested for this checkpoint. | Prior synthetic archive checks do not establish signing, publication, or Handler authorization. |
| XYN-17 Fumika | Competency kit exists; no new blind task completed in this checkpoint. | Not tested for this checkpoint. | Prior resource-loading evidence does not establish comprehension or a task-specific deliverable. |
| XYN-18 Yuzuki | Competency kit exists; retrospective decision-ledger checks were performed within W25-01-B. | Ritsuka recorded corrected ledger status; no separate task-level QA of a fresh blind task. | External ADR evidence remains unknown; retrospective review cannot satisfy Stage 0 timing. |
| XYN-19 Kiyora | Competency kit exists; no new blind task completed in this checkpoint. | Not tested for this checkpoint. | Prior fixture did not establish broad caller compatibility or install behavior. |
| XYN-20 Ayumi | Competency kit exists; no new blind task completed in this checkpoint. | Not tested for this checkpoint. | Existing browser fixture is not native lifecycle, simulator, offline storage, or physical-device evidence. Local device tools report no Android SDK and no iOS simulator host. |
| XYN-21 Suzune | Competency kit exists; no new blind task completed in this checkpoint. | Not tested for this checkpoint. | Existing geometry fixture does not prove Core Web Vitals, WCAG conformance, or assistive-technology behavior. |

## Active assignments stopped at this checkpoint

- W25-01-B Ritsuka completed its current review/reconciliation and returned the accurate `BOUNCE`; no further edits should follow without a new user instruction.
- The W25-14-B Rinne review was stopped at the user's request. Its attempted review ran in the archive checkout, not the canonical sandbox checkout, and is not valid evidence for XYN-14.
- Other specialist assignments for XYN-01–14 reported complete or stopped. Do not reopen them to repeat the same evidence. Check the actual canonical `build/w25-blind/results/` before relying on any file because the archive and sandbox workspaces diverged during this session.

## Unfinished product work

- Functional blind task and independent QA are absent for XYN-15–21. The samples above for XYN-01–14 do not equal persona-wide acceptance.
- No clean-environment proof covers actual work across all hosts. Eight-target resource inclusion and static checks do not establish each host's delegation, authorization, script execution, or runtime behavior.
- No new end-to-end accepted `NATIVE` dispatch gate run connects parent run, child identities/rollouts, local competency reads, authored deliverables, independent review, and reconciliation. W27's stored run explicitly fails that gate.
- The XYN-01 Tier 2 run is `BOUNCE`. Route and command evidence exist, but the required accepted `PASS` and admission certificates do not.
- Independent QA for the new task fixtures is mostly pending. The reported maker test results are not equivalent to independent acceptance.
- The repository changes are not reviewed and committed. Worktree has over a thousand changed/untracked paths, especially generated `dist/`, persona competencies, and tests. Do not stage or commit the entire worktree as one operation. No production release is authorized.

## Simplification for the next session

- Keep this checkpoint as the single orientation document. Use the per-task artifacts only when resolving a specific open finding.
- Do not rerun green packaging, font, security, or targeted test checks unless a relevant file changes. Preserve their command/output records.
- Treat fixture success, resource readback, source provenance, and invocation as distinct evidence types. Do not turn one into a claim about general persona competence.
- Finish the remaining high-value product gaps before commissioning more broad audits: reconcile the duplicate license inventory, capture the full-suite exit status when the test tree next changes, and choose a small number of truly discriminating tasks for XYN-15–21 with independent review.
- Preserve the `BOUNCE`, `BLOCKED`, `UNKNOWN`, and `NOT_TESTED` statuses as written until new evidence changes them.
