# Preserve and resume

1. Anchor the handoff to the request, canonical decision artifacts and current workspace state. Read authoritative documents and receipts within the authorized scope. Record revision, modified and untracked paths relevant to the task, package versions and host capability where they affect the next step. Treat worker self-reports as leads unless supported by the required receipt.
2. Track decisions by ID, source actor, evidence, effective scope, state, and any explicit replacement. Preserve superseded decisions with pointers to their replacements. Prefer an applicable, authorized explicit replacement over older notes. When two records conflict and authority or scope is unclear, keep both, mark the conflict and route resolution to Ritsuka.
3. Include current goal, accepted constraints, applicable approvals and expiry, active tasks, evidence index, blockers and next action in the restart packet. Use pointers to stable local files for background and cold history. Omit credentials, unrelated data and private worker memory. Ask the receiver to read the references only when they affect a decision.
4. Mark external outcomes as Observed when supported by a receipt or independently visible state. Keep unconfirmed sends, releases and mutations Unknown. Check the live state within permissions before any retry that might duplicate a side effect. Record an operation ID or idempotency key if available.
5. On resume, compare the actual revision, tracked changes, relevant environment, and scope to the saved anchors. A changed dependency, artifact, approval or criterion invalidates only the evidence that depended on it. Record what to rerun and resume from the earliest affected action. Treat a permission or version mismatch as a bounded blocker for that action.
6. Ask whether the recipient can name the active decision, avoid replaying irreversible work, locate evidence, and start with the packet alone. Ask Rinne to confirm continuity, redaction and stale-evidence handling. Follow existing persistence and memory-isolation rules.

## Restart packet

- Task, next role, exact authorized scope and current phase.
- Branch, commit, relevant dirty paths, environment and evidence freshness.
- Active decision IDs and explicit replacements, plus unresolved conflicts.
- Completed and pending actions with receipt IDs where available.
- Approval actor, scope and expiry where applicable.
- First read, immediate permitted action, expected signal and fallback.
