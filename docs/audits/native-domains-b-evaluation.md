# Offline behavioral evaluations · Domains B

**Status: author-run evidence pending independent Rinne review.** The fixtures exercise selected behavior from the local workflows with original local data and code.

## Reproduction

From the repository root, run `python -I -B docs/audits/native-domains-b-evaluation.py`. `-I` isolates user site packages and environment configuration, `-B` avoids bytecode writes, and the fixture denies socket creation. Python 3.10 or newer and its standard library are the Python requirements. The observed run used Python 3.15.2 and SQLite 3.53.4.

Append `--chrome PATH` to also execute the browser cases with a local Chrome or Chromium binary. The browser runs in a temporary profile with DNS resolution disabled, a closed local proxy, and a page content security policy that allows only its embedded styles and script. The observed run used headless Chrome 158.0.8127.37. To inspect the fixture interactively, open `docs/audits/native-domains-b-browser.html` locally and read the element with id `results`.

## Results

Observed Python output:

```text
XYN-05 | one reservation, one conflict, replay returns original, mismatch/invalid writes rejected, one notification after two deliveries
XYN-06 | old fixture client [1,3] then [4]; creation and replay agree; 400/403/409 have stable body, no extra write
XYN-08 | one scoped duplicate reconciled without deleting rows; other tenants retain 001; duplicate rejected and active lookup uses index
XYN-09 | one golden match, one review, unsupported note instruction rejected, malformed/tool outputs denied, mock timeout abstains
XYN-10 | required platform failure creates no candidate; read-only declared jobs; passing simulation emits sha256=10dd0015a63608e2ca65ae0a94262a6335121a7be525a94bc1be4ab93338ad9d
XYN-11 | missing capability and denial before I/O; read retried; ambiguous write called once and reconciles; malformed result rejected
XYN-15 | anonymous and cross-tenant reads expose no invoice; both permitted tenant reads still work
XYN-16 | repeated patch archives sha256=924096160b22db1487152086c3358cca1e9dd8b079d4c4782c31a0a7eaff1913; local install/removal, altered-byte and missing-rollback holds verified
```

Both Chrome runs reported `data-status="pass"`. Each used a draft text and media height supplied to the fixture at launch. The second launch forced reduced motion.

```json
{"XYN-07":{"states":["URL restore","loading","empty","stale response ignored","retry"],"modal":"focus opens and returns","motionReduced":false},"XYN-20":{"offline":"queued, restored, synced once, sign-out cleared","permission":"simulated denied","submittedDraft":"Drop the appointment note at reception","reflow":{"320":320,"720":720}},"XYN-21":{"mediaHeight":72,"lateMediaMovementCssPx":{"before":[88,88,88],"after":[0,0,0]},"viewport":764,"modalNamed":true,"motionReduced":false}}
{"XYN-07":{"states":["URL restore","loading","empty","stale response ignored","retry"],"modal":"focus opens and returns","motionReduced":true},"XYN-20":{"offline":"queued, restored, synced once, sign-out cleared","permission":"simulated denied","submittedDraft":"Ringkas galat pemesanan untuk tim dukungan","reflow":{"320":320,"720":720}},"XYN-21":{"mediaHeight":180,"lateMediaMovementCssPx":{"before":[196,196,196],"after":[0,0,0]},"viewport":764,"modalNamed":true,"motionReduced":true}}
```

## Fixture scope and constraints

