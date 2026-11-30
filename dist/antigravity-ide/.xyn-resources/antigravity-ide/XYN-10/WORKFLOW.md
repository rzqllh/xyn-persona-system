# Reproducible CI and deployment readiness

## Scope the pipeline and constraints

Read repository CI, lockfiles, build entry points and the supported environment matrix. Define what triggers verification, which artifacts and jobs depend on each other, and which failures must stop promotion. Distinguish untrusted contribution jobs from trusted release jobs. Record runtime/compiler versions, deployment owner, cost and quota budget, evidence retention and conditions for rollback.

## Design or repair jobs

| Decision | Procedure |
|---|---|
| Deterministic resolution | Pin language/tool versions and dependencies. Use native lockfile install modes. Pin third-party actions to reviewed immutable commits and document intended version. Verify from a clean checkout. |
| Minimal credentials | Default to read-only job permissions. Separate build and release credentials. Protect secrets from fork/untrusted jobs and log/caches; prefer short-lived credentials where the platform supports it. |
| Concurrency and cost | Cancel superseded verification for the same ref. Serialize deployments per environment. Restrict filters to paths that cannot affect required artifacts. Bound jobs and matrix to supported cases and justify additions with measured value. |
| Cache | Use keys including OS, runtime, toolchain and lockfile. Keep secrets and release artifacts out of caches. Verify cold and warm builds have the same behavior. |
| Produce once | Promote a validated artifact by content hash instead of rebuilding during deploy. Publish hashes and capture provenance where authorized. |
| Diagnose | Start with the first failing required job. Identify preconditions, affected ref, environmental difference and exact command. Reproduce from clean checkout if possible. Preserve logs with sensitive values redacted. |

Use static workflow lint when the project provides it, plus a local build/test command and a negative fixture or injected failure to show promotion stops. For infrastructure changes, review a plan and scopes first; apply only within existing owner authorization. Record service observability, signals for regression, rollback owner, and how to identify the most recent known-good version. Don't infer deploy success from a green build.

## Example and release handoff

For a multi-platform package, warm lint and pytest caches independently from the produced archive, run explicit platform tests on the relevant targets and build once from a fixed tree. Check that a failing platform test stops publication, a credential-free job has no write permissions, and validated artifact digests reach the candidate report. Document cold vs. hot build timing without claiming fleet savings from a single run.

Return workflow diff, job/permission map, local and host output evidence, deployment prerequisites, quota assumptions, alert/budget thresholds and a rollback plan. Send artifacts and rollout criteria to Kaname, scoped secrets review to Sae and independent check to Rinne. A live job, service or deploy needs its own observed evidence.
