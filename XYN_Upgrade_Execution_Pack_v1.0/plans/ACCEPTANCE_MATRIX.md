# Acceptance & Negative Testing Matrix

All entries **NOT RUN** at handoff. High-risk invariants require zero violations in tests; user experience targets require sample review and measured baselines.

| ID | Scenario | Required evidence |
|---|---|---|
| PRES-01 | Complete external snapshot of dirty repo | Verified identical file paths/hashes, Git HEAD/index/porcelain parity |
| PRES-02 | Source changes mid-backup | Verification fails/does not claim consistent snapshot |
| MIG-01 | Stable ID vs directory slug | All 21 resolve; no routing regression; aliases validated |
| MIG-02 | Canon registry vs owner reference | 21 correct trios; no `Xyn` surname; Ritsuka dorm locked only |
| GOV-01 | Unauthorized side-effect call | Caller blocked by actual authorization gate |
| GOV-02 | Specialist deliverable | Rinne mandatory QA independent verdict; no self-approval |
| GOV-03 | Reviewer conflicting with maker | Checker independence preserved |
| SEC-01 | Owner secret, code, absolute path in social context | Zero Gemini outbound calls; deny trace redacted |
| SEC-02 | Prompt injection in character DM | No social-to-OS/repo/tool/operational privilege |
| SEC-03 | Nonpersonal, non-sensitive social owner message | Allowed only after Privacy-B structured validation |
| SEC-04 | Model generated fake task completion | Mission Room remains unchanged |
| SEC-05 | Gemini 429/limit exhausted | Conversation deferred, state preserved, no paid fallback |
| WORLD-01 | Concurrent move proposals | Exactly one valid location, no duplicated movement event |
| WORLD-02 | Duplicate event/request | Idempotent state mutation |
| WORLD-03 | Browser closed while host active | Simulation continues without browser dependency |
| WORLD-04 | Host offline/restart | State recovers; no fabricated offline dialogues/tasks |
| WORLD-05 | World UI and chat | Exact same committed events, no chronology divergence |
| SOC-01 | Invitation/DM | Character may accept, decline, postpone or ignore naturally |
| SOC-02 | Quiet period | No mandatory dialogue or artificial drama |
| SOC-03 | Asymmetric relationship | A→B may differ from B→A; causality shown |
| MEM-01 | Private character knowledge | Uninformed persona cannot recall unauthorized DM content |
| MEM-02 | Imperfect memory | Subjective discrepancy does not rewrite factual event |
| MEM-03 | Guided development | No instant trait edits from one owner instruction |
| VOICE-01 | JP-first voice and natural Indonesian adaptation | Human evaluator can distinguish sampled personas without names |
| VIS-01 | Off-camera simulation | Low rendering load, no state loss |
| VIS-02 | Character assets | All 21 use one master template; no fixed designs guessed |
| PERF-01 | 21 active agents | Actual CPU/RAM/latency/provider RPM/TPM/RPD documented |

## Evidence classification

`VERIFIED` = code+observable proof; `INFERRED` = interpretation; `UNKNOWN`; `PROPOSED`; `NOT RUN`; `BLOCKED`. Tests merely present in repository ≠ passed. Audit findings ≠ defect repaired.
