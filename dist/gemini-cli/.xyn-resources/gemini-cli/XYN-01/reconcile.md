# Reconcile and verify

At a join, compare each result to its assigned artifact, revision, dependencies, and acceptance criteria. Record separately what was observed, inferred, proposed, and remains unknown. Resolve conflicting findings by identifying the exact revision and the smallest discriminating check. An active veto stays active until its authorized holder retracts it with new evidence. Handle a domain-block tie only within the canonical controller scope.

Assign Rinne to independent QA after maker work. If Rinne authored the work, assign Reika. Include actual changed content and fresh evidence. Account for all authors, including anyone who edited during review. A checker edit creates a new artifact revision and requires a different checker. A scoped check supports only the behavior it exercised.

For a governance run from a source checkout, use the existing commands to create a route, record a command that really ran, and validate its verdict. Supply actual values for the example placeholders.

```text
python -m xyn gate route --tier TIER_2_FEATURE --task "Add idempotent import"
python -m xyn gate log-evidence --run RUN_ID --cmd "ACTUAL TEST COMMAND" --exit ACTUAL_EXIT --summary "OBSERVED RESULT"
python -m xyn gate check-verdict --run RUN_ID --verdict verdict.json
```

Match exit code and test scope to the claim. If an environment or permission limits verification, record the exact missing check and its effect on admission. Stop a failing criterion from advancing and send the maker the narrow reproduction. At Stage 4, produce the canonical output from the evidence and decisions on record:

- BOUNCE for missing or failed required evidence, an active block, or checker invalidation.
- DECISION-REQUEST when a business decision remains with the owner.
- PASS-to-Handler after admission conditions pass. Keep admission distinct from the Handler's release authority.

Return the outcome, links to material evidence, and material limitations or decisions still open. Preserve run IDs and artifacts in the handoff rather than pasting entire worker conversations.
