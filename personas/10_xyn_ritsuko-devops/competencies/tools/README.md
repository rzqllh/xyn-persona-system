# ci_lint: limited GitHub Actions safety lint

Static, offline specs-reviewer for `.github/workflows/*.yml`. Pure Python 3.13 standard library; no PyYAML, no network, no third-party packages. Read-only: it never edits workflows.

## Run

```text
py -3.13 personas/10_xyn_ritsuko-devops/competencies/tools/ci_lint.py                        # default target .github/workflows
py -3.13 personas/10_xyn_ritsuko-devops/competencies/tools/ci_lint.py path/to/workflows     # your directory or one file
py -3.13 personas/10_xyn_ritsuko-devops/competencies/tools/ci_lint.py --json path/to/file.yml
```

Set `PYTHONDONTWRITEBYTECODE=1` so no `__pycache__` appears. File names are reported relative to `--workdir` (default `.`).

Exit codes: `0` no errors (warnings allowed), `1` at least one error, `2` bad invocation or unreadable input. Only errors fail the run.

## Rules

| Rule id | Severity | Fires when |
|---|---|---|
| `job.timeout` | error | a job has no `timeout-minutes` |
| `uses.ref` | error | `uses:` points at a branch or other mutable ref (`@main`, `@refs/heads/x`, arbitrary non-semver) |
| `uses.ref` | warning | `uses:` points at a version tag (`@v4`, `@v3.5.0`) |
| `pr_target.head_checkout` | error | `pull_request_target` workflow checks out the PR head (`github.event.pull_request.head.sha\|ref\|label` or `github.head_ref` in a step `ref:`) |
| `permissions.pr_target_write_all` | error | `pull_request_target` with no explicit `permissions:` (default token) or a job `permissions: write-all` |
| `run.injection` | error | `${{ github.event.* }}` or `${{ inputs.* }}` interpolated inside `run:` |
| `secret.echo` | error | `${{ secrets.* }}` expanded inside `run:` (`echo ${{ secrets.X }}`) |
| `secret.set_x` | error | `set -x` / `set -ex` in a step whose `run:` references a secret |
| `permissions.workflow` | warning | no top-level `permissions:` |
| `permissions.job` | warning | a job has no `permissions:` and the workflow has none either |
| `jobs.empty` | warning | the subset reader parsed no jobs (usually a syntax form it cannot read) |

Accepted `uses:` forms: a full lowercase 40-char commit SHA, `docker://...`, and local `./path`.

## YAML subset (what the reader supports)

This is a line/indent reader, not a YAML parser. It expects:

- Block mappings and block sequences only, with indentation in spaces (tabs are expanded to two spaces).
- Literal/folded block scalars (`run: |`, `run: >`) treated as opaque multi-line bodies.
- Plain or quoted scalar values on one line; trailing `# comments` after whitespace are stripped.
- Job ids and step keys as ordinary mapping keys.

## Limits (read before trusting a clean result)

- Flow mappings inside jobs (`with: {a: b}`), anchors/aliases/merge keys (`<<:`), and multi-document files are not expanded. A `ref:` inside a flow mapping is not seen.
- `if:` expressions, `needs`, `matrix`, `services`, reusable `uses:` workflows and composite-action internals are not analysed.
- `pull_request_target` detection trusts the events under `on:`; events supplied through unusual layout may be missed, in which case no PR-target checks run (the `jobs.empty`/absence of findings is not proof of safety).
- Secret/health checks are textual. `set -x` is matched anywhere in the step, including inside strings; a secret placed only in `env:` and consumed via `$SECRET` is not flagged by `secret.echo` (that is intended, it is the safe form).
- Version-tag classification is heuristic; a tag that is genuinely immutable and not semver-like is reported as an error (mutable ref) until reviewed.
- It never proves a workflow is correct or runs. A clean result means these specific patterns are absent, not that the pipeline, permissions model or supply chain are safe. Pair it with `actionlint` where installed and with human review.

## Fixtures

| File | Purpose |
|---|---|
| `fixtures/defective-workflow.yml` | exercises every rule; expect 8 errors, 3 warnings, exit 1 |
| `fixtures/clean-workflow.yml` | pinned SHAs, timeouts, explicit permissions, env-passed event data; expect 0/0, exit 0 |

Run both from the repository root:

```text
py -3.13 personas/10_xyn_ritsuko-devops/competencies/tools/ci_lint.py --workdir personas/10_xyn_ritsuko-devops/competencies/tools/fixtures personas/10_xyn_ritsuko-devops/competencies/tools/fixtures/defective-workflow.yml
py -3.13 personas/10_xyn_ritsuko-devops/competencies/tools/ci_lint.py --workdir personas/10_xyn_ritsuko-devops/competencies/tools/fixtures personas/10_xyn_ritsuko-devops/competencies/tools/fixtures/clean-workflow.yml
```