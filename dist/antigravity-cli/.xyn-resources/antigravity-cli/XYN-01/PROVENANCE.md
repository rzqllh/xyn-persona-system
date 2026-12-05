# Ritsuka competency provenance

`SKILL.md`, `WORKFLOW.md`, `orchestrate.md`, `reconcile.md`, `example.md` and the three `references/` docs are original XYN procedural synthesis. The pinned upstream texts under `upstream/` are integrated **byte-exact** as decision-rule references only. Nothing upstream runs at runtime; `tools/dispatch_plan_lint.py` is original XYN code and depends only on the Python standard library. Revisions come from repo-root `upstream/sources.lock.json`; files were copied with `Copy-Item` and never rewritten.

## Integrated sources

| Source | Repository | Revision (lock) | License file (under `upstream/licenses/`) | Files integrated | How used |
|---|---|---|---|---|---|
| Xyeena · orchestrate | https://github.com/rzqllh/xyeena.git | `f4d80365f78b355c8bc59598af958ae6bbb38a1d` | MIT + NOTICE (`xyeena/LICENSE` sha256 `0a3002443f2f28fb518c3077b6ebaa91ebc9b34e91e8e850b8f05561eb8120ca`, `xyeena/NOTICE.md` sha256 `28436acde719ada545ba17d3e9b6e342405e404534fbd44b187b87c78cb36ced`) | `upstream/skills/xyeena-orchestrate/` (SKILL.md, capability.json, references/procedure.md — 3 files) | Bounded DAG, dispatch-id per task, BLOCKED over fabricated workers, cancelled/stale/replayed handling, independent review without maker rationale, fix/review loop cap, `REVIEW_REQUIRED` instead of blanket PASS. Routed in `SKILL.md` method table; `WORKFLOW.md` §2/§4/§8 |
| Superpowers · dispatching-parallel-agents | https://github.com/obra/superpowers.git | `22f0b463e7a5e579904dd6211a520321035526f7` | MIT (`superpowers/LICENSE` sha256 `a37e0e9697144819e1d965176ac4ae5bc3fa02d11e7812036bbcadf6dafe2400`) | `upstream/skills/dispatching-parallel-agents/` (SKILL.md) | One agent per independent domain, self-contained focused briefs, parallel only when no shared state, integration check after join. `WORKFLOW.md` §4, `references/dispatch-and-execution-modes.md` |
| Superpowers · subagent-driven-development | superpowers | `22f0b463e7a5e579904dd6211a520321035526f7` | MIT (`superpowers/LICENSE`, same) | `upstream/skills/subagent-driven-development/` (SKILL.md, implementer-prompt.md, task-reviewer-prompt.md, re-review-prompt.md, references/*.md, scripts/*) | Fresh maker per task + review after each; implementer never dispatches reviewers; DONE_WITH_CONCERNS / NEEDS_CONTEXT / BLOCKED handling; minor findings to a deferral ledger; five-round fix loop; "cannot verify from diff". `WORKFLOW.md` §4/§7, `references/dispatch-and-execution-modes.md` and `references/verdicts-and-escalation.md`. Bundled scripts are inert reference text and are not executed |
| Superpowers · writing-plans | superpowers | `22f0b463e7a5e579904dd6211a520321035526f7` | MIT (`superpowers/LICENSE`, same) | `upstream/skills/writing-plans/` (SKILL.md) | Plan shape: goal, architecture, spec link, right-sized tasks, one checkable action per step. Stage 0 only; stripped in Stage 4 per `runtime.json` `forbidden`. `WORKFLOW.md` §2 |
| Superpowers · executing-plans | superpowers | `22f0b463e7a5e579904dd6211a520321035526f7` | MIT (`superpowers/LICENSE`, same) | `upstream/skills/executing-plans/` (SKILL.md, scripts/task-done, scripts/task-start) | Inline fallback when no subagent host exists: ledger of rulings, the four stop conditions, "never fabricate a dispatch". `WORKFLOW.md` §8, `references/dispatch-and-execution-modes.md`. Scripts inert |
| Superpowers · requesting-code-review | superpowers | `22f0b463e7a5e579904dd6211a520321035526f7` | MIT (`superpowers/LICENSE`, same) | `upstream/skills/requesting-code-review/` (SKILL.md, code-reviewer.md) | Reviewer brief with base/head range and requirements, dispatched without maker history. `WORKFLOW.md` §5, `references/dispatch-and-execution-modes.md` |
| Superpowers · receiving-code-review | superpowers | `22f0b463e7a5e579904dd6211a520321035526f7` | MIT (`superpowers/LICENSE`, same) | `upstream/skills/receiving-code-review/` (SKILL.md) | Verify before implementing, reasoned technical pushback, no performative agreement, external reviewer is not automatically right. `WORKFLOW.md` §7 |
| Superpowers · verification-before-completion | superpowers | `22f0b463e7a5e579904dd6211a520321035526f7` | MIT (`superpowers/LICENSE`, same) | `upstream/skills/verification-before-completion/` (SKILL.md) | Evidence before completion claims; fresh run, exit code, scope; stale pass invalidates the gate. `WORKFLOW.md` §6, `references/verdicts-and-escalation.md` |

## Considered and not integrated

- `grill-me` (mattpocock/skills `5863806dd4e15c63174bee4e7515a4256792ecfa`): NOT shipped. Its body is literally "Call the Skill tool with `grilling`"; `grilling` is absent from `upstream/skills/`, so it adds no citable rule. No `mattpocock-skills` file or license is integrated this revision.
- `xyeena-core` (xyeena, listed in `runtime.json` core skills): not in `runtime.json`'s orchestrator method set for this kit and adds no distinct orchestration rule over `xyeena-orchestrate`. Kept as method reference only; body not shipped.
- `superior-code-review`, `antislop`, `antislop-copywriting`, `systematic-debugging`: named in `runtime.json`; code review and cleanup are specialist/critic-owned (Reika/Sae/Mayu paths), and the antislop discipline is already stated in `SKILL.md` hard rules. Bodies not shipped to avoid duplicating specialist kits.

## Policy status (reported, not changed)

The Reika (`xyn-14-aud`) checker mapping is **PROVISIONAL** in `core/governance/governance.json` (`reviewers.XYN-14.status = "PROVISIONAL"`), and `core/governance/engine.py` `_select_checker` raises `GovernanceError("Reika's checker mapping is PROVISIONAL and requires the owner's decision.")` when Reika would review a maker. This kit describes the mapping exactly as implemented and surfaces it as a warning (`REVIEWER-STATUS-001`) and a `DECISION-REQUEST` trigger. It does **not** invent a D-5 policy. That is an owner decision.

## Local tool

`tools/dispatch_plan_lint.py` is original XYN code (sha256 `ad9f01d5dae269d0a36d59cdca23456901e2ef8167408319345eeb467a44cdb0`). Fixtures `tools/fixtures/retry-import.clean.json` (sha256 `f1235efc95540fbd66991999913b66b5b4d008af87bd255f9dc7a1b09b247203`) and `tools/fixtures/retry-import.defects.json` (sha256 `daa7ef731a14848f09828b8955f6fd6fcf4fbc0c0f2001610016728f87c426c6`) are fictional. See `tools/README.md` for the rule table.

## Executed evidence

Run on 2026-11-30, Python 3.13.13, offline, with `PYTHONDONTWRITEBYTECODE=1`.

Tool, run from `personas/01_xyn_ritsuka-orchestrator/competencies/tools/`:

```text
py -3.13 dispatch_plan_lint.py fixtures/retry-import.clean.json
plan: fixtures/retry-import.clean.json
WARNING REVIEWER-STATUS-001      waves[2].deliverables[0]: reviewer mapping PROVISIONAL (D-5 unresolved); cannot be reported as verified
PASS: 0 error(s), 1 warning(s); waves=3 deliverables=5 reviewer_status=CANONICAL,PROVISIONAL
exit=0
```

```text
py -3.13 dispatch_plan_lint.py fixtures/retry-import.defects.json
plan: fixtures/retry-import.defects.json
ERROR   WAVE-SUPPORT-COUNT       waves[0].support: 3 support specialists; at most 2 permitted
ERROR   WAVE-TOO-MANY            waves[0]: wave has 4 personas (one lead + 3 support)
ERROR   CHECKER-001              waves[0].deliverables[0].reviewer: reviewer 'kanade' != get_reviewer_for('xyn-05-be') = 'xyn-13-test'
ERROR   CHECKER-002              waves[0].deliverables[0].reviewer: maker reviews their own deliverable
ERROR   CHECKER-001              waves[0].deliverables[1].reviewer: reviewer 'kanade' != get_reviewer_for('xyn-07-fe') = 'xyn-13-test'
ERROR   CHECKER-IS-WAVE-MEMBER   waves[0].deliverables[1].reviewer: reviewer 'kanade' is a maker in the same wave; support cannot be the checker
ERROR   VERDICT-002              waves[0].deliverables[1].reason: verdict FAIL requires a non-empty reason
ERROR   WAVE-MAKER-NOT-MEMBER    waves[0].deliverables[2].maker: maker 'rinne' is not a member of wave 'W-bad'
ERROR   CHECKER-001              waves[0].deliverables[2].reviewer: reviewer 'rinne' != get_reviewer_for('xyn-13-test') = 'xyn-14-aud'
ERROR   CHECKER-002              waves[0].deliverables[2].reviewer: maker reviews their own deliverable
ERROR   VERDICT-002              waves[0].deliverables[2].reason: verdict NOT_TESTED requires a non-empty reason
ERROR   EXEC-002                 waves[0].execution[0].trace_path: NATIVE requires a non-empty trace_path
ERROR   CHECKER-001              reconciliations[0].reviewer: reviewer 'reika' != get_reviewer_for('xyn-05-be') = 'xyn-13-test'
ERROR   VERDICT-001              reconciliations[0].verdict: verdict 'MAYBE' not in ['PASS', 'PASS_WITH_LIMITATIONS', 'FAIL', 'BLOCKED', 'NOT_TESTED']
FAIL: 14 error(s), 0 warning(s); waves=1 deliverables=3 reviewer_status=CANONICAL
exit=1
```

Unreadable input exits `2`:

```text
dispatch_plan_lint: cannot read plan: [Errno 2] No such file or directory: 'nope.json'
```

Byte-exact upstream copy (run from this `competencies/`, walk `upstream/`, compare each file to repo-root `upstream/<relative path>` by SHA-256):

```text
import hashlib, os
root = os.path.abspath('upstream')
top = os.path.abspath(os.path.join('..', '..', '..'))
names = [os.path.join(d, f) for d, _, fs in os.walk(root) for f in fs]
bad = []
for n in names:
    q = os.path.join(top, 'upstream', os.path.relpath(n, root))
    if not os.path.isfile(q):
        bad.append((os.path.relpath(n, root), 'missing'))
    elif hashlib.sha256(open(n, 'rb').read()).hexdigest() != hashlib.sha256(open(q, 'rb').read()).hexdigest():
        bad.append((os.path.relpath(n, root), 'sha256'))
print('files=%d mismatches=%d' % (len(names), len(bad)))
files=30 mismatches=0
```

30 files = 27 skill files (`xyeena-orchestrate` 3, `dispatching-parallel-agents` 1, `subagent-driven-development` 15, `writing-plans` 1, `executing-plans` 3, `requesting-code-review` 2, `receiving-code-review` 1, `verification-before-completion` 1) + 3 legal files (`xyeena/LICENSE`, `xyeena/NOTICE.md`, `superpowers/LICENSE`). `grill-me` and `mattpocock-skills/LICENSE` were removed because that source contributes no integrated file.

## Evidence limits

- The linter checks structure and governance invariants, not whether a deliverable is correct or whether a child id/trace is genuine. A fabricated non-empty trace passes the structure check; the controller and reviewer must catch that.
- `NATIVE` vs `DIRECT_PROFILE` vs `ASSISTED` are governed by host capability; this kit cannot verify a real dispatch in this offline run, so no specialist was dispatched for this deliverable — it is `DIRECT_PROFILE` self-authoring by the worker, not a Rinne verdict.
- D-5 / Reika PROVISIONAL remains open; this kit reports it and does not close it.

All integrated and local content is for XYN's own agent use. The upstream licenses and the Xyeena `NOTICE.md` are preserved alongside the copied text; comply with them before redistributing this directory.

## Portable runtime selection

The portable generator retains the root `upstream/` tree for maintenance and copies only the upstream method files explicitly routed by this competency, their linked Markdown references within the same skill, and the source license attribution. These selected resources are byte-identical to the central snapshot. The remaining competency-local upstream tree is maintenance provenance and is not bundled.
