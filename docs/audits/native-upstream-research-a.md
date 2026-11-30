# Native competency upstream research

Scope covers Ritsuka, Yukari, Fuyuka, Miori, Mayu, Rinne, Reika, Fumika, Yuzuki and Kiyora. Repository identities, pinned source paths and legal files below were checked through Git remote metadata, pinned raw responses, or the pre-existing `wip/assistant-draft` lock and snapshots. A draft snapshot is evidence of prior selection and supports reading the selected text. Its content integrity must still be compared against the canonical pin before redistribution. The pins identify the versions selected for research. This audit did not execute upstream code or install skills. It covers the listed source material and metadata.

## Candidate sources and selection

| Canonical source | Revision and license | Material examined and reuse boundary |
|---|---|---|
| [Superpowers](https://github.com/obra/superpowers) | `22f0b463e7a5e579904dd6211a520321035526f7`, MIT | Draft sources for planning, systematic debugging, test-driven development, code review and verification before completion. Adopt causal checks, task slicing and evidence freshness. XYN owns dispatch, review cadence and approvals. |
| [Matt Pocock Skills](https://github.com/mattpocock/skills) | `5863806dd4e15c63174bee4e7515a4256792ecfa`, MIT | Draft sources for diagnosing bugs, domain modeling, research, handoff and writing for agents. `grill-me` delegates to another skill, so it cannot establish a self-contained interview procedure on its own. Select primary-source research and repeatable diagnosis. Adapt handoff to XYN-scoped persistence. |
| [Xyeena](https://github.com/rzqllh/xyeena) | `f4d80365f78b355c8bc59598af958ae6bbb38a1d`, MIT plus `NOTICE.md` | Pinned legal files and draft procedures for planning, orchestration, context, handoff, engineering review and writing. Use scope locks, revision-based recovery, and separate intent, implementation and risk checks under XYN governance. |
| [Ponytail](https://github.com/DietrichGebert/ponytail) | `96608e078b2d5ea607c5c3b8b5a54d1c1fba6846`, MIT | Draft `ponytail-review` and simplicity methods motivate reading callers, assessing operating load and deleting only evidence-backed duplication. Correctness and compatibility take priority. |
| [Caveman](https://github.com/JuliusBrussee/caveman) | `a192894723a8f47e7f504c7b5041967ff1f18e55`, draft legal material includes `LICENSE`, `LICENSE-MIT`, `NOTICE` and `LICENSING.md` | Draft `investigate-first` and `safe-refactor` support falsifiable hypotheses and behavior-preservation boundaries. Verify applicable license by selected path before redistribution. |
| [Anti-slop](https://github.com/miqdadbadjuber/anti-slop) | `57b92d497a67c226b060b71c6f263c8631f37da4`, MIT plus per-path web quality notices | Root skill and domain-specific UI, human, code and copywriting procedures. Retain the purpose check and specific evidence. Preserve legitimate explanatory comments, operator terminology and functional UI labels. |
| [Anthropic Skills](https://github.com/anthropics/skills) | `e4bb5d960d87126ff3b3a8af1a104b7db67560ba`, selected skills carry Apache-2.0 `LICENSE.txt` | Draft selection includes `frontend-design`, `mcp-builder` and `webapp-testing`. The repository has no blanket root license. Review the selected subtree and applicable notices. |
| [Superior Skills](https://github.com/KodekaTeam/superior-skills) | Draft `b600920ec07a4f3f426405882c42f77d5c245ad9`, MIT according to draft legal material | Candidate selection exists in the draft. Audit individual procedures against already-covered competencies before adding a runtime adaptation. |
| [Simpul](https://github.com/rzqllh/SubagentBridge) | `9c754b6075dfa96863c7b4cb6e5aeb5002101eeb`, MIT | Repository identity and license checked on the canonical repo titled Simpul. Framework/runtime reference for host integration. Its Python dependencies are unnecessary for reading XYN competency procedures. |

## Miori-specific source research

| Canonical source | Revision and license | Method or reusable material |
|---|---|---|
| [Hallmark](https://github.com/Nutlope/hallmark) | `04977e15f3dfd6ee4b74c887dac3eb52665d6c92`, MIT | Art direction and design craft criteria from its skill. |
| [Impeccable](https://github.com/pbakaus/impeccable) | `d41d9860b0094dcb68030657da63461212835aaa`, Apache-2.0 plus `NOTICE.md` | Design critique and refinement methods. Separate text sources from bundled binaries and tooling. |
| [UI/UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | `7436a6e0b6dc3add7c12d5b6ef1ccd3d410dd7fd`, MIT | Design-system guidance and real search/core logic. Python scripts require a data and import audit before any adaptation. |
| [Taste Skill](https://github.com/Leonxlnx/taste-skill) | `f6b76575f949707b4e3c37cd86cb44b0b98643e8`, MIT | Layout, typography, controlled variation and anti-template checks. Inspect original repo paths when selecting files. Draft normalization uses `design-taste-frontend`. |
| [Huashu Design](https://github.com/alchaincyf/huashu-design) | `59065698ad63f87ea1532c126c87f488d4f93fd6` on `master`, MIT | Verified root `SKILL.md`, `README.md`, `LICENSE` and `package.json`. Package declares 3.5.0 at this pin. HTML-native composition and graphic-prototyping reference. Scripts and media require individual review. The English mirror is downstream. |
| [GSAP Skills](https://github.com/greensock/gsap-skills) | `aed9cfd3277740755f6bfc1155c7aa645403b760`, MIT | Core animation sequencing and animation performance. These procedures can inform runtime-independent choreography. The GSAP engine is a separate runtime dependency if a target product uses it. |
| [Google DESIGN.md](https://github.com/google-labs-code/design.md) | `db977b3c1d1f309269f43d5d17ae828d54bd6ae3`, Apache-2.0 | Format and design-system reference. Pinned README and CLI package metadata examined. CLI declares version 0.4.1 and Node >=18. Use the format concepts in native documentation without requiring the CLI. |
| [Awesome DESIGN.md](https://github.com/VoltAgent/awesome-design-md) | `fcc70284932276d085f01ef9f83edde90b1258cb`, MIT at repository level | Curated examples index. Each underlying brand artifact needs its own rights and provenance assessment before redistribution. |

## Synthesis decisions by persona

| Persona | Selected research methods | Integration decision |
|---|---|---|
| Ritsuka | Xyeena orchestration, Superpowers planning and evidence checks, Anti-slop scope discipline | Canonical XYN routing, authorization, and independent checker remain authoritative. |
| Yukari | Xyeena planning, Superpowers slicing, Matt Pocock domain modeling | Map observed needs to criteria, terminology, alternatives and unresolved owner choices. |
| Fuyuka | Matt Pocock primary-source research, Xyeena source/revision boundaries, Superpowers verification | Store claim-level evidence, pin the material compared and retain contradictory evidence separately. |
| Miori | Design sources above, Anti-slop UI and Anthropic frontend design | Use coherent art direction and design-system criteria. Preserve screenshots, viewport and interaction evidence without assuming visual tools are available. |
| Mayu | Matt Pocock diagnosis, Superpowers debugging, Caveman investigate-first | Build a minimal failure detector, vary one causal factor, and show a fresh regression result after an authorized fix. |
| Rinne | Superpowers TDD and verification, Anthropic webapp testing, Xyeena review | Derive tests from the requirement and fault model. Exercise the actual route and use host browser tools only when available. |
| Reika | Xyeena review, Ponytail review, Superpowers review and verification | Separate criteria, connected-code evidence and release risk. Keep XYN verdicts and decision ownership. |
| Fumika | Matt Pocock writing for agents, Anti-slop copywriting, Xyeena writing | Structure by reader job, ground commands and state transitions in source, preserve legitimate terminology. |
| Yuzuki | Matt Pocock handoff, Xyeena context and handoff, Superpowers evidence freshness | Produce minimum authorized restart packets with revision checks, explicit gaps and replay boundaries. |
| Kiyora | Caveman safe refactor, Ponytail simplification, Superpowers verification, Anti-slop code | Compare representative behavior before and after; inspect dynamic callers and public contracts before removal. |

Repository HEADs and release tags can move. A source path, release asset, dependency, script or asset omitted from the selection above remains outside this assessment. The independent review and integration manifest must identify the exact selected bytes and legal material for any redistributed snapshot.
## Addendum candidate dispositions for the seven authored kits

The owner addendum names additional candidates. Their current default-branch object IDs were observed with `git ls-remote --symref ... HEAD` on 2026-11-29. This verifies a reachable repository HEAD, not tagged version, source suitability, license, security or a compatibility audit. Since these candidates were not selected for redistribution, no source snapshot was acquired and no license or code claim is made here.

| Persona | Candidate | Observed HEAD and disposition |
|---|---|---|
| Yukari | `github/spec-kit` | `f2010547121b3351e4923fe467205079e4593a32`; specification toolkit. Not selected pending review of workflow fit and legal scope. Local criteria table directly covers the evaluation need. |
| Yukari | `Fission-AI/OpenSpec` | `bf31e0b5d18a225809daff8c65d2f081d5178c97`; spec workflow framework. Not selected for the current kit because a framework is not needed for its local elicitation and traceability procedures. |
| Fuyuka | `assafelovic/gpt-researcher` | `38bfe6814ef48dd9b8787b5f851a3c18236848ef`; hosted/tooling-oriented research application candidate. Not selected as a required dependency because source discovery must be host-agnostic and local-evidence capable. Further source/license audit remains unperformed. |
| Fuyuka | `langchain-ai/open_deep_research` | `1b7d2e80db9faa586165c60e09096dbbfd483a64`; research agent implementation. Not selected as a runtime because research competency must not require one provider or agent framework. Source and license not audited here. |
| Mayu | `getsentry/sentry` | `8dd7ca92a1d8dc717eacb352d04ed38a68d91d42`; large observability application and SDK project. Not vendored as diagnostic knowledge. Its deployment/runtime dependencies are outside a portable persona kit. Source/license not audited here. |
| Mayu | `microsoft/playwright` | `a804c193562095b0da20e5d4679fa87e4c8e5563`; browser automation framework. Keep browser diagnosis conditional on host-installed runner and browser. No runtime package is bundled in this kit. Source/license not audited here. |
| Reika | `trailofbits/skills` | `149d7b21f4067765b82e67029730b42d228ef4b4`; security/review skills candidate. Not selected pending per-skill provenance and license audit; current audit kit focuses on general quality findings. |
| Reika | `semgrep/semgrep-rules` | `a5ad1714f00c9f7fde980cab0ea1d6dc6d414fd2`; rule corpus. Rules require language and license-level filtering and are not a substitute for behavior review. Not redistributed. |
| Reika | `ossf/scorecard` | `4c48271472229429091d1e65621856a377c13982`; executable supply-chain scoring tool. Optional environment tool, not a persona runtime prerequisite. Not installed or executed. |
| Fumika | `google/styleguide` | `8bdadbb0732b387aaa26f553dd9033484d1a2071`; style reference. Not needed for task accuracy or audience-fit documentation. Legal terms were not audited, so no content copied. |
| Fumika | `errata-ai/vale` | `e2c4d9714de804c2bc2a559c13792c8091b056b0`; documentation lint tool. Could be an optional checker but not necessary to compose or resolve the documented example. Not installed. |
| Fumika | `DavidAnson/markdownlint` | `92992da11c2da77f8c4261378563098f3dc77f80`; executable lint tool. Optional format validation, not embedded writing competence. Not installed. |
| Yuzuki | `letta-ai/letta` | `8816d3a8516893bfdc0fa14bfb1235226012e295`; stateful memory platform/runtime. Excluded as a required service to preserve local-first memory isolation. Not installed; no license/source audit here. |
| Yuzuki | `mem0ai/mem0` | `cae3d8cda89437863e047a311688d7f44cceef60`; memory infrastructure candidate. Excluded as an external service dependency. Not installed; no license/source audit here. |
| Yuzuki | `langchain-ai/langmem` | `4beb9c36a40953f09357e5b2dd62ecc726f22d13`; framework-specific memory package. Excluded as a runtime dependency. Not installed; no license/source audit here. |
| Kiyora | `webpro-nl/knip` | `3597d2c615b858f86f90bce29caebf6723cb116b`; JavaScript/TypeScript unused-export/package checker. Not selected as universal authority because registries, dynamic loading and other languages still need direct inspection. Not installed. |
| Kiyora | `ast-grep/ast-grep` | `049148d2afdd7969ec4ae89c6ff9c3f14ae399d7`; AST query tooling. Optional task-specific aid, not necessary to describe the behavior-preserving process. Not installed. |
| Kiyora | `semgrep/semgrep` | `c4dbe9ee2fc6d0022ba02ef6b97c5954ed9549e3`; static analysis tool. Optional checker; findings require local verification and cannot establish safe deletion alone. Not installed. |

These entries are discovery dispositions only. In particular, Git HEAD identifiers are not approved pins for redistributable content. The installed kit requires only XYN files and the host's ordinary language/test tools for a specific task. It does not depend on these repositories.
