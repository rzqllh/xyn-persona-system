# Kotone competency provenance

`SKILL.md`, `WORKFLOW.md`, the reference docs under `references/` and `tools/openapi_lint.py` with its fixtures are original XYN procedural synthesis. The pinned upstream texts below are integrated byte-exact under `upstream/skills/` and `upstream/licenses/` as decision-rule references only. Nothing upstream runs at runtime; `tools/openapi_lint.py` depends only on the Python standard library and the integrated texts are not executed. Revisions come from `upstream/sources.lock.json` and file hashes from `upstream/manifest.json`.

## Layout

- `upstream/skills/<skill>/` — byte-exact copies of `upstream/skills/<skill>/` from the repo-root central snapshot.
- `upstream/licenses/<source>/<license-file>` — byte-exact copies of `upstream/licenses/...` for each integrated source.

| Source | Repository | Revision (`upstream/sources.lock.json`) | License (legal file under `upstream/licenses/`) | Skills integrated | How used |
|---|---|---|---|---|---|
| Superior skills | https://github.com/KodekaTeam/superior-skills.git | `b600920ec07a4f3f426405882c42f77d5c245ad9` | MIT (`upstream/licenses/superior-skills/LICENSE`, sha256 `3df07c0cd972317e4afdef8bd7abfffbbf6a50045d1912e6c8c022216d27b303`) | `superior-api-security/` (SKILL, 4 references), `superior-logic/` (SKILL, references/contract-evolution-and-workflows.md), `superior-testing/` (SKILL, 2 references) | Object/function/property authorization, SSRF, safe errors; sessions, tokens, signed webhooks and replay; rate/abuse method; authoritative contract and compatible evolution; narrowest credible contract-test level |
| Xyeena | https://github.com/rzqllh/xyeena.git | `f4d80365f78b355c8bc59598af958ae6bbb38a1d` | MIT + NOTICE (`upstream/licenses/xyeena/LICENSE` sha256 `0a3002443f2f28fb518c3077b6ebaa91ebc9b34e91e8e850b8f05561eb8120ca`, `upstream/licenses/xyeena/NOTICE.md` sha256 `28436acde719ada545ba17d3e9b6e342405e404534fbd44b187b87c78cb36ced`) | `xyeena-architecture/` (SKILL, capability.json, references/procedure.md) | Options matrix, deletion criterion, domain rules separated from transport, contract examples and negative tests |
| Matt Pocock Skills | https://github.com/mattpocock/skills.git | `5863806dd4e15c63174bee4e7515a4256792ecfa` | MIT (`upstream/licenses/mattpocock-skills/LICENSE` sha256 `0e7ac423bf2c6e223b7c5b156f8cf72da49d748e56a1641402c31f22ad07dbb5`) | `domain-modeling/` (SKILL, GLOSSARY-FORMAT.md, ADR-FORMAT.md, agents/openai.yaml) | One canonical term per API concept; ADR only for hard-to-reverse, surprising, real trade-offs |
| OpenAPI Specification | https://github.com/OAI/OpenAPI-Specification | `4f86429f134f7e48b6351563549b4502fc69de52` | Apache-2.0 (`upstream/licenses/openapi/LICENSE`, sha256 `4948367c65e1ce06690e2cadc6e86fce1a6a6db55ef874ce4b78c0f472ce5f13`) | **No spec text vendored.** The central snapshot at `upstream/sources/openapi/` contains only `README.md` (project overview) and the license. The OpenAPI specification text (`versions/*.md`) is not present, so none was copied and none was invented | Referenced as the normative definition of OpenAPI 3.x structure behind `tools/openapi_lint.py`; cited from this table only |

The central manifest lists OpenAPI `README.md` as a `reference` file. It is not integrated because it is project overview text with no decision rule for this kit, and the only OpenAPI artifact actually used is the license. The lock file for OpenAPI lists attribution `LICENSE` only.

Every integrated file is byte-identical to its pinned snapshot under `upstream/`: 17 skill files and 5 legal files checked by SHA-256 on 2026-11-30, 0 mismatches, and the 17 skill files match `upstream/manifest.json` hashes exactly. Re-run `py tools/maintenance/upstream.py check` against the central snapshot to confirm.

Representative hashes (lowercase sha256):

