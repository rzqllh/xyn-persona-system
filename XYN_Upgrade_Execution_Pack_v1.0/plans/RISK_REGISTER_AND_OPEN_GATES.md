# Risk register and owner gates

## Immediate priorities (severity = risk-based proposal, not exploit proof)

| Severity | Issue | Impact | Required control |
|---|---|---|---|
| P0 GATE | No implemented Privacy-B enforcement before Gemini calls | Possible private/work context leakage if integrated unsafely | Gate before provider connection, negative mock suite |
| P0 GATE | No tool-less Social/Operational separation if connected together | Social prompt injection could be promoted to task tools | Separate process/context and permission surfaces |
| P1 | Dirty working tree with substantial untracked assets | Loss through reset/clean/blanket commits | Verified external snapshot then curated migration |
| P1 | ApprovalStore reportedly not checked at key task call sites | Side-effect approval bypass risk | Trace/repair call-site enforcement |
| P1 | Reported 18/21 canon mismatch, 21 surname issue | Divergent personas in adapters | Review/approve canonical patch |
| P2 | Regex-based routing/QA parsing may be fragile | Incorrect verdict or routing | Structured strict validation and adversarial tests |
| P2 | Unmeasured Gemini Free quotas | Stall/overuse | Mock/actual rate limits and fail-closed behavior |
| P2 | No verified browser/AGY/Hermes/Codex operational events | False Mission Room status | Read-only adapter until verified |

## Owner approvals still required

1. **First write:** exact backup destination, scope and local preservation command. Different drive letters do not necessarily equal independent physical disk.
2. Explicit per-wave repo write/installation/test commands and review diff. No blanket approval to touch `AGENTS.md`.
3. Permanent dorm assignments for remaining 20 identities, **before** treating them as canon in running Academy.
4. Character sheet detailed layout before generating assets. Images remain deferred.
5. New provider, paid model, personal data sharing, cloud storage or additional permission changes require separate approval.

## Decisions implementation team can recommend without grill

Use existing Python engine patterns when practical; choose local datastore tables, room graph, schema versions, room labels, idle activity; evaluate Next.js / R3F vs PixiJS; choose minimal-surface test harness. Document evidence and tradeoffs. Owner only asked to be grilled for genuine hard blockers.
