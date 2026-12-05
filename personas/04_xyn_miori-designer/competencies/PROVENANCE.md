# Miori competency provenance

`SKILL.md`, `design-system.md`, `research-and-direction.md`, `interaction-and-motion.md`, `visual-review.md`, the worked case (`reference-case/`), `design_lint.py`, `design-md/export_css.py` and the focused `design-library/` (command, five curated CSVs and its license) are original or adapted XYN work. The selected upstream skills listed below are integrated byte-exact under `upstream/skills/` and `upstream/licenses/` as decision-rule and citation references only. No upstream file is executed at runtime; the local tools use only the Python standard library. Revisions are checked against `upstream/manifest.json` and, where a source is present there, `upstream/sources.lock.json`. Huashu Design and design.md have manifest records but no source-lock entries and are central development references only, as detailed below. File hashes are recorded in the central manifest and were re-confirmed against the central source snapshot.

## Layout

- `upstream/skills/<skill>/` - byte-exact copies of `upstream/skills/<skill>/` from the repo-root central snapshot.
- `upstream/licenses/<source>/<license-file>` - byte-exact copies from `upstream/licenses/<source>/...`. `hallmark` also ships its license inside the skill, so it sits at `upstream/licenses/hallmark/LICENSE` as well as `upstream/skills/hallmark/LICENSE`; `ui-ux-pro-max` vendors the `ui-styling` license, kept at `upstream/licenses/ui-ux-pro-max/licenses/ui-styling/LICENSE.txt`.

| Source (lock id) | Repository | Revision (`upstream/sources.lock.json`) | License file(s) integrated | Skills integrated | How used |
|---|---|---|---|---|---|
| Hallmark (`hallmark`) | https://github.com/Nutlope/hallmark | `04977e15f3dfd6ee4b74c887dac3eb52665d6c92` | MIT - `licenses/hallmark/LICENSE` | `hallmark/` (SKILL, 10 references) | Content-grounded direction, brand as input, gates and craft floor, layout and macrostructure, interaction states, microinteractions, responsive reflow |
| Impeccable (`impeccable`) | https://github.com/pbakaus/impeccable | `d41d9860b0094dcb68030657da63461212835aaa` | Apache-2.0 + notice - `licenses/impeccable/LICENSE`, `licenses/impeccable/NOTICE.md` | `impeccable/` (SKILL, 5 references) | Critique of a specific experience, rubric, smallest correction, polish, animation quality bar |
| Superior skills (`superior-skills`) | https://github.com/KodekaTeam/superior-skills | `b600920ec07a4f3f426405882c42f77d5c245ad9` | MIT - `licenses/superior-skills/LICENSE` | `superior-ui/` (SKILL, 4 references), `superior-responsive/` (SKILL, 2 references), `superior-ui-audit/` (SKILL, 1 reference) | Visual thesis, design recreation, product integrity, motion/rendering guardrails, regional responsive composition, viewport/safe-area input, focused audit and change plan |
| UI/UX Pro Max (`ui-ux-pro-max`) | https://github.com/nextlevelbuilder/ui-ux-pro-max-skill | `7436a6e0b6dc3add7c12d5b6ef1ccd3d410dd7fd` | MIT - `licenses/ui-ux-pro-max/LICENSE`; vendored `ui-styling` license - `licenses/ui-ux-pro-max/licenses/ui-styling/LICENSE.txt` | `design-system/` (SKILL, 7 references, `scripts/validate-tokens.cjs`, `scripts/generate-tokens.cjs`, `templates/design-tokens-starter.json`), `ui-ux-pro-max/` (SKILL, `references/pro-rules.md`) | Three-layer token architecture, component specs and states, Tailwind mapping, token validator for citation; deterministic search method behind the focused local `design-library/` |
| GSAP skills (`gsap-skills`) | https://github.com/greensock/gsap-skills | `aed9cfd3277740755f6bfc1155c7aa645403b760` | MIT - `licenses/gsap-skills/LICENSE` | `gsap-core/`, `gsap-performance/` (SKILL each) | Timing, compositor-friendly transitions, scoped disposal, reduced motion |
| Anti-slop (`anti-slop`) | https://github.com/miqdadbadjuber/anti-slop | `57b92d497a67c226b060b71c6f263c8631f37da4` | MIT - `licenses/anti-slop/LICENSE`; selected web-quality notice - `licenses/anti-slop/skills/antislop-ui/LICENSE-web-quality-skills` | `antislop-ui/` (SKILL, 2 references, selected notice) | Whether each visible element supports a task; web baseline and Core Web Vitals |
| Anthropic skills (`anthropic-skills`) | https://github.com/anthropics/skills | `e4bb5d960d87126ff3b3a8af1a104b7db67560ba` | Apache-2.0 (selected skills) - `licenses/anthropic-skills/skills/frontend-design/LICENSE.txt`, `.../webapp-testing/LICENSE.txt`; `licenses/anthropic-skills/THIRD_PARTY_NOTICES.md` | `frontend-design/` (SKILL), `webapp-testing/` (SKILL, `scripts/with_server.py`, 3 examples) | Distinct visual decision grounded in the product; capture actual application states for critique |
| Matt Pocock Skills (`mattpocock-skills`) | https://github.com/mattpocock/skills | `5863806dd4e15c63174bee4e7515a4256792ecfa` | MIT - `licenses/mattpocock-skills/LICENSE` | `domain-modeling/` (SKILL, GLOSSARY-FORMAT.md, ADR-FORMAT.md, agents/openai.yaml) | Distinguish a user task, a route, an affected section and alternative itineraries |
| Taste Skill (`taste-skill`) | https://github.com/Leonxlnx/taste-skill | `f6b76575f949707b4e3c37cd86cb44b0b98643e8` | MIT - `licenses/taste-skill/LICENSE` | **No skill text vendored.** `upstream/skills/taste-skill/` is absent from the central snapshot; the lock pins the revision and the manifest lists the SKILL file, so only the license is copied | Method only: tie typography, density and composition to the real task; no upstream text to cite |

