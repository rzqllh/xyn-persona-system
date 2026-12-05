# Pipeline design: stages, caching, parallelism, required checks

Routing: CI stage layout, trust boundaries, caches, matrix/parallelism, required checks. Upstream method: `upstream/skills/superior-delivery/SKILL.md` (Keep pipelines deterministic and least-privileged) and `references/pipelines-and-environment-promotion.md`.

## 1. Draw the trust path before the job graph

For each stage write one line: `inputs -> executor identity -> token scope -> secrets (by name) -> network -> artifact out -> consumer -> on-failure`.

Two classes must never share credentials:

- **Untrusted contribution path** — PRs from forks or branches not yet reviewed. Read-only token, no repository secrets, no write to shared registries or caches consumed by release jobs.
- **Trusted release path** — reviewed merge commits on protected branches. Secret-bearing, environment-gated, produces the artifact that will be promoted.

If a workflow needs both, split it. The classic mistake is a single `pull_request_target` workflow that labels PRs, checks out the PR head, runs build steps and pushes a package: now contributor-controlled code holds the release token. `ci_lint` flags this as `pr_target.head_checkout` / `permissions.pr_target_write_all`.

## 2. Stage layout that keeps evidence separable

| Stage | Proves | Executor | Output |
|---|---|---|---|
| Static checks / lint | style, types, `ci_lint`, lockfile diff sanity | read-only | report |
| Unit + integration tests | behavior against fixtures | read-only, no secrets | test report |
| Build / package | produces one artifact from one tree | build identity | registry image by digest or archive + checksum |
| Security / policy gate | secret scan, dependency policy, signature | read-only scanner identity | gated decision |
| Publish | uploads the approved artifact | write to registry | digest recorded |
| Deploy | applies the digest to an environment | environment-scoped identity | deployed revision id |
| Verify | health + business journey | read-only probe | verification report |

Rules:

- Pass immutable artifacts and machine-readable results between stages (`needs:`, artifact upload by digest), not "what got rebuilt".
- Do not rebuild after a gate approved a specific artifact. If a stage must rebuild, it is a different artifact with its own identity and must re-gate.
- Keep deploy and verify as separate jobs so verification failure is distinguishable from deploy failure.

## 3. Deterministic resolution

- Pin language runtimes and tools (`setup-python` with a concrete version or lockfile, container images by digest).
- Use the native lockfile install mode (`npm ci`, `pip install --require-hashes -r`, `poetry install --no-root`, `go mod download`, `cargo --locked`).
- Pin third-party actions by full 40-char commit SHA and record the intended tag in a comment or a `tools/versions` file so upgrades are reviewable.
- Build from a clean checkout; never let prior workspace state leak into the artifact.

## 4. Caching

A cache is untrusted acceleration data, not an artifact source of truth.

- Key = OS + runtime + toolchain + lockfile hash (e.g. `key: ${{ runner.os }}-py-${{ hashFiles('**/lock*') }}`).
- Restoration scope: a shared cache writable by untrusted PRs is a poisoning vector. Scope PR caches to the PR or omit them; never let the release job restore a cache populated by a fork.
- Keep secrets and release artifacts out of caches.
- Prove cold == warm: the same commit from an empty cache and a warm cache must produce equivalent results. If warm-only passes, the cache is hiding a missing input.

## 5. Parallelism, concurrency and cost

- `concurrency: { group: ${{ github.workflow }}-${{ github.ref }}, cancel-in-progress: true }` for verification to stop superseded runs.
- Serialize deployments per environment (`cancel-in-progress: false` for the deploy group) so two deploys never race.
- Matrix only over supported OS/runtime cells; each cell must be justified by a behavior difference you actually support. A matrix that doubles cost must name what it proves.
- Path filters must not exclude files that change required artifacts (build inputs, generated manifests, lockfiles).

Cost checklist before adding jobs/cells/replicas: expected minutes × price per minute, cache storage, registry storage, and whether the failing class it catches is reachable. State quota assumptions explicitly.

## 6. Required checks

- Enumerate the checks that gate merge/promotion and the invariant each protects.
- Prove the gate stops promotion with a negative fixture or an injected failure, not only a green happy path.
- Editing, skipping or making a required check optional to get a green run changes the delivery contract; it needs an explicit decision, not a quick fix.

## 7. Diagnosing a failing pipeline

1. Find the first causal failure; do not retry every stage blindly.
2. Classify: runner/provider outage, flaky test, invalid configuration, dependency outage, permission denial, or product defect. Correct at the owning boundary.
3. Reproduce locally from a clean checkout when possible; preserve logs with secrets redacted.
4. Retry only transient, idempotent operations with a bound.

## Checklist (printable)

- [ ] Every job has `timeout-minutes`.
- [ ] Workflow has top-level `permissions:`; jobs narrow further.
- [ ] Untrusted PR jobs cannot read secrets or write shared caches/registries.
- [ ] `uses:` are full SHAs; images by digest.
- [ ] Cache keys include lockfile hash; cold == warm verified.
- [ ] Verification cancels superseded runs; deploys are serialized.
- [ ] Required checks enumerated and shown to block promotion under a negative fixture.
- [ ] `ci_lint` run on the workflow directory; errors resolved, warnings triaged.