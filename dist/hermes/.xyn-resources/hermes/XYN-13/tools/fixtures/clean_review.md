# QA review · Candidate `9f2a1c3` · Installer collision handling

Maker: `05_xyn_kanade-backend`
Reviewer: `13_xyn_rinne-tester`

VERDICT: PASS_WITH_LIMITATIONS

## Scope

Candidate `9f2a1c3` of the installer change. Criteria C1–C4 are Required.

## Criterion-to-test matrix

| Criterion | Test | Result | Evidence |
|---|---|---|---|
| C1 no-force install over a user file exits nonzero and names the conflict | black-box no-force install over conflicting `CAPABILITIES.md` | PASS | `evidence/c1_refused_exit.log` |
| C2 a refused install leaves the whole destination unchanged | snapshot full destination before and after the refused install | PASS | `evidence/c2_destination_after.log` |
| C3 a retry after the user moves the conflict aside converges | retry install twice into a clean fixture | PASS | `evidence/c3_retry.log` |
| C4 the same behavior holds in isolated user scope | user-scope install in an isolated profile root | NOT_TESTED | `evidence/c4_scope.log` |

## Evidence

C1 was observed on the exact candidate with exit 1 and the conflict named. C2 was observed by a full destination snapshot; bytes and inventory are identical before and after. C3 was observed across two retries that converge. C4 could not run because no isolated profile root was available on the host.

## Limitations

C4 is untested: user-scope parity is asserted by the maker but not verified here. This is outside the project-scope claim and is recorded as a limitation, not a pass.

## Handoff

Project-scope behavior PASSES. Reika or Ritsuka should close C4 once an isolated profile root is available. Raw receipts are in `evidence/`.