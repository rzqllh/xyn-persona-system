# IaC hygiene, drift, least-privilege runners, supply chain

Routing: Terraform/Tofu/other IaC plan and apply discipline, drift, state, runner identity, dependency/supply-chain hygiene. Upstream method: `upstream/skills/superior-delivery/references/pipelines-and-environment-promotion.md` (trust path, credentials, caches) and `upstream/skills/superior-reliability/references/objectives-and-risk-model.md` (common-mode failure domains). Plan/apply mechanics are not vendored; the rules below are original synthesis.

## Plan before apply, always

1. Run the plan with read-only credentials in a separate job; capture the change set (`to add / to change / to destroy / to replace`).
2. Read the plan, not just the exit code. A `replace` on a stateful resource (database, disk, load balancer, namespace) is a data/reachability risk even when the plan "succeeds".
3. Confirm the change set matches intent; unexpected destroys are a stop condition.
4. Apply only with owner authorization and environment-scoped identity. Production apply is an escalation, never folded into "prepare".

A clean plan is `Observed` for "the plan ran"; it is not proof the apply is safe or that the result matches production.

## State and providers

- Remote state with locking; never commit state or plan files containing secrets.
- Pin provider and module versions; module sources by ref/SHA, not floating tags.
- Separate state per environment; blast radius of one corrupted state is the whole environment.
- Record the state backend, lock table and who can write it.

## Drift

Drift detection is evidence to reconcile, not auto-heal. When drift appears:

- Identify the source: console/manual change, a side effect of another system, a deleted/renamed resource, a provider default change.
- Decide: codify the intended change, revert to declared state, or suppress with a documented exception.
- Never `import` blindly to silence a plan diff; understand why reality diverged first.

## Least-privilege runners

| Concern | Practice |
|---|---|
| Token scope | Repository/environment-scoped, read-only default; write only in the specific publish/deploy job |
| Credentials | Prefer short-lived workload identity / OIDC federation over long-lived keys; rotate; never print |
| Runner isolation | Ephemeral runners; untrusted PR workflows never run on runners holding release secrets |
| Network | Restrict egress where feasible; a CI job does not need open internet plus a cloud admin token |
| Cleanup | Remove temporary elevated permissions, temporary paths and debug breakpoints after the run |

For self-hosted runners, treat persistence between jobs as a poisoning risk: a previous job can plant files, backdoor `PATH`, or leave caches that the next job trusts.

## Supply-chain and dependency hygiene

- Third-party actions: full commit SHA + documented intended version (`ci_lint` enforces detection).
- Images: digest, not moving tags; verify base-image policy.
- Lockfiles: committed, integrity-checked (`pip install --require-hashes`, `npm ci`, `go.sum`, `Cargo.lock`).
- Detect unresolved, yanked, substituted or unexpectedly updated inputs; review transitive build-step execution where practical.
- Generate an SBOM / provenance attestation when policy requires; the artifact file alone does not establish what went into the build.
- Do not refresh every dependency as a release side effect; dependency updates are their own scoped change.

Secret values, permission/credential model and trust-boundary review route to Sae (`xyn-15-sec`) with references and scopes only.

## IaC review checklist

- [ ] Plan captured with read-only identity; change set read, not just exit code.
- [ ] No unexpected `replace`/`destroy` on stateful resources.
- [ ] Providers and modules pinned; state remote with locking; state files not in git.
- [ ] Drift source identified before reconciling; no blind import.
- [ ] Apply uses a narrower identity than plan; production apply is owner-authorized.
- [ ] Runner for release jobs is not reachable by untrusted PR code.
- [ ] Actions pinned by SHA, images by digest, lockfiles present.