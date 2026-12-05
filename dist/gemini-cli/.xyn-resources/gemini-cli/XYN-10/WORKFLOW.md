# Reproducible delivery and operational readiness

## Scope the delivery contract

Read the repository CI, lockfiles, build entry points, supported environment matrix, existing runbooks and the deployment owner. Write down the deployable unit and source revision; environments and promotion order; artifact registry, retention and immutability; runtime config, secret references, migrations and compatibility window; rollout, health-verification, pause, rollback and forward-recovery criteria; runtime/compiler versions; quota and cost budget; evidence retention.

If any limit is missing, record a working assumption and make the consequence observable instead of inventing a number. Distinguish untrusted-contribution jobs from trusted release jobs before changing anything. Authorization to prepare or review delivery files is not authorization to publish, tag, release, deploy, promote, roll back, rotate secrets or change shared pipeline settings.

## Pipeline design

Model the pipeline as a trust path. Each stage declares inputs, executing identity, token permissions, secrets referenced by name, network access, produced artifact, consumer and failure behavior.

| Decision | Procedure | Required check |
|---|---|---|
| Stages and ownership | Separate static checks, tests, build/package, security gates, artifact publication, deploy, environment verification. Pass immutable artifacts and machine-readable results between stages. | No rebuild after a gate that approved a specific artifact. |
| Required checks | Name the checks that must pass before promotion; map each to the invariant it protects. | A failing required check stops promotion; show it with an injected/negative fixture, not just a green run. |
| Caching | Key by OS, runtime, toolchain and lockfile; never let an untrusted job populate a cache a privileged job restores; keep secrets and release artifacts out. | Compare cold and warm builds; behavior identical. |
| Parallelism and concurrency | Cancel superseded verification for the same ref; serialize deployments per environment; bound matrix to supported cases. | Matrix additions justified by measured value; deployment not racing itself. |
| Determinism | Pin language/tool versions, native lockfile install, third-party actions by full SHA, images by digest. | Build from a clean checkout; resolves the same inputs. |
| Least privilege | Job-scoped `permissions:` read-only by default; separate build and release credentials; prefer short-lived workload identity. | Credential-free job has no write scope; untrusted PR has no secrets. |

Run [tools/ci_lint.py](tools/README.md) on `.github/workflows` and treat its errors as blocking; treat warnings as review items. Method detail: [pipeline-design.md](pipeline-design.md).

## Environment and configuration parity

Define what each environment proves and what still differs. Promote the same artifact identity plus approved configuration; do not rebuild environment-specific binaries and then claim staging tested production. Configuration and secrets are injected at deploy from the environment, not baked into the package unless they are safe public values. Record unavoidable environment differences (data shape, scale, cloud region, dependency versions) as residual risk, not parity.

## Secrets in CI

Reference secrets by name (`secrets.X` in `env:`, short-lived OIDC/workload identity where supported) and never expand them into `run:` command lines, `set -x` traces, artifacts, caches or commit files. Fork/untrusted PRs never receive release credentials. `pull_request_target` must not check out and execute the PR head with a write token. Masking output is not a substitute for avoiding exposure. Secret-value review routes to Sae (`xyn-15-sec`) with references and scopes only.

## Artifact provenance and pinning

Tie each artifact to an immutable source revision, toolchain, lockfile state, target platform, registry digest, and provenance/attestation where policy requires. A tag or filename is not identity; record the digest used for promotion and rollback. Build environment-neutral artifacts and inject config at deploy. Inspect package contents for secrets and stray content; for containers check entrypoint, user, ports, base-image policy and architecture. Publishing creates external state: confirm destination and identity immediately before, then retrieve the immutable result where possible. Detail: [artifacts-and-provenance.md](artifacts-and-provenance.md).

## Deploy strategy, progressive rollout, rollback

Choose the strategy from risk, not fashion:

| Strategy | Use when | Watch |
|---|---|---|
| Rolling | versions coexist and capacity suffices during replacement | worker/queue/scheduled-job version mix |
| Canary | traffic segmentation and representative verification exist | canary not representative; ends up permanent |
| Blue-green | fast traffic switch is needed and state is compatible | duplicate environment cost, data writers |
| Feature flag | deploy and exposure must be separate | both flag states maintained, cleanup planned |
| Recreate / maintenance window | coexistence impossible and downtime accepted | honest user communication |

