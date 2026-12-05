# Secrets and supply-chain review

Depth reference for the secrets-lifecycle, supply-chain, and credential-least-privilege passes in [Workflow](WORKFLOW.md) step 3. Rules from `xyeena-security` (secrets/redaction/defaults, dependency provenance) and `superior-api-security` (secrets only in approved stores; never in URLs/bundles/logs; dependency inventory). The executable helper is [`tools/secret_scan.py`](tools/README.md).

## Secret lifecycle model

Every secret has a lifecycle; defects can sit at any stage.

| Stage | What to verify | Evidence |
|---|---|---|
| **Create** | generated with adequate entropy by maintained tooling; not hand-made or predictable | generator/tool; format |
| **Store** | secret store / env injected at runtime / KMS; not in repo, image layer, client bundle, URL | config refs; `.gitignore`/`.dockerignore`; bundle grep |
| **Use** | least-scoped credential for the one consumer; not passed through logs/errors/telemetry; not exported to unrelated workers | consumer scopes; log redaction filters |
| **Rotate** | rotation procedure and owner; overlap window for verifiers | rotation doc/config |
| **Revoke** | immediate revocation on compromise; old key invalidated | revoke path |
| **Detect** | alerting on use of retired/leaked keys where provider supports it | audit/monitoring |

A secret missing any of these is a finding even if not currently leaked (e.g. valid key with no rotation owner is Medium; key committed in git history is Critical).

## What counts as a leak (and the redaction rule)

Leaks to look for: literals in source; committed `.env`/`*.pem`/`id_*`/keystore; secrets in Dockerfile `ENV`, compose, CI YAML; secrets in client bundle (frontend env with `VITE_`/`NEXT_PUBLIC_` prefix that is actually secret); secret in URL query/path; secret in logs, error bodies, analytics, crash reports, stack traces; secrets in test fixtures and docs.

**Never print the secret.** Report location (file:line), type, and the redacted fingerprint from `secret_scan.py` (`prefix…len=N…sha256=xxxxxxxx`, a per-finding salt, not a raw hash the attacker can precompute against a dictionary). If a secret may already be live-leaked, the remediation is **rotate first**, then remove from history — the hard veto stays until rotation is evidenced.

`tools/secret_scan.py` is a fast local screen: AWS access key ids, private-key headers, JWTs, GitHub/Slack/Stripe-style tokens, generic `password = "…"`, committed `.env` with values, private-key files, POSIX world-writable secret files (when mode is available), optional high-entropy strings in config files. It **redacts** all findings, supports `--json` and `--exclude`, exits `1` on findings. Its `CLEAN` means "no match by these rules on these files"; it is **not** a substitute for history scanning (`gitleaks`/`git log -p` over full history) and not proof of absence.

## Private keys and `world-writable` checks

- Private-key files (any path containing `id_rsa`, `id_ed25519`, `*.pem`, `*.key`) and a `-----BEGIN … PRIVATE KEY-----` header in any file → Critical-class handling.
- On POSIX, a secret file with mode other-permission `o+w` (or group-writable on a group with unexpected members) is exposable to other users; the scanner reports `world-writable` when `st_mode` is available and skips the check on filesystems that do not expose POSIX modes.
- Confirm file perms are owned by the service user and `0600`/`0640`.

## Dependency and supply-chain review

Enumerate dependencies from **lockfiles and manifests** — `package-lock.json`/`pnpm-lock.yaml`/`yarn.lock`, `poetry.lock`/`requirements*.txt`/`uv.lock`, `go.sum`, `Cargo.lock`, `Gemfile.lock`, `composer.lock`. For each:

- **Pinning.** Exact versions or lockfile integrity hashes; ranges without a lock are drift risk. Unpinned git dependencies and floating tags (`@latest`, `branch`) are findings.
- **Provenance.** Typosquat/homoglyph names, packages newly changed owner with sudden popularity, pre/post-install scripts that execute code (`npm` install scripts, `setup.py`), registry not the trusted one.
- **Integrity.** Lockfile hashes present; digest-pinned container images (`@sha256:…`) not just `:latest`.
- **Known vulnerable versions.** Only with **current local evidence**: an OSV/NVD database or `osv-scanner`/`npm audit`/`pip-audit` output run in this environment. Without it, report `TOOL_UNAVAILABLE / UNVERIFIED`; do **not** assert a "CVE-free" gate from memory. (Runtime rubric: High/Critical vulns gate release.)
- **License/provenance of vendored code** in `upstream/` — pinned and licensed, not silently edited (this repo maintains byte-exact copies; see the project's `upstream.py check`).

## CI and build identity

- Workflow permissions explicit and minimal (`permissions: contents: read` by default; elevate per job). `pull_request_target` with untrusted checkout, `${{ github.event.* }}` interpolated into `run:` (script injection), secrets available to fork-triggered jobs — all findings.
- Artifacts built from untrusted input must not consume long-lived publication credentials; prefer OIDC to short-lived cloud roles over stored keys.
- Reproducibility/provenance: who can push the image/chart, and is it signed/attested.

## Least privilege for credentials

One credential per consumer per environment; scopes = verbs × resources actually used; read vs write separated; no shared "everything" service account across teams; short-lived where possible. A credential with wildcard scope that a narrower one would satisfy is a finding (recommend shrink), and sharing a credential across trust zones (dev, prod, multiple tenants) is a finding.

## Checklist

- [ ] Each secret's create/store/use/rotate/revoke/detect stage inspected.
- [ ] `secret_scan.py` run on scoped tree; findings redacted; no raw secret in report.
- [ ] History-scan gap stated explicitly (tool or `UNVERIFIED`).
- [ ] Private-key files and world-writable secret perms checked.
- [ ] Dependencies pinned with integrity; provenance/typosquat/install-scripts reviewed.
- [ ] Vulnerability claim backed by current local tool output or marked `TOOL_UNAVAILABLE`.
- [ ] CI permissions minimal; OIDC over static keys; no script injection.
- [ ] Credentials per-consumer and least-scoped.