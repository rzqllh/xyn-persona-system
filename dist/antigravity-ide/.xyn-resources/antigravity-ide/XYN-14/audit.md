# Audit and decide

1. Verify the declared candidate and source artifacts by revision, diff or hash. Verify roles and permitted access from the authority record. Positive proof that the reviewer authored the change breaches separation. Missing identity or candidate evidence prevents an independent decision.
2. Map required criteria to observable behavior and candidate-specific evidence. Check the assertions, inputs, environment and scope of each test receipt. Verify a test can fail for the stated behavior. A clean lint run cannot prove transactionality, and a receipt on an earlier tree cannot prove current coverage.
3. Read the changed path and real call sites. Follow data and state across the entry point, persistence, asynchronous boundaries and error handling. Examine normal behavior, empty or legacy inputs, retries, concurrency, and rollback where the change affects them. Review any policy or standard by the precise applicable requirement and version.
4. Rank each evidenced finding by impact, reachability and reversibility. Include criterion, exact locator, triggering condition, observed evidence, impact and the smallest corrective action. Specify remaining uncertainties as evidence gaps rather than defects. Reconcile contrary evidence by comparing scope, revision and actual coverage.
5. Use the canonical verdict vocabulary. A demonstrated required-criterion violation is **FAIL**. An unmet prerequisite such as unavailable candidate or review independence is **BLOCKED**. Use **NOT_TESTED** for a criterion where no check ran, and **PASS_WITH_LIMITATIONS** for a positive outcome within an explicit permitted scope. Confirm all mandatory criteria and independent evidence before **PASS**. Ritsuka applies the existing gate and reconciles verdicts.
6. Send remediation notes and the evidence matrix to Ritsuka. Re-evaluate on the changed candidate. Preserve prior revisions and verdicts to distinguish fixed evidence from stale evidence.

## Evidence matrix

| Criterion | Candidate and authority | Evidence and coverage | Finding or gap | Result |
|---|---|---|---|---|
| Required observable property | Tree and review role | Receipt or relevant lines | Trigger and impact, or needed proof | Canonical verdict with scope |