## Central development references not integrated into the persona bundle

These sources are present in the repository-wide development snapshot and manifest. They are not copied into Miori's `competencies/upstream/skills/` or `competencies/upstream/licenses/` trees, so they are not claimed as embedded runtime resources. Their manifest commit and file hashes were checked against the central snapshot. Neither source has an entry in `upstream/sources.lock.json`.

| Source | Manifest pin and license | Central files verified | Actual relationship to Miori |
|---|---|---|---|
| Huashu Design (`huashu-design`) — `alchaincyf/huashu-design` | Commit `59065698ad63f87ea1532c126c87f488d4f93fd6`; MIT | `upstream/sources/huashu-design/SKILL.md`, `package.json`; license at `upstream/licenses/huashu-design/LICENSE`. All three match the SHA-256 values recorded in `upstream/manifest.json`. | The source is retained for repository-level development reference only. No Huashu skill text or executable is integrated into Miori's competency bundle. The previous claim that its method was integrated for HTML prototyping is withdrawn. |
| Google DESIGN.md (`design-md`) — `google-labs-code/design.md` | Commit `db977b3c1d1f309269f43d5d17ae828d54bd6ae3`; Apache-2.0 | `upstream/sources/design-md/README.md`, `packages/cli/package.json`; license at `upstream/licenses/design-md/LICENSE`. All three match the SHA-256 values recorded in `upstream/manifest.json`. | The README describes a format combining design tokens and rationale. Miori's `design-md/export_css.py` is an XYN-authored exporter for a documented subset of the local `reference-case/DESIGN.md` format. It does not include or execute the upstream CLI, and this source is not in Miori's competency bundle. |
| Awesome DESIGN.md (`awesome-design-md`) — `VoltAgent/awesome-design-md` | Commit `fcc70284932276d085f01ef9f83edde90b1258cb`; MIT | `upstream/sources/awesome-design-md/README.md`; license at `upstream/licenses/awesome-design-md/LICENSE`. Both match their SHA-256 values in `upstream/manifest.json`. | A repository-level research index retained for development context. It has no `sources.lock.json` entry, is not copied into Miori's competency bundle, and does not establish integration of any indexed brand files. |

