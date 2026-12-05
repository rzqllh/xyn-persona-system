# Ritsuko competency provenance

The WORKFLOW, the five reference docs and the local `tools/ci_lint.py` are original XYN procedural synthesis. No upstream code runs at runtime; the tool depends on the Python 3.13 standard library only. The pinned upstream texts below are integrated byte-exact under `upstream/` as decision-rule references. Every integrated file equals the repo-root `upstream/skills/<skill>/...` snapshot (sha256 verified); `upstream/` itself is verified by `py -3.13 tools/maintenance/upstream.py check` and is unchanged by this integration.

Revisions are taken from `upstream/sources.lock.json` and cross-checked against the matching `revision` in `upstream/manifest.json`.

| Source | Repo | Revision (lock == manifest) | License (legal file under `upstream/licenses/`) | Files integrated | Why |
|---|---|---|---|---|---|
| Superior delivery | https://github.com/KodekaTeam/superior-skills.git | `b600920ec07a4f3f426405882c42f77d5c245ad9` | MIT (`superior-skills/LICENSE`, sha256 `3df07c0cd972317e4afdef8bd7abfffbbf6a50045d1912e6c8c022216d27b303`) | `upstream/skills/superior-delivery/` (SKILL.md, 3 references) | Build-once-promote-digest, trust-path pipeline modelling, cache-as-acceleration, rollout strategies with preconditions/pause/rollback-vs-forward-recovery. Routed by [pipeline-design.md](pipeline-design.md), [artifacts-and-provenance.md](artifacts-and-provenance.md), [rollout-and-rollback.md](rollout-and-rollback.md), [iac-and-supply-chain.md](iac-and-supply-chain.md). |
| Superior reliability | https://github.com/KodekaTeam/superior-skills.git | `b600920ec07a4f3f426405882c42f77d5c245ad9` | MIT (same `superior-skills/LICENSE`) | `upstream/skills/superior-reliability/` (SKILL.md, 3 references) | SLI/SLO/error-budget from critical journeys, common-mode failure domains, bounded resilience, alert-for-action, restore-verified backups, incident learning as owned work. Routed by [observability-and-incident-response.md](observability-and-incident-response.md) and [iac-and-supply-chain.md](iac-and-supply-chain.md). |
| Finishing a development branch | https://github.com/obra/superpowers.git | `22f0b463e7a5e579904dd6211a520321035526f7` | MIT (`superpowers/LICENSE`, sha256 `a37e0e9697144819e1d965176ac4ae5bc3fa02d11e7812036bbcadf6dafe2400`) | `upstream/skills/finishing-a-development-branch/SKILL.md` | Verify-tests-before-integrate, environment detection, integration options, worktree cleanup. Routed by [SKILL.md](SKILL.md) route table. |
| Using git worktrees | https://github.com/obra/superpowers.git | `22f0b463e7a5e579904dd6211a520321035526f7` | MIT (same `superpowers/LICENSE`) | `upstream/skills/using-git-worktrees/SKILL.md` | Isolated workspace selection, ignored-directory guard, clean baseline. Declared in `runtime.json` core skills. Routed by [SKILL.md](SKILL.md) route table. |

Per-file sha256 of the integrated copies (all byte-identical to `upstream/`):

| File | sha256 |
|---|---|
| `superior-delivery/SKILL.md` | `198899379e922291c04e95ca82828e060b5c0a47aed9ba83b5d443a3a5dd0133` |
| `superior-delivery/references/artifacts-and-release-integrity.md` | `f0b020013479de2b6c580800f2b030e3e766e3013f2c82661a0f27379d760d0e` |
| `superior-delivery/references/pipelines-and-environment-promotion.md` | `182a5e389d57d95f195e3d3f6bfc7165f573c0e513a97c05797a4cb066bd9f94` |
| `superior-delivery/references/rollout-rollback-and-verification.md` | `76e5687814d0d9df20c5354c989a206ba40a0a95ed5476cf72ec88c3b7a952b7` |
| `superior-reliability/SKILL.md` | `0c0e2a64f733e9ff2f3c1603159e6ebe4f944f0c46c7199570bf39eb2cd50680` |
| `superior-reliability/references/objectives-and-risk-model.md` | `f94d93f984cc4273a18ce6d560dfaa62f4f1f5c4e6d2e842df91adbd3c258f14` |
| `superior-reliability/references/recovery-observability-and-operations.md` | `abcce23221dfa2239e8f0ae9d64011fdd2c747619b671c0666203be1f6f17ec7` |
| `superior-reliability/references/resilience-and-graceful-degradation.md` | `7024510be1a2ef2b6d9229753a0622d1f7a71d0eed6640d9795071507a49ff25` |
| `finishing-a-development-branch/SKILL.md` | `8db5a922b242dd4e1bf824cb91c13b3e8d8e8a86d6ceaf7f0774eb9cce909d65` |
| `using-git-worktrees/SKILL.md` | `8cfb86f121269e8f7f12361e6795c4f6738828340e28964c9229d365666c9edd` |

## Considered and not integrated

- `git-guardrails-claude-code`: not present under `upstream/skills/`. Not vendored, not referenced.
- `setup-pre-commit`: not vendored under `upstream/skills/`. Not referenced.
- Other `superior-*` and `xyeena-*` skills relevant to delivery were left out: shipping more text without a distinct rule adds payload, not depth. The five references cover pipeline, artifact, rollout, observability and IaC/supply-chain decisions; XYN governance covers dispatch and QA.
- Manifest snapshot associations previously recorded for XYN-10 (`actions-starter-workflows` `e3c451d60f119b71caebf13c98ac45da6e15b4b7`, `openai-skills` `49f948faa9258a0c61caceaf225e179651397431` gh-fix-ci) remain informational; their bodies are not shipped in this kit. The starter-workflow file lives only as a `LICENSE` attribution under `upstream/`.
- `xyeena` `f4d80365f78b355c8bc59598af958ae6bbb38a1d` remains a research candidate for XYN-10 per the manifest; not integrated.

## Local tool

`tools/ci_lint.py` is original XYN code (sha256 `a0f6930460b0d5c3f8bb2971e49c9c0a889e3ced8b33d49950788c33ece2b404`). Fixtures: `tools/fixtures/defective-workflow.yml` sha256 `3386f770d8b78ceab953cdb778579022d76ad75a2011afe7d909571113315f5d`, `tools/fixtures/clean-workflow.yml` sha256 `0936f5e7aa6b221e41da133fe36bdca8ecf0d04e7d192e7a3d8af7de689dac30`. The tool reads a limited YAML subset (documented in [tools/README.md](tools/README.md)) and checks: missing job `timeout-minutes`, mutable `uses:` refs, `pull_request_target` checking out the PR head, expression interpolation and secret expansion inside `run:`, and missing `permissions:`. It is offline, stdlib-only, and never edits workflows.

## Portable runtime selection

The portable generator retains the root `upstream/` tree for maintenance and copies only the upstream method files explicitly routed by this competency, their linked Markdown references within the same skill, and the source license attribution. These selected resources are byte-identical to the central snapshot. The remaining competency-local upstream tree is maintenance provenance and is not bundled.
