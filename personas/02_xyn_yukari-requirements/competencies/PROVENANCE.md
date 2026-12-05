# Yukari competency provenance

`SKILL.md`, `WORKFLOW.md`, the reference docs under `references/` and `tools/` are original XYN procedural synthesis. The pinned upstream texts below are integrated byte-exact under `upstream/` as decision-rule references only. Nothing upstream runs at runtime; `tools/spec_lint.py` depends only on the Python standard library. Revisions come from `upstream/sources.lock.json`.

| Source | Repository | Revision | License (legal file under `upstream/licenses/`) | Files integrated | How used |
|---|---|---|---|---|---|
| Xyeena | https://github.com/rzqllh/xyeena.git | `f4d80365f78b355c8bc59598af958ae6bbb38a1d` | MIT + NOTICE (`xyeena/LICENSE` sha256 `0a3002443f2f28fb518c3077b6ebaa91ebc9b34e91e8e850b8f05561eb8120ca`, `NOTICE.md` `28436acde719ada545ba17d3e9b6e342405e404534fbd44b187b87c78cb36ced`) | `upstream/skills/xyeena-grill/` (SKILL, capability.json, references/procedure.md), `upstream/skills/xyeena-plan/` (SKILL, capability.json, references/procedure.md) | Decision graph and question frontier (≤5 non-redundant owner questions, unsettled prerequisites block downstream, `DECISION_GRAPH_BLOCKED` instead of fake consensus); objective/constraint/exclusion mapping and proof-per-task, routed to planners |
| Superpowers | https://github.com/obra/superpowers.git | `22f0b463e7a5e579904dd6211a520321035526f7` | MIT (`superpowers/LICENSE` sha256 `a37e0e9697144819e1d965176ac4ae5bc3fa02d11e7812036bbcadf6dafe2400`) | `upstream/skills/brainstorming/` (SKILL, builder-check-prompt.md, visual-companion.md, scripts/*), `upstream/skills/writing-plans/SKILL.md` | Design-doc gate before build (approval covers only what was shown); spec-derived plan must cite `R-NN`/`AC-NN` and a proving command. Wrapper scripts are inert reference text and never executed |
| Matt Pocock Skills | https://github.com/mattpocock/skills.git | `5863806dd4e15c63174bee4e7515a4256792ecfa` | MIT (`mattpocock-skills/LICENSE` sha256 `0e7ac423bf2c6e223b7c5b156f8cf72da49d748e56a1641402c31f22ad07dbb5`) | `upstream/skills/domain-modeling/` (SKILL, GLOSSARY-FORMAT.md, ADR-FORMAT.md, agents/openai.yaml), `upstream/skills/grill-me/` (SKILL, agents/openai.yaml) | One canonical term per concept; ADR only for hard-to-reverse, surprising, real trade-offs; `grill-me` as the session interview entry point |
| Superior skills | https://github.com/KodekaTeam/superior-skills.git | `b600920ec07a4f3f426405882c42f77d5c245ad9` | MIT (`superior-skills/LICENSE` sha256 `3df07c0cd972317e4afdef8bd7abfffbbf6a50045d1912e6c8c022216d27b303`) | `upstream/skills/superior-logic/` (SKILL, references/contract-evolution-and-workflows.md), `upstream/skills/superior-testing/` (SKILL, references/test-strategy-and-levels.md, references/reliable-test-design.md) | Trusted/untrusted input, invariants, expected failure/retry/duplicate/ordering conditions; narrowest credible test level, contract tests, controlled time and randomness, no retry-hiding-flake |

Every integrated file is byte-identical to its snapshot under `upstream/` (SHA-256 checked, 20 reference files and 5 legal files, 0 mismatches on 2026-11-30). Representative hashes: `xyeena-grill/references/procedure.md` `8662f32ef793af5840a7313a9e038ba138f15a1cf5a8710476d8bc6896a02d63`, `brainstorming/SKILL.md` `2c9ca71f94886f9ca9f4aef055f7cafb3e1a9bdf3aeebf8f4cb547c69405d207`, `domain-modeling/SKILL.md` `7b925d7b1e341a2eeae33ad68a8a8c0ab889a38ddd22a7598e4c240e5a7556a3`, `superior-testing/SKILL.md` `b40a517a36336939a1d2b1f49c146d6120c81ff6af2b5fd69d884cd9ce295cfd`, `writing-plans/SKILL.md` `a6c67c1900064347c2a329990dd3c555657c51c3ec53b259a08aa01a2c26139a`. Re-run `py tools/maintenance/upstream.py check` to confirm the central snapshot.

## Considered and not integrated

- `grilling` (referenced by `grill-me/SKILL.md`): not present under `upstream/skills/`, so no snapshot was copied. The interview method is covered by `xyeena-grill` and the original [Elicitation and ambiguity](references/elicitation-and-ambiguity.md).
- `research`: a three-line delegation instruction to spawn a background agent; no decision rule beyond "primary sources, cite, write to Markdown", already stated in `WORKFLOW.md`. Not redistributed.
- `superior-ux`, `superior-architecture`, `antislop-copywriting`: not selected for this kit's decisions; design and copy routes stay with Miori and Fumika.
- `superior-logic/references/contract-evolution-and-workflows.md` is linked from its `SKILL.md` (line 24) but absent from the central `upstream/manifest.json` file list; it was copied directly from the byte-identical `upstream/` snapshot. Maintainers should add it to the manifest on the next snapshot refresh.

## Local tool

`tools/spec_lint.py` is original XYN code (sha256 `45ae91bbd3bde860b0bbc79f6a6326726d0febfa241cd5e7d57664e368c324e6`). Its determinism and expected results are documented in [tools/README.md](tools/README.md). Fixtures are fictional; they demonstrate the linter on one clean and one degraded spec and are not evidence that any real project's requirements were verified.

All integrated and local content here is for XYN's own agent use. The upstream licenses and the Xyeena `NOTICE.md` are preserved alongside the copied text; comply with them before redistributing this directory.

## Portable runtime selection

The portable generator retains the root `upstream/` tree for maintenance and copies only the upstream method files explicitly routed by this competency, their linked Markdown references within the same skill, and the source license attribution. These selected resources are byte-identical to the central snapshot. The remaining competency-local upstream tree is maintenance provenance and is not bundled.