| Persona | Exercised result | Fixture boundary |
|---|---|---|
| XYN-05 Kanade | SQLite inventory constraint and transactional decrement under two synchronized workers, idempotent replay, payload mismatch rejection, atomic outbox insert and duplicate consumer delivery. | Local SQLite and two threads. Distributed locks, production database isolation, throughput and network retries remain untested. |
| XYN-06 Kotone | Tenant-bound invoice listing, deterministic cursor pages, old consumer reading records with an additive field, idempotent create/replay, stable negative error shapes and rejected foreign tenant. | In-memory Python contract fixture. OpenAPI parsing, generated client and cryptographic auth remain untested. |
| XYN-07 Hibiki | Browser-rendered URL restoration, loading/empty/retry states, stale response race, focus open/return and preference-sensitive motion. | Local HTML/JS fixture on Chrome. React, screenshots, additional browsers and assistive technology remain untested. |
| XYN-08 Tamaki | Legacy duplicate inventory, scoped reconciliation, tenant-local uniqueness, matching-index plan and retained cross-tenant identifier. | Small SQLite dataset. PostgreSQL DDL/locking, Supabase RLS and production plans remain untested. |
| XYN-09 Kotoha | Golden structured decision, missing-evidence review, malformed response rejection, injected note instruction with no added tool permission and deterministic provider-timeout abstention. | Validator and mocked provider. Model inference, provider capabilities, latency and cost remain unmeasured. |
| XYN-10 Ritsuko | Required platform failure prevents candidate, least-privilege fixture declarations, successful artifact digest. | Simulated matrix. Live CI, actionlint, credential enforcement and rollback remain untested. |
| XYN-11 Tsumugi | Capability/version and permission gates before I/O, bounded idempotent read retry, ambiguous non-idempotent write reconciliation, malformed result rejection and trace secret exclusion. | Fake provider. MCP wire negotiation, transport, SDK and host lifecycle remain untested. |
| XYN-15 Sae | Anonymous and cross-tenant local reads denied while permitted same-tenant reads work. | Parameterized SQLite fixture. Auth provider, live RLS and other entry points remain untested. |
| XYN-16 Kaname | Repeat archive hash, install/remove smoke, byte alteration hold, missing rollback evidence hold and pending-Handler outcome. | Local synthetic archive. Signing, publishing, cross-host compatibility, rollback rehearsal and Handler decision remain unverified. |
| XYN-20 Ayumi | Browser offline draft retention, once-only mocked sync, permission-denied continuation, large text narrow/wide reflow and sign-out cleanup. | Web sessionStorage model. Native storage, OS backgrounding, real networking, device lifecycle and notification API remain untested. |
| XYN-21 Suzune | Same-route late media movement decreased from 88 and 196 CSS px to 0 by reserving geometry, with three observations per case. Both motion preferences and modal name were checked. | Chrome geometry fixture at reported viewport of 764 CSS px. Core Web Vitals, field data, WCAG conformance and screen reader remain unmeasured. |

## Pin alignment

The fixtures use local inputs and workflows. The table separates pinned snapshots listed under persona_consumers from pins listed under research_candidates_for in [the upstream manifest](../../upstream/manifest.json). The methodology table also records consulted sources outside the manifest.

| Persona | Manifest snapshot associations | Manifest research candidates |
|---|---|---|
| XYN-10 | `actions-starter-workflows` `e3c451d60f119b71caebf13c98ac45da6e15b4b7`, `openai-skills` `49f948faa9258a0c61caceaf225e179651397431` | `xyeena` `f4d80365f78b355c8bc59598af958ae6bbb38a1d` |
| XYN-11 | `anthropic-skills` `e4bb5d960d87126ff3b3a8af1a104b7db67560ba`, `openapi` `4f86429f134f7e48b6351563549b4502fc69de52` | `xyeena` `f4d80365f78b355c8bc59598af958ae6bbb38a1d`, `simpul` `9c754b6075dfa96863c7b4cb6e5aeb5002101eeb` |
| XYN-15 | `openai-skills` `49f948faa9258a0c61caceaf225e179651397431` | `xyeena` `f4d80365f78b355c8bc59598af958ae6bbb38a1d` |
| XYN-16 | `actions-starter-workflows` `e3c451d60f119b71caebf13c98ac45da6e15b4b7`, `changesets` `e7b07117723c9c24568a48a35638aa582958315e` | `xyeena` `f4d80365f78b355c8bc59598af958ae6bbb38a1d` |
| XYN-20 | `expo-skills` `8f2b6c0c65533e695243aa401eaa1cb6f1fe86c2`, `react-native-agent-skills` `59e9d17446a248b21d86f078fcd0bd2d36db1ca4` | — |
| XYN-21 | `gsap-skills` `aed9cfd3277740755f6bfc1155c7aa645403b760`, `react-native-agent-skills` `59e9d17446a248b21d86f078fcd0bd2d36db1ca4`, `web-vitals` `94b3b4bced9d63b4ff6bfb8290bf1f505daa00bb` | — |
| XYN-05 | `mattpocock-skills` `5863806dd4e15c63174bee4e7515a4256792ecfa`, `supabase-agent-skills` `c9be0e931b7930f7d02126d04774d904c381e7d7` | `xyeena` `f4d80365f78b355c8bc59598af958ae6bbb38a1d` |
| XYN-06 | `openapi` `4f86429f134f7e48b6351563549b4502fc69de52` | `xyeena` `f4d80365f78b355c8bc59598af958ae6bbb38a1d` |
| XYN-07 | `anti-slop` `57b92d497a67c226b060b71c6f263c8631f37da4`, `gsap-skills` `aed9cfd3277740755f6bfc1155c7aa645403b760`, `anthropic-skills` `e4bb5d960d87126ff3b3a8af1a104b7db67560ba` | — |
| XYN-08 | `supabase-agent-skills` `c9be0e931b7930f7d02126d04774d904c381e7d7` | — |
| XYN-09 | `anthropic-skills` `e4bb5d960d87126ff3b3a8af1a104b7db67560ba`, `promptfoo` `42ee857e75b63b8423b58beaa24ba0bc9f07602c` | — |

