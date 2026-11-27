# Task Runtime Dispatch — Auth Belongs to the Runtime

**Owner-confirmed concept:** Agent yang mengerjakan task nyata menggunakan LLM/kuota dari runtime yang dipakai owner untuk dispatch. Misalnya owner dispatch via Antigravity → gunakan runtime/model terautentikasi Antigravity; via Codex → runtime Codex; via Hermes → provider yang telah dikonfigurasi Hermes (bisa OpenRouter atau lainnya). Bukan XYN pusat memasok satu task API credential dari `.env`.

## Normative high-level workflow

1. Owner request di sesi/runtime yang terotorisasi (atau lewat UI yang divalidasi sebagai task dan meminta approval yang sesuai).
2. Ritsuka routing evidence-based berdasar domain specialist dan kemampuan runtime yang **nyata tersedia**.
3. Runtime adapter membawa task id, persona role/identity, permission policy, model selection from runtime, execution context, correlation id dan evidence reference; adapter tidak memalsukan approval dan tidak menyisipkan social mood.
4. Specialist melakukan tugas sesuai permission.
5. Rinne melakukan mandatory QA; audit independent Reika bila diperlukan oleh kontrak. Audit saja tidak otomatis memberi hak implementasi. Hasil diverifikasi sebelum owner report.
6. Status mission office dibaca dari event **nyata**: `queued`, `running`, `waiting_approval`, `qa_running`, `completed_verified`, `failed`, `blocked` seperti enum kanonik `design/06_MEMORY_STATE_AND_EVENT_CONTRACT.md`; bukan generasi AI untuk hiasan.

## Interface concept (not executable API)

`RuntimeCapabilities { runtime_id, supports_dispatch, supports_session_observe, supported_models, session_auth_mode, supported_tools, permission_gate, evidence_artifacts }`

`TaskDispatch { id, owner_authorization, origin_runtime, target_persona_id, instructions, dependencies, allowed_actions, expected_evidence }`

`TaskEvent { id, task_id, runtime_id, status, timestamp, evidence_ref?, observation_method, trust_level, actor_id, correlation_id }` — skema internal **PROPOSED**, bukan endpoint resmi.

**Jangan mengklaim AGY/Hermes/Codex punya endpoint persis seperti itu.** Ini kontrak ideal internal XYN; adapter harus dipetakan dari API/CLI resmi dan benar-benar diverifikasi.

## Runtime evidence trust matrix — initial audit only

| Runtime | Verified capability from this package | Potential evidence (not verified) | Trust assessment | Blocker |
|---|---|---|---|---|
| Antigravity / AGY | **UNKNOWN** (no live session inspection) | Local transcript, session status, artifact hash, official adapter if supported | `unverified` | **BLOCKED** pending Wave 0 capability test and owner approval |
| Hermes | **UNKNOWN** (no live session inspection) | Runtime log, command outputs, session event, local artifact hash | `unverified` | **BLOCKED** pending Wave 0 capability test and owner approval |
| Codex | **UNKNOWN** (no live session inspection) | Local session log, command outputs, artifact hash, supported event interface | `unverified` | **BLOCKED** pending Wave 0 capability test and owner approval |

**VERIFIED (document-level):** no cryptographic signature, signed webhook, canonical event endpoint or trusted status extraction is established by the attached evidence. `evidence_ref` is a pointer, not automatically a signature. A local log or SHA-256 can support content integrity and reproducibility but does not prove who generated it. Until adapter authentication and tamper resistance are verified, the Mission Room must not claim verified execution status.

## Auth/security

- Jangan scrape atau ekstrak browser/CLI session token untuk dipakai sebagai generic pay-as-you-go API.
- Auth AGY/Codex/Hermes diperlakukan sebagai boundary runtime masing-masing. Provider fallback hanya mengikuti pengaturan dan approval runtime; jangan bypass biaya atau kuota.
- Task status tidak bisa dibuat oleh social simulation; hanya masuk melalui evidence-backed authenticated runtime observation after verification. **UNKNOWN:** whether any live adapter currently supports this; pending Wave 0.
- Owner approval diperlukan sebelum membuat/modifikasi adapter, hooks, MCP server, config, AGENTS.md atau repo.
- Kegagalan runtime / kehabisan kuota → explicit BLOCKED/UNKNOWN; tidak boleh diklaim PASS.

## Standby

Karakter persistent state ≠ 21 CLI agent aktif. Social scheduler hanya menggunakan free API ketika perlu; task worker dibuat/dipanggil sesuai dispatch nyata.