The central `upstream/manifest.json` lists, for some sources, a license at a repository root (`hallmark/LICENSE`, `impeccable/LICENSE`, `superior-skills/LICENSE`, `gsap-skills/LICENSE`, `ui-ux-pro-max/LICENSE`, `anti-slop/LICENSE`, `mattpocock-skills/LICENSE`, `taste-skill/LICENSE`, `anthropic-skills/THIRD_PARTY_NOTICES.md`) and skill roots such as `hallmark/skills/hallmark/`, `impeccable/.agents/skills/impeccable/` and `ui-ux-pro-max/.claude/skills/...`. Those exact paths are not materialized in the central snapshot; the files above are the materialized, hash-matched copies actually vendored, and each is the same license text as the corresponding manifest entry. Huashu Design and design.md files are retained under the central `upstream/sources/` and `upstream/licenses/` trees only, not in Miori's persona bundle.

Byte checks: every file under `upstream/` here equals `upstream/<same relative path>` in the repo-root snapshot. Result for this kit: `files=409 mismatches=0`. No binary files (`.ttf` or other) are present under `upstream/`.

All vendored files verified by SHA-256 (lowercase). Skill files, relative to `upstream/skills/`:

| File | sha256 |
|---|---|

| `hallmark/SKILL.md` | `25a1ff92d925b2389e8409f42fb8ad7e033fceca8b5d1f07ed4ca4c28da53dc3` |
| `hallmark/LICENSE` | `06088a8b94598626f27612dea42300154bf7be967c85d9d3eee4490cb056af7d` |
| `hallmark/references/direction.md` | `19e00099e95be52df2ae893881e29a23cd7a5ee5dc8434a87588376818851642` |
| `hallmark/references/gates.md` | `63ad234a1acab5e081dfe8ecf2331518a43cbf42760dc5c6ababfb24d7b3e50c` |
| `hallmark/references/responsive.md` | `7ed0cd54fda3351be9e7b5514ebf4a5306a837cf3d893b31e96c7fd490b348ea` |
| `hallmark/references/craft.md` | `1b7b40f81f0fe1c04dce133696182ca1229d16162f8f3203603f24a0f585c41c` |
| `hallmark/references/brand-truth.md` | `01c17c45d3b213f80ef28c93548d1b99aa2afad75ed8b236811ba56169c3f068` |
| `hallmark/references/layout.md` | `fa904b5b46f19ca08ee325c99deb1cf30c67acb00106e7b74945c30e428c7eab` |
| `hallmark/references/macrostructures.md` | `3389dbc0434bd9a6161896a19b4ec6664859d49f1b0329cd0e8fae6f045e1c43` |
| `hallmark/references/microinteractions.md` | `e7ec31f08e58edcdb8986fc57d276466c1f7b08445756f3a7cf6f46e8b5a8c8e` |
| `hallmark/references/interaction-and-states.md` | `08e232008734fce86b1ec6085db72342e90d2f855351eb84f20ea3799fe0808a` |

#### `impeccable/`

| File | sha256 |
|---|---|
| `impeccable/SKILL.md` | `12d15997482e6d0734c5f2dcc4f62cea7bcba19953940214cffa5c6a7758aa93` |
| `impeccable/reference/critique.md` | `945c46add59c1519b137263b1dc7b68d631f65f4e48c6bac1a944499dbbbdb42` |
| `impeccable/reference/critique-rubric.md` | `ba070404e3f61c62b40c25a5d096b803825408de12a0fbb559b1587c89692866` |
| `impeccable/reference/craft-floor.md` | `808a50e0e6c74617a07b0eaf7fd80f58d8e48a13f48e47c658c7534b1724e5c2` |
| `impeccable/reference/polish.md` | `81666fc7f783b4e3514db6554e713dc0479bd9cdedb06e93d15f8b579aae869a` |
| `impeccable/reference/animate.md` | `d314f507b836dcc0b71d8080f0a0677af3f45bf732dbcb06f398b76cdf15fe29` |

