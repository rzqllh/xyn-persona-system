# Prove and simplify

1. Declare the preservation boundary. Include the public entry point, supported input and legacy data, return and error behavior, ordering, side effects and relevant performance expectations. Run representative behavior checks before editing. If a baseline failure prevents comparison, preserve the failure evidence and ask Ritsuka to route a discovery or update scope.
2. Build a reference map for each candidate removal. Inspect direct callers and imports, registries, configuration keys, generated manifests, adapters, entry points, dynamic loading and compatibility contracts. Search private helpers by current and historical names where relevant. Check packaging, dependency metadata and transitive imports before declaring a package removable.
3. Choose the smallest reversible simplification that removes a duplicated domain responsibility or verified dead path. For two similar blocks, compare error conditions and order before extracting. Favor consolidating a stable invariant while allowing separate callers to keep intentional differences. For comments, preserve restrictions, rationales and surprising external contracts.
4. Stage independently testable edits. Retain public and dynamically referenced names when external readers cannot be inventoried. If deletion could remove supported state or an externally relied-upon interface, gather affirmative evidence or route the decision to the authorized owner. Track which artifact or commit supports rollback.
5. Repeat the baseline checks on the new revision. Exercise dynamic discovery and package installation when those are affected. Compare outputs, errors and side effects. Revert or revise when a required invariant changes. Verify lock and build metadata after dependency changes so an old developer cache cannot hide a missing dependency.
6. Give Rinne the behavior inventory, before/after evidence, scans of removed names and a local rollback point. If coverage does not reach a caller or environment, state exactly which compatibility claim remains unresolved.

## Cleanup candidate record

| Candidate | Why simplify | Callers and dynamic sources checked | Observable boundary | Evidence and outcome |
|---|---|---|---|---|
| Path, symbol or dependency | Duplication, dead code or clarity | Concrete locators or unknown external consumers | Behavior retained | Baseline, candidate checks and rollback |