| File | sha256 |
|---|---|
| `superior-api-security/SKILL.md` | `77f4ba6efe60fa9cf9a667d1d931aff91be99d14411735980252287e4ae19e74` |
| `superior-api-security/references/api-security-controls.md` | `df74093289ad5c27827d1d7913c9aa15b7a228244aa8fd04dde42b69e26aacb3` |
| `superior-api-security/references/rate-limiting-and-abuse-controls.md` | `afd18ecc87be38ac0853ca6f1430cb3e63c8063fab53081df29042d4281b6018` |
| `superior-api-security/references/security-verification.md` | `e256ab30f3b6a756086e7ce8c005c4fbaf86bcd1810db3ba0fea66d63188b0c0` |
| `superior-api-security/references/session-token-and-webhook-security.md` | `8ca5f4d149808e95f2045dd008db5b7571bfce130544bb9fbefc658d4fae0071` |
| `superior-logic/SKILL.md` | `a3b0c236085520daf8c3b5498fe66354e91f7e33d859897f084e8f6e7157c47f` |
| `superior-logic/references/contract-evolution-and-workflows.md` | `35c054f0ce368cdb2d4332c54296352f6685b8fbc5fef59c077790a22ad7d33d` |
| `superior-testing/SKILL.md` | `b40a517a36336939a1d2b1f49c146d6120c81ff6af2b5fd69d884cd9ce295cfd` |
| `superior-testing/references/reliable-test-design.md` | `f838ba75aa286dd18cef280ade27510666918edaecf2195226e389d446d32922` |
| `superior-testing/references/test-strategy-and-levels.md` | `3490b8507b51c49463df6e4d9265e7c593ac295fb6d93a03e927e3e32d826a47` |
| `domain-modeling/SKILL.md` | `7b925d7b1e341a2eeae33ad68a8a8c0ab889a38ddd22a7598e4c240e5a7556a3` |
| `domain-modeling/GLOSSARY-FORMAT.md` | `21dcc40cdec8e151a829b98ab1517c1867bc444e3665134a98c6983411996801` |
| `domain-modeling/ADR-FORMAT.md` | `944c92aa790e8fbdc9199640b170979abb8a34ba8d0fe18c2a01a63bce140ca0` |
| `domain-modeling/agents/openai.yaml` | `f6bf2aa996c6e6f53fdd0708e18a0d16a56aed8322cca59fedbe3c0d2c75f06b` |
| `xyeena-architecture/SKILL.md` | `e2733859fafb9785112e4cb029477ef803a989582c286b5c06540ca868dc1adb` |
| `xyeena-architecture/capability.json` | `9b1374c8ab1e9ef1bfa7df99601d314451dacf30e2dda01464945aa92c957898` |
| `xyeena-architecture/references/procedure.md` | `43b909db90f36f5e78721e5d9868166913bfd3871a96e00c1ac541283b943498` |

## Considered and not integrated

- **OpenAPI `versions/*.md` spec text** — not present under `upstream/`; not invented. The linter encodes only the structural rules listed in [tools/README.md](tools/README.md).
- **Microsoft API Guidelines** (`1c58ca7f1eb51768cb4e21facd6ce0154ee4db64`, CC-BY-4.0) and **Spectral** (`4224fdac4bd3cb19f9ab402289a6c8d802eadf0a`, Apache-2.0), named in the previous provenance draft — **not present under `upstream/skills/`, `upstream/sources/` or `upstream/licenses/`**, so they were not vendored and are not claimed as integrated. Their method is reflected in the original references; maintainers would need to add them to the central snapshot first.
- **`xyeena-core`** (required dependency declared in `xyeena-architecture/capability.json`) — not vendored; the copy is byte-exact and the dependency is described, not executed.
- **`migration`** (`on_demand` in `runtime.json`) — a thin delegation wrapper without an API-contract decision rule beyond "expand/migrate/contract"; not integrated. The sequence is stated in original form in [contract-testing-and-migration.md](references/contract-testing-and-migration.md).
- **`superior-architecture`, `superior-code-review`** — overlap with `xyeena-architecture` and XYN governance for this kit's decisions; not integrated to avoid payload without a new rule.

## Local tool

`tools/openapi_lint.py` is original XYN code (sha256 `2a039bb12e276f903a4d23aa3929d5e7d65459d6b1ce4301ad9af42733a1bf5`). Fixtures: `fixtures/billing-api.clean.json` sha256 `542d4a10cc08ea76341e2102485efbb565df7c230908b9274c1aef885a14601f`, `fixtures/billing-api.defects.json` sha256 `0e724d6082a72def91a7f00b64f72f7448de1822772038b3f53ca89bbfc2c3a5`. Its determinism, expected results and limits are documented in [tools/README.md](tools/README.md). Fixtures are fictional and demonstrate the linter on one clean and one degraded spec; they are not evidence about any real service.

## Portable runtime selection

The portable generator retains the root `upstream/` tree for maintenance and copies only the upstream method files explicitly routed by this competency, their linked Markdown references within the same skill, and the source license attribution. These selected resources are byte-identical to the central snapshot. The remaining competency-local upstream tree is maintenance provenance and is not bundled.