#### `superior-ui/`

| File | sha256 |
|---|---|
| `superior-ui/SKILL.md` | `ff456b24de964a20634564f95b8739c844e71108a18cde80e74e537ad8ca97af` |
| `superior-ui/references/visual-system.md` | `2ccfc86691bd0dd760e14d85e4b6532589a35b3a3261267b5bbec57df198b5b8` |
| `superior-ui/references/design-recreation.md` | `23ddb33007fd7332db6d16efbbb7b5073b4f26bf6ed5b2ae171ca2ccf0b39435` |
| `superior-ui/references/product-integrity.md` | `b6d78d1d5296596650779bd4242aa855f70f1274f83bd8cbee774d6c9037027f` |
| `superior-ui/references/motion-and-rendering-performance.md` | `de4a55798670760947307d88db2bc32c2b928a9315aee9f1653f951c73583c23` |

#### `superior-responsive/`

| File | sha256 |
|---|---|
| `superior-responsive/SKILL.md` | `5edd7b406635d2693b458d326973007e884ad3b0bf3f166731f44040b2ce2ebc` |
| `superior-responsive/references/responsive-composition-patterns.md` | `2a0bb836878ea18ff79966f5ab5dc2ff0fd54a3267ac9540b9510c9b9b9cc32c` |
| `superior-responsive/references/viewport-input-and-safe-areas.md` | `eb45e30f5ba8c5253df032954af95b4d7ccb921c9d063a51cac2dedab802b7a8` |

#### `superior-ui-audit/`

| File | sha256 |
|---|---|
| `superior-ui-audit/SKILL.md` | `41d418f313c5ded12a8e3bd1e21e23814c5fabeefefe67ed7cba11f8498afba2` |
| `superior-ui-audit/references/change-plan.md` | `e536c5874489316e9621b6abc63ef68d3bcb5844c6344875f399450f41aa13ef` |

#### `design-system/`

| File | sha256 |
|---|---|
| `design-system/SKILL.md` | `8aa5ff93320559a6e5289d37b6b06b3307737dbfb4a6f3fc44135c705613c511` |
| `design-system/references/token-architecture.md` | `925f4049c4c4313d9fd5df98cdfd52004112aca49fba1664ad85e76bc9dce4d3` |
| `design-system/references/primitive-tokens.md` | `91e6caa12646c08c8aadf8e09399aed65760a25c8d80595936d81a9131118fc3` |
| `design-system/references/semantic-tokens.md` | `97e16d8061bbc22e82b51966a7015e3fc990932902e4647843506669a1cdebcc` |
| `design-system/references/component-tokens.md` | `e27f8f5999badee425c98235eabbd2cb3ebe2a1a364766d5c7a6b3134ceaaec8` |
| `design-system/references/component-specs.md` | `b265d979a741dd748d4e595e6898ae430faeef4f6d13d7a634fa6241b91d2da4` |
| `design-system/references/states-and-variants.md` | `8dacb95d57d4bb37d8a99cc55515ff26da272056f837d29abc74aedcaa3ba104` |
| `design-system/references/tailwind-integration.md` | `6d01092db1479dbd2060567b4232bb2b4bc16e89730ab07e1f87a3e7f5c406b9` |
| `design-system/scripts/validate-tokens.cjs` | `65f03a29290b9029d8cc27537701f226de7bcffc303b3bc361648fadfa09b77d` |
| `design-system/scripts/generate-tokens.cjs` | `aac8a0f4ec4dccf0d371f9ee5a9111e44977bb0cad7e40a3754aba5571aa1231` |
| `design-system/templates/design-tokens-starter.json` | `5444f477b06bab9c72e2cc289d4a9104efef653391c9639972bcb712d5f2d81e` |

#### `gsap-core/`, `gsap-performance/`

| File | sha256 |
|---|---|
| `gsap-core/SKILL.md` | `3887b47e050ab5afbe2a9a820f23d39fa02ab785e06a343be44c6f91d84d12b3` |
| `gsap-performance/SKILL.md` | `cb5408d6fba707aabcbfe3320317a14c1f8fca6070074e5261047930f50d441e` |