Before rollout, confirm authorized target, current version, artifact digest, config/secret references, capacity/quota, migration compatibility, dashboards/alerts and the rollback owner. Set pause/abort thresholds and observation windows in advance; never move them after failure to finish the rollout. Verify at several layers: liveness, readiness, dependency connectivity, a safe business journey, error/latency/saturation/queue behavior. Rollback is safe only when the prior app is compatible with current schema/data/events; otherwise use forward fix, feature disablement or a separate authorized restore. Detail: [rollout-and-rollback.md](rollout-and-rollback.md).

## Observability, SLOs, alerting, runbooks

Define SLIs from critical user journeys with a defined good-event criterion and measurement point; set objectives from accepted requirements, not templates. Use error budgets as release/risk decisions. Alert on actionable symptoms tied to user impact or exhausted safety margin, each with owner, urgency, objective, first diagnostic and action. Keep an end-to-end deadline and budget it across calls; retry only transient idempotent work with jitter and a bound; bound queues and concurrency; degrade optional capability without presenting stale or partial results as complete. Runbooks carry scope, prerequisites, diagnostic steps that preserve evidence, decision points, stop conditions, mitigation/rollback/verification, escalation and last-verified date. Detail: [observability-and-incident-response.md](observability-and-incident-response.md).

## Incident response and postmortems

Preserve a factual timeline, contributing conditions, control successes and failures, user impact and recovery evidence. Distinguish rollback from forward recovery; database restore, destructive migration reversal, queue replay and failover are separate authorized operations with data-loss implications. Postmortems assign corrective actions to owners with verification criteria; writing the retrospective is not remediation. Chaos, failover, restore or production load testing needs explicit authorization, a bounded blast radius, monitoring and an abort path; record the level actually exercised. Root-cause code/incident diagnosis routes to Mayu (`xyn-12-dbg`).

## IaC hygiene and drift

Review the plan before any apply; confirm provider version pinning, remote state with locking, module sources pinned to refs, and that the plan's change set matches intent (no surprise destroy/replace). Treat drift detection as evidence to reconcile, not to auto-import blindly. Plan/apply against production is an owner-authorized escalation. Separate plan (read-only) from apply in different credentials and stages. Detail: [iac-and-supply-chain.md](iac-and-supply-chain.md).

## Least-privilege runners

Self-hosted or ephemeral runners: scope identity to the repository/environment, prefer ephemeral/federated credentials over long-lived keys, isolate untrusted workflows from runners that hold release secrets, and remove elevated permissions and temporary paths after use. Do not print full environments or credential-bearing config while troubleshooting.

## Supply-chain and dependency hygiene

Pin third-party actions to reviewed full SHAs with the intended version documented; pin images by digest; use repository lockfiles and registries; detect unresolved/yanked/substituted or unexpectedly updated inputs. Review transitive execution where practical. Do not refresh every dependency as a release side effect. Secret and supply-chain trust review routes to Sae.

## Verify and hand off

Use the project's supported validation path: workflow lint, a local build/test from a clean state, a negative fixture showing a failing gate stops promotion, artifact contents/digest, config references without values, migration compatibility, and rollback/recovery only at the level actually exercised and authorized. A live job/service/deploy needs its own observed evidence; a green build or passing plan is not a deployment.

Return the controller fields from [SKILL.md (return-to-Ritsuka contract)](SKILL.md#return-to-ritsuka-contract): scope, configuration diff, job/permission map, evidence (observations marked `Observed`/`Inference`/`Proposal`/`Unknown`), rollback plan, operational risks, handoffs and open questions. Send artifacts/rollout criteria and release readiness to Kaname (`xyn-16-rel`), secret/permission review to Sae (`xyn-15-sec`), incident root cause to Mayu (`xyn-12-dbg`); Rinne (`xyn-13-test`) performs independent QA. If required evidence cannot be produced in the available environment, mark it missing and name the prerequisite.