| Persona | Methodology reference pins |
|---|---|
| XYN-05 | `mattpocock/skills` `5863806dd4e15c63174bee4e7515a4256792ecfa`; `supabase/agent-skills` `c9be0e931b7930f7d02126d04774d904c381e7d7`; `cloudflare/skills` `ff191de7d903788eceaf516a514ae7d3b56b924a` |
| XYN-06 | `OAI/OpenAPI-Specification` `4f86429f134f7e48b6351563549b4502fc69de52`; `microsoft/api-guidelines` `1c58ca7f1eb51768cb4e21facd6ce0154ee4db64`; `stoplightio/spectral` `4224fdac4bd3cb19f9ab402289a6c8d802eadf0a` |
| XYN-07 | `anthropics/skills` `e4bb5d960d87126ff3b3a8af1a104b7db67560ba`; `shadcn-ui/ui` `0e5b2e621a9ee4cf6a604bbe6c5c0d5b70561eb4`; `vercel-labs/agent-skills` `5a37a6329fbad3666c3207392a6a7c0110e92efb` (methodology reference; path redistribution license unresolved) |
| XYN-08 | `supabase/agent-skills` `c9be0e931b7930f7d02126d04774d904c381e7d7`; `postgres/postgres` `f836f25b6f095f3b23762026831d2fab6117087c`; `sbdchd/squawk` `00fec2e4d237417a67d39ca4ce88f7c80b1098ab` |
| XYN-09 | `anthropics/skills` `e4bb5d960d87126ff3b3a8af1a104b7db67560ba`; `openai/openai-cookbook` `dfd760b4de0bd175b51ad05b9b5260c36dfea09c`; `promptfoo/promptfoo` `42ee857e75b63b8423b58beaa24ba0bc9f07602c` |
| XYN-10 | `actions/starter-workflows` `e3c451d60f119b71caebf13c98ac45da6e15b4b7`; `rhysd/actionlint` `011a6d15e749bb3f2d771eed9c7aa0e7e3e10ee7`; `openai/skills` `49f948faa9258a0c61caceaf225e179651397431` |
| XYN-11 | `anthropics/skills` `e4bb5d960d87126ff3b3a8af1a104b7db67560ba`; `modelcontextprotocol/modelcontextprotocol` `1f91d4918d3ac1bcba1ecfa06832c2ef1429994c`; `rzqllh/SubagentBridge` `9c754b6075dfa96863c7b4cb6e5aeb5002101eeb` |
| XYN-15 | `OWASP/ASVS` `d4f51a1cc67609b7dce578d6b7327ea7cd6f9cf3`; `OWASP/CheatSheetSeries` `f9bd7a92563e79f8e2e5c5da727ca0929fe4cd89`; `openai/skills` `49f948faa9258a0c61caceaf225e179651397431` |
| XYN-16 | `googleapis/release-please` `6118ca3dab83e5b27643da3fbe7bc9ad6fadf7dd`; `changesets/changesets` `e7b07117723c9c24568a48a35638aa582958315e`; `sigstore/cosign` `fd42a8ca2855fe1fa50034133ecb10bdb88efdfd` |
| XYN-20 | `expo/skills` `8f2b6c0c65533e695243aa401eaa1cb6f1fe86c2`; `callstackincubator/agent-skills` `59e9d17446a248b21d86f078fcd0bd2d36db1ca4`; `ionic-team/capacitor` `a926634471df6f44c015ac6e6d2ac16365346ce5` |
| XYN-21 | `GoogleChrome/web-vitals` `94b3b4bced9d63b4ff6bfb8290bf1f505daa00bb`; `GoogleChrome/lighthouse` `ed5eb559f5bb2422df28ec5f80766909acc3a460`; `w3c/wcag` `2766fae25fc8286f60181d655115cba054b797e1`; `callstackincubator/agent-skills` `59e9d17446a248b21d86f078fcd0bd2d36db1ca4` |

