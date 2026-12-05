# Artifact provenance and pinning

Routing: versioning, build outputs, containers, packages, checksums, signing, SBOMs, registries, release metadata, promoting the same build. Upstream method: `upstream/skills/superior-delivery/references/artifacts-and-release-integrity.md`.

## Identity, not labels

A mutable tag (`app:latest`, `v1.2`) or a filename is a label. The identity you promote and roll back to is the content digest.

For each artifact record:

| Field | Example | Why |
|---|---|---|
| Source revision | commit SHA | ties the artifact to reviewed code |
| Toolchain | Python 3.13.x, Node 22.x, base image digest | reproducibility |
| Lockfile state | lockfile hash | dependency identity |
| Platform | `linux/amd64` | multi-arch is multiple artifacts |
| Digest | `sha256:...` / `@sha256:...` | immutable identity |
| Provenance | build workflow, builder identity, attestation if required | who built it from what |
| Signature | cosign/sigstore if policy requires | integrity |

A build timestamp is useful only when reproducibility permits it; do not make the artifact non-reproducible just to embed a time.

## Build once, promote the digest

```text
build (one tree, one lockfile) -> digest A, attest provenance
gate (scan, tests)             -> decision on digest A
publish                        -> registry records digest A
deploy staging                 -> reference digest A
promote prod                   -> reference the SAME digest A + approved config
```

If production is rebuilt separately, staging did not test the production artifact. Declare that as a distinct artifact with its own gating or eliminate the rebuild.

## Environment-neutral artifacts

Inject authorized runtime configuration and secret references at deploy time. Packages intended for broader distribution must not embed credentials, private endpoints or environment-only policy. Environment-specific compilation, when unavoidable, is a different artifact with its own verification.

## Pinning

- **Actions:** full 40-char commit SHA; document the intended tag so upgrades are reviewable. `ci_lint` reports a tag as a warning and a branch/mutable ref as an error.
- **Images:** digest (`image@sha256:...`), not `:latest` or a moving tag. Base images too.
- **Tools:** explicit versions from a lock or a pinned bootstrap; do not `curl | sh` an unpinned installer.
- **Modules/packages:** registries with integrity; review transitive build-step execution where practical.

## Inspect what you ship

- Required runtime files present; no secrets, `.env`, local caches, test credentials, debug assets or unrelated repo content.
- Containers: entrypoint, non-root user, ports, filesystem permissions, base-image policy, labels, architecture.
- Avoid duplicate package roots that inflate size or shadow the entrypoint.

## Release metadata

Follow the repository's version authority; update all required manifests atomically; keep unrelated metadata and schema URLs intact. Release notes and tags must match the packaged version. Never claim a tag/release/publication exists before it is created.

## Publishing boundary (external state)

Immediately before publishing confirm: destination, package identity, version availability, credentials, visibility, immutability. Do not overwrite an existing release unless the registry and project policy explicitly allow it. After publishing, retrieve the immutable result and compare its digest with the verified local artifact. Publishing is an external mutation; it requires owner authorization and is not part of "prepare a change".

## Rollback anchor

The digest you published is also the rollback target for the previous release. Keep a short, named list of known-good digests per environment, each tied to the source revision it was built from, and reference it in the [rollout and rollback](rollout-and-rollback.md) plan.