#### `ui-ux-pro-max/`

| File | sha256 |
|---|---|
| `ui-ux-pro-max/SKILL.md` | `af9cf89efd1eac29495fb44f25b3fae8b96bf9ddbaaa2a47c6e835d9aa568a6f` |
| `ui-ux-pro-max/references/pro-rules.md` | `d28442d61c310b49c054a4ea736f89fb3008beebdbbc38c4b3a540b8f7fadf23` |

#### `antislop-ui/`

| File | sha256 |
|---|---|
| `antislop-ui/SKILL.md` | `31d2cafe672545cb21d67d2d609b0809854ca88705af05c3867db651bd67aa82` |
| `antislop-ui/references/WEB-BASELINE.md` | `f9a4c8d71a6e2ddf5ad0e46a11553eb188617c36f0bfb331e3d3930aecf772a2` |
| `antislop-ui/references/CORE-WEB-VITALS.md` | `782bc99ba1fc68e25aabb396967468ec8cb7ea33cd681bccf4b7b04a679acf23` |
| `antislop-ui/LICENSE-web-quality-skills` | `c122223ac43e86421958e18623979942c21b642951e2e3736dcb63eff13587c3` |

#### `frontend-design/`, `webapp-testing/`, `domain-modeling/`

| File | sha256 |
|---|---|
| `frontend-design/SKILL.md` | `d91970639e9f5c37682ac7ab60094d35f1c7c1f38d731bd56396563aee10c1d3` |
| `frontend-design/LICENSE.txt` | `0d542e0c8804e39aa7f37eb00da5a762149dc682d7829451287e11b938e94594` |
| `webapp-testing/SKILL.md` | `51b7349e77ec63b7744a6f63647e7566a0b4d2e301121cc10e8c2113af6556a2` |
| `webapp-testing/LICENSE.txt` | `bc6b3af2f331cbc7fb0da1344efb2cbe5877a31498b4d70dbc7000f3405a1362` |
| `webapp-testing/scripts/with_server.py` | `b0dcf4918935b795f4eda9821579b9902119235ff4447f687a30286e7d0925fd` |
| `webapp-testing/examples/console_logging.py` | `ea46877289acb82da7e7ce59d0bc37c8977cd57e2a006d0c88d7a1c625bf95da` |
| `webapp-testing/examples/element_discovery.py` | `d63c89604a22f8845d724e95dda45db49b1bf57c25ce0a83afbb7b8da3d402f0` |
| `webapp-testing/examples/static_html_automation.py` | `9d533aafb875ee3ab8b8ebf8f5b9003ac8d999da3d09b285cce252e623140064` |
| `domain-modeling/SKILL.md` | `7b925d7b1e341a2eeae33ad68a8a8c0ab889a38ddd22a7598e4c240e5a7556a3` |
| `domain-modeling/GLOSSARY-FORMAT.md` | `21dcc40cdec8e151a829b98ab1517c1867bc444e3665134a98c6983411996801` |
| `domain-modeling/ADR-FORMAT.md` | `944c92aa790e8fbdc9199640b170979abb8a34ba8d0fe18c2a01a63bce140ca0` |
| `domain-modeling/agents/openai.yaml` | `f6bf2aa996c6e6f53fdd0708e18a0d16a56aed8322cca59fedbe3c0d2c75f06b` |

## Portable runtime selection

The portable generator retains the root `upstream/` tree for maintenance and copies only the upstream method files explicitly routed by this competency, their linked Markdown references within the same skill, and the source license attribution. These selected resources match the central snapshot except for the documented host-specific edit below. The remaining competency-local upstream tree is maintenance provenance and is not bundled.

The portable `impeccable/SKILL.md` copy omits its optional host hook installer pointer and states that hook management is unavailable in the portable competency. The original remains byte-identical in the root maintenance snapshot. The host-specific hook reference contains Hermes setup directives and is excluded from portable targets.
