# Miori competency provenance

The methods and fixture are original XYN work. Pinned source references, legal material and redistribution decisions live in the upstream manifest. None of the upstream packages run in the competency.

| Research reference | License for selected material | Integration decision |
|---|---|---|
| [Hallmark](https://github.com/Nutlope/hallmark/tree/04977e15f3dfd6ee4b74c887dac3eb52665d6c92) | MIT | Choose among content-grounded directions and inspect varied viewport states. Use an existing brand as an input. |
| [Impeccable](https://github.com/pbakaus/impeccable/tree/d41d9860b0094dcb68030657da63461212835aaa) | Apache-2.0 plus notice | Critique a specific experience, describe the smallest correction and reinspect the change. |
| [UI/UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/7436a6e0b6dc3add7c12d5b6ef1ccd3d410dd7fd) | MIT | Adapt a pinned local CSV corpus into deterministic search and product-linked system drafts. Candidate references retain row provenance and semantic text-pair checks. Upstream accessibility and performance labels remain unverified. |
| [Taste Skill](https://github.com/Leonxlnx/taste-skill/tree/f6b76575f949707b4e3c37cd86cb44b0b98643e8) | MIT | Tie typography, density, composition and visual variety to the real task. Treat aesthetic defaults as candidates. |
| [Huashu Design](https://github.com/alchaincyf/huashu-design/tree/59065698ad63f87ea1532c126c87f488d4f93fd6) | MIT | Prototype authored typography and composition in local HTML at the actual output dimensions. |
| [Anti-slop UI](https://github.com/miqdadbadjuber/anti-slop/tree/57b92d497a67c226b060b71c6f263c8631f37da4) | MIT, with notices for selected web quality material | Test whether visible elements support a task or communicate information. Keep correctly functioning labels and signals. |
| [GSAP Skills](https://github.com/greensock/gsap-skills/tree/aed9cfd3277740755f6bfc1155c7aa645403b760) | MIT for the skills | Specify timing, compositor-friendly transitions, scoped disposal and reduced motion. Use the product's runtime when needed. |
| [Google DESIGN.md](https://github.com/google-labs-code/design.md/tree/db977b3c1d1f309269f43d5d17ae828d54bd6ae3) | Apache-2.0 | Pair exact token values with intent and use constraints in the portable case. |
| [Awesome DESIGN.md](https://github.com/VoltAgent/awesome-design-md/tree/fcc70284932276d085f01ef9f83edde90b1258cb) | MIT for the index | Use the index as research context. Individual brand files require independent permission; none ship with the case. |
| [Matt Pocock Skills](https://github.com/mattpocock/skills/tree/5863806dd4e15c63174bee4e7515a4256792ecfa) | MIT | Use domain-modeling questions to distinguish a rider task, a route, an affected section and alternative itineraries. |
| [Superior UI](https://github.com/KodekaTeam/superior-skills/tree/b600920ec07a4f3f426405882c42f77d5c245ad9) | MIT | Considered visual craft and mobile checks. Existing XYN task, spacing and accessibility gates cover these methods. |
| [Anthropic frontend-design and webapp-testing](https://github.com/anthropics/skills/tree/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills) | Apache-2.0 for selected paths | Set a distinct visual decision grounded in the product and capture actual application states. |

Project requirements and accessibility constrain the design. XYN retains dispatch, ownership, evidence and review. Miori chooses a single design direction and documents exceptions through XYN. Global style presets, rigid composition bans, automatic script execution, and upstream review gates have no role in the runtime workflow.

## Retained, executable local reference data

The Miori competency includes a focused UI/UX Pro Max dataset and a Python standard-library command. Its source is `nextlevelbuilder/ui-ux-pro-max-skill` at commit `7436a6e0b6dc3add7c12d5b6ef1ccd3d410dd7fd`, default branch `main`, with no matching release tag. The source CSVs are under [.claude/skills/ui-ux-pro-max/data](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/7436a6e0b6dc3add7c12d5b6ef1ccd3d410dd7fd/.claude/skills/ui-ux-pro-max/data) at that pin. The retained files use the exact upstream MIT license (SHA-256 `738f69dfa83db5c347c678fb9d90e560877059f0de93a327c39001bff92dc014`).

| Local file | Upstream SHA-256 | Local SHA-256 | Treatment |
|---|---|---|---|
| `data/products.csv` | `5756125e2b0e0d2360926f175d0975c8cd846c7589e5e2ce02631ff645e66361` | `d364654396487c2f0a484eb9b5f990d30a8d747bd203854d8282ab367d901cbd` | Exact upstream bytes except the single messaging-app row terminology change recorded below |
| `data/colors.csv` | `8162429222bce22df62b564085946a30d07cc9722c58d0a3a494bd0d1d00841c` | `8162429222bce22df62b564085946a30d07cc9722c58d0a3a494bd0d1d00841c` | Exact upstream bytes |
| `data/styles.csv` | `a9b6cadbd1cb9e7cb8398a3b445e0691d01e42ed5e5efa60a5d0c08c99c8100d` | `adc1be42327f6900f4bd27abfc82e5f218e797dc655b4b1d757ba466c196d687` | Retained ID, category, keywords, use/avoid cases, self-reported cost/accessibility, mobile support, aliases, status and RTL fields |
| `data/typography.csv` | `321fc446e89024488ebae96dda93efc4d2307bd8bddb240857ad51364f6782c8` | `b18766fd3f54def75051d6d34626240f4f48995153e117b0a323ffa6f677e379` | Retained pairing names, families, mood, intended use and notes. External font URLs, CSS imports and build configuration are excluded |
| `data/ui-reasoning.csv` | `f0774dd741cecdad5eec842034bd6d5e9ea50e9f220a1910069748daa0bb8e9a` | `3785b143ada4c5aced0b7bc99b14b5c2bd13411596462840873d7fd6238b3edb` | Retained category, patterns, type mood, effects, decision rules, anti-patterns and their inert source wording |

The implementation `design_library.py` has no third-party Python dependencies, writes no files, makes no network calls, and uses only competency-relative data. It joins exact product keys, ranks local product/style/type references with a deterministic BM25-style method, interprets only a small allowlist of rule keys and action prefixes, and checks seven semantic text pairs at 4.5:1. Style and font results are suggestions. Self-reported upstream performance and accessibility text is displayed as attribution context only. Focus rings and borders are reported as unchecked. The color corpus includes alpha `rgba(...)` border values, so no automatic claim is made about their rendered contrast.

For distribution privacy, row 92 (`Chat & Messaging App`) in `data/products.csv` replaces the two platform names after `dm` with `group-chat, messaging-app`. The row's remaining fields and functionality guidance are unchanged. This transformation removes platform identifiers while retaining generic messaging capability coverage. The resulting catalog SHA-256 is `d364654396487c2f0a484eb9b5f990d30a8d747bd203854d8282ab367d901cbd`.

Review retained upstream records in `upstream/manifest.json` for retrieval provenance and `upstream/licenses/ui-ux-pro-max/LICENSE` for the byte-identical license. The competency operates without the upstream source tree.

### Miori research audit limits

The pinned snapshots are selective research references, not active governors. The local source selection shows Hallmark's direction, viewport references and written gates; Impeccable's selected critique method; Taste's aesthetic workflow; Huashu's declarative design skill and package metadata; Anti-slop's prose and UI skills; GSAP Core and Performance skills; Google DESIGN.md's README and CLI package metadata; Awesome DESIGN.md's index; and Matt Pocock's selected research and domain-modeling instructions. Their text does not execute in Miori.

The Google repository selection retained here does not include its complete specification or executable linter. The Awesome DESIGN.md index does not include third-party brand definitions. The design library does not reproduce every upstream stack-specific recommendation or script. UI screenshot rendering, browser automation and vision-model critique still depend on host tools and are not verified by these CLI tests. These local references do not replace audience research or visual inspection.
