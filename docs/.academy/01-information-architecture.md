---
title: XYN Academy — Information Architecture & Sitemap
version: 1.1.0-concept-remediation
date: 2026-11-04
status: PROPOSED
artifact_type: information-architecture
implementation: prohibited
links:
  - README.md
  - 02-screen-blueprint.md
  - 03-persona-dormitory-roster.md
---

# 01 — Information Architecture & Sitemap

## IA-00. Product statement dan prioritas

**XYN Academy Living Agentic Headquarters** adalah web headquarters yang menggabungkan **mission observability**, **komunikasi**, dan **dunia persona isometric 2.5D**. User/owner harus memperoleh gambaran akurat dalam 10 detik pertama: (1) keputusan apa yang menunggu owner, (2) pekerjaan apa yang berjalan dengan bukti, (3) QA mana yang tertahan, dan (4) risiko yang memerlukan perhatian.

### IA-01. Pekerjaan inti (jobs to be done)

| Kode | Job | Jalur tercepat | Bukti sukses |
|---|---|---|---|
| J01 | Tahu apa yang harus diputuskan sekarang | Overview → Approvals | Request, risiko, batas izin, aksi allow once/deny |
| J02 | Memberikan misi ke controller | Command composer → Ritsuka → Mission | Mission menerima scope dan requirements yang jelas |
| J03 | Memantau pekerjaan nyata | Mission Control → Mission Detail | Progress, live/stale state, evidence, actual dispatch mode |
| J04 | Menilai kualitas output | QA & Review → Review Detail | Rinne verdict per deliverable, temuan, artifact link |
| J05 | Berinteraksi dengan karakter tanpa side effect | Headquarters → Avatar → Simulation Dialogue | Label simulation permanen; tak ada tool execution |
| J06 | Mengetahui kontribusi tiap persona | Persona Profile → Contributions | Siapa yang benar-benar terlibat vs sekadar tampil |
| J07 | Mengakses komunikasi | Messenger → Mission Thread / Persona | Pesan scoped dan provenance terpisah |
| J08 | Menelusuri histori/keputusan | Archives & Evidence | Artifact, approval, source refs, timestamps |
| J09 | Memahami organisasi 7-7-7 | Dormitory / Directory | Struktur, afiliasi, dan peran lintas dorm yang jelas |

### IA-02. Empat domain pengalaman

| Domain | Tanggung jawab | Source of truth | Wujud UX |
|---|---|---|---|
| **Operations** | Mission, task, QA, approval, evidence | Verified mission/task/review/approval records | Mission Control, QA, Approvals, Briefing |
| **Communication** | Pesan, thread, mention, handoff | Message/event records dengan provenance | Messenger, command composer, inbox |
| **Living World** | Tata ruang, avatar, ambient life, narrative | Config/simulation state, **bukan** operational record | HQ, rooms, dorm commons, social scene |
| **Identity** | 21 persona kanonis, role, dorm, boundaries | Approved persona registry dan keputusan owner | Persona Directory/Profile, Dormitory pages |

Operations dan Communication dapat menjadi read-only ketika integrasi unavailable; Living World masih bisa ditampilkan dengan label **Simulated / No live operations connection**. Jangan pernah mengganti placeholder dengan data operasional rekaan.

## IA-03. Site hierarchy

> Semua path di bawah adalah **route naming proposal**, bukan path yang telah dibuat di repo.

```text
/
├── /overview                               SCR-01 · Academy Overview
├── /headquarters                           SCR-02 · Living HQ canvas
│   ├── /headquarters/spaces/:spaceId        SCR-03 · Space detail
│   ├── /headquarters/simulation             SCR-16 · Simulation controls
│   └── /headquarters/lounge                 SCR-02/03 · Simulation-only lounge surface (not a 17th screen)
├── /missions                               SCR-04 · Mission Control list
│   └── /missions/:missionId                 SCR-05 · Mission detail, timeline, evidence
├── /messages/operations                    SCR-06 · Operational Messenger only
│   └── /messages/operations/:threadId       SCR-06 · Operational thread (owner → Ritsuka)
├── /dormitories                            SCR-07 · Dormitory overview
│   ├── /dormitories/astraea                 SCR-08 · Dorm detail
│   ├── /dormitories/hermetica               SCR-08 · Dorm detail
│   └── /dormitories/valkyrie                SCR-08 · Dorm detail
├── /personas                               SCR-09 · Persona Directory
│   └── /personas/:personaId                 SCR-10 · Persona Profile
├── /quality                                SCR-11 · QA & Review
│   └── /quality/:reviewId                   SCR-11 · Review detail
├── /approvals                              SCR-12 · Approval center
│   └── /approvals/:approvalId               SCR-12 · Approval detail
├── /archives                               SCR-13 · Archive & evidence search
│   └── /archives/:artifactId                SCR-13 · Read-only record
├── /briefing                               SCR-14 · Owner Briefing
└── /system                                 SCR-15 · Connection/provenance/readiness
```

### IA-04. Navigasi operasional

**Primary:** Overview, Headquarters, Missions, Messenger, Personas.

**Academy grouping:** Dormitories, ruang/hall, scene directory.

**Governance grouping:** QA, Approvals (dengan pending count), Archives, Owner Briefing.

**Utility:** integration/readiness status, legend `REAL TASK` vs `SIMULATION`, keyboard shortcuts, reduced motion, accessibility, viewport preferences.

Top-level semantic area yang telah dibicarakan (10 modul) tidak dihapus; hanya dikelompokkan untuk menghindari sepuluh tab dominan yang membebani desktop/mobile. Menu dan route tetap menuju modul yang sama.

**Persistent owner strip** (disarankan): `Ritsuka controller`, `Mission active` (verified only), `QA pending`, `Owner approvals`, `Last sync`, `Live/Stale/Offline`, dan akses cepat ke command. Jika angka tidak tersedia, tampilkan `Unknown`/`Not connected`, jangan `0`.

### IA-05. Global search / pivot

Pencarian **default hanya Operational Results** lintas `mission`, `persona`, `operational thread`, `review`, `approval`, `archive` dengan **typed results**, provenance, dan filter sumber. Jika simulated dialogue/chronicle disimpan, tampilkan hanya melalui **tab terpisah `Simulation Lore` yang dipilih eksplisit**; tidak boleh ikut default results, evidence search, metrik, atau hitungan audit. Tiap tab memiliki query scope dan label semantik sendiri, bukan sekadar warna atau filter kosmetik. Hasil lintas plane tidak bisa digabung atau dipindahkan sebagai evidence melalui drag, paste, atau deep-link. Semua objek operasional tetap punya deep-link/breadcrumb menuju sumber yang sah.

## IA-06. Information hierarchy pada tiap area

| ID | Area | Primary question | Primary object | Secondary links | Read/write boundaries |
|---|---|---|---|---|---|
| A01 | Overview | Apa perlu tindakan sekarang? | Approval, blocker, mission | Briefing/QA/Missions | Perintah baru ke Ritsuka; lainnya baca |
| A02 | Headquarters | Siapa di mana, dan mengapa? | Persona presence, space | Profile/Mission/Thread | Scene interaction; no direct tool writes |
| A03 | Missions | Apa yang berjalan, siapa pelaku nyata? | Mission, task | Reviews/Approvals/Evidence | Owner → Ritsuka; scope required |
| A04 | Messenger | Apa dibicarakan dan atas konteks apa? | Operational thread, message | Mission/Persona/Evidence | `messages/operations` hanya work; simulation chat adalah `headquarters/lounge` terisolasi; work commands mediated by Ritsuka |
| A05 | Dormitories | Apa identitas tim 7-7-7? | Dorm affiliation | Persona profile, Space | Info-only; membership changes require owner |
| A06 | Personas | Siapa specialist yang tepat? | Persona registry | Contributions/Threads | Identity and scopes read-only |
| A07 | QA | Sudah diverifikasi oleh siapa? | Review + verdict | Deliverable/Mission | Rinne QA, owner visibility, no self-verification |
| A08 | Approvals | Tindakan mana memerlukan izin? | ApprovalRequest | Mission/Risk/Evidence | Owner decision; runtime must enforce |
| A09 | Archives | Dari mana asal klaim hasil? | EvidenceBundle, DecisionRecord | Mission/Review/Thread | Immutable/read-only conceptual contract |
| A10 | Briefing | Apa berubah sejak terakhir? | Briefing snapshot | Approvals/Missions | Summary of evidenced deltas only |
| A11 | System | Seberapa bisa dipercaya feed ini? | Connector/Runtime status | Evidence/Connection diagnostics | Readiness explanation; no hidden activation |

## IA-07. Conceptual entity graph

```mermaid
flowchart TD
    Owner[Owner] -->|instruction| Controller[Ritsuka Xyn / single controller]
    Controller -->|creates/triages| Mission[Mission]
    Mission --> Task[Task / Work Package]
    Controller -->|verified dispatch| Specialist[Specialist Execution]
    Specialist -->|delivers| Deliverable[Deliverable + Evidence]
    Deliverable --> Review[Rinne QA Review]
    Review -->|verdict| Controller
    Mission --> Approval[Owner Approval Request]
    Owner -->|allow once / deny / clarify| Approval
    Approval -->|permission-gated transition| Mission
    Mission --> Thread[Operational Thread]
    Deliverable --> Archive[Evidence Archive]
    Controller -->|final with actual contributors| Owner
    Persona[Canonical Persona Identity] --> Membership[Dormitory Affiliation]
    Persona --> Presence[Scene Presence]
    Presence --> World[Living World]
    World -.->|illustration only| Mission
    Sim[Simulation Dialogue] --> World
    Sim -. no authority .-> NoTool[No tool calls / no operational mutations]
```

Graph menjelaskan hubungan produk. Tidak menetapkan library, database schema, endpoint, permission implementation, atau async agent runners.

### IA-08. Object dictionary

| Object | Kontrak minimal konseptual | Perilaku |
|---|---|---|
| `Persona` | `canonical_id`, `display_name`, `accountable_domain`, `dorm_proposal`, `authority_boundary` | ID kanonis dari source XYN; tidak diregenerasi |
| `Dormitory` | `key`, `name`, `palette`, `domain_culture`, `members[7]`, `mapping_status` | Afiliasi bukan permission boundary |
| `Mission` | `id`, `owner_intent`, `scope`, `requested_at`, `controller`, `status`, `evidence_state` | Source of truth untuk kerja |
| `Task` | `id`, `mission_id`, `deliverable`, `assignee_execution_proof`, `scope`, `status`, `wave_id?`, `dispatch_role?` | Assignment nyata dari runtime; 1 lead + hingga 2 reviewer per wave (baseline policy) dan lintas dorm |
| `ExecutionRecord` | `mode`, `runtime`, `run_id?`, `wave_id?`, `dispatch_role?`, `delegation_depth?`, `started_at?`, `finished_at?`, `capability_state`, `evidence_ref?` | `dispatch_role` = LEAD / REVIEWER / SUPPORT sesuai tugas nyata; **max 1 lead + up to 2 reviewers per wave** baseline, bukan batas implisit untuk support tanpa keputusan; depth policy ditentukan kontrak runtime/owner, tidak diasumsikan angka tetap. Distinguish NATIVE, DIRECT_PROFILE, ASSISTED, UNAVAILABLE, FAILED, BLOCKED, UNVERIFIED |
| `Review` | `id`, `reviewer_id`, `deliverable_ref`, `verdict`, `findings`, `evidence_refs`, `time` | Rinne wajib untuk semua specialist deliverables |
| `ApprovalRequest` | `id`, `action`, `scope`, `risk`, `requester`, `owner_decision?`, `decision_provenance?`, `expires_at?`, `grant_state?`, `runtime_ack?`, `operation_binding?` | Owner UI decision ≠ effective runtime grant; require least-privilege per-action binding, single use, no automatic Always Allow |
| `Message` | `id`, `thread_id`, `author_identity`, `type`, `source`, `created_at`, `refs` | Simulated pesan terpisah dari operational |
| `EvidenceBundle` | `id`, `source`, `version_or_revision`, `provenance`, `location`, `review_ref?` | Read-only archive reference |
| `PresenceProjection` | `persona_id`, `space`, `visual_state`, `basis`, `last_confirmed` | Avatar hanya proyeksi, bukan evidence |
| `SimulationEvent` | `id`, `persona_id`, `space_id`, `ambient_action`, `session_context`, `simulation_flag=true` | No tool/mission writes |
| `ConnectionStatus` | `runtime`, `transport/capability`, `last_sync`, `freshness`, `error` | Never infer from existing files only |

`?` berarti opsional pada draft dictionary, **bukan** izin menghilangkan bukti otorisasi yang diwajibkan saat eksekusi. `wave_id`/`dispatch_role` menjelaskan audit trail; pengendalian concurrency nyata wajib diverifikasi pada controller/runtime. Satu wave tidak boleh dinyatakan sesuai hanya karena UI menggambar 1 lead + 2 reviewers. `delegation_depth` adalah observability field, **bukan** deklarasi batas kedalaman baru yang belum diputus owner. Object names ini adalah bahasa desain, **bukan** kontrak schema/API final.

## IA-09. Strict real-task separation

### IA-09.1. Dua plane, enam label yang saling jelas

| Plane | Label visual utama | Fakta yang boleh ditampilkan | Bukti yang wajib |
|---|---|---|---|
| Operational | `REAL TASK` | Assigned/executing/complete dari run nyata | Mission + run/source event + freshness |
| Operational | `SYSTEM STATUS` | Connection, capability, delay, unknown | Status connector yang diobservasi |
| Operational | `QA REVIEW` | Rinne reviewing/pass/revise/blocked | Review record, verdict, timestamp |
| Operational | `AWAITING APPROVAL` | Action belum boleh dieksekusi | Approval object dengan scope dan owner decision |
| Historical | `ARCHIVED EVIDENCE` | Output terdahulu, hasil terminal, keputusan | Source provenance/record |
| Narrative | `SIMULATION` | Pose, jalan, ngobrol, istirahat, narasi karakter | Sumber scene/simulation; tidak pernah evidence kerja |

### IA-09.2. Cross-plane contract

1. Operational record boleh memengaruhi **visual avatar** (`mission is executing` → avatar di workstation), tetapi tidak sebaliknya (`avatar at desk` **bukan** `mission is executing`).
2. Simulated dialogue tidak bisa memanggil tool atau membuat task dengan menyisipkan perintah. Pesan pemilik yang berisi instruksi kerja harus keluar dari simulation channel dan dikirim melalui Ritsuka dengan acknowledgment eksplisit.
3. Jangan memakai indikator `Running`, spinner pekerjaan, task progress bar, atau count hasil kerja untuk ambient movement.
4. Ketika connector **offline/stale/unverified**, scene hanya menampilkan **last known** dengan timestamp atau `not connected` — tidak mengarang bahwa 21 agent live.
5. Simulated small talk boleh berperilaku karakter, tetapi label/riwayat tidak boleh menyerupai pesan kerja sungguhan.
6. Semua tindakan yang dapat mengubah filesystem, repository, layanan atau jadwal berada pada operational permission gate di luar display layer.

### IA-09.3. Source-confidence vocabulary

`VERIFIED`, `OBSERVED`, `INFERRED`, `PROPOSED`, `UNKNOWN`, `UNAVAILABLE`, `STALE`, `FAILED`, `BLOCKED`. Jangan menyamakan `PROPOSED` dengan `VERIFIED`. UI tidak otomatis mengubah `ASSISTED` menjadi `NATIVE` hanya karena pesan/peran terlihat serupa.

## IA-10. Canonical journeys dan transitions

### J-FLOW-01: Owner mission

`Owner command → Ritsuka triage → domain specialist mandatory (where applicable & actually available) → deliverables → Rinne QA → Ritsuka synthesis → Owner final → Archive`.

- Jika `review-only`, alur berhenti pada recommendation/evidence, **tanpa code edits**.
- Jika dispatch tidak tersedia, laporkan `UNAVAILABLE`/`ASSISTED` sesuai mode yang benar; jangan memalsukan specialist execution.
- Jika action memerlukan izin, buat `ApprovalRequest` dan **hentikan** aksi sampai keputusan owner tercatat dan permission efektif.
- Default satu lead + maksimal dua reviewers per wave berdasarkan kontrak XYN; Ritsuka menjadwalkan wave bergantung dependency, mencatat `wave_id` dan role aktual. Ini bukan kewajiban mengaktifkan 21 persona atau bukti enforcement runtime.

### J-FLOW-02: Ambient persona conversation

`HQ → avatar → Persona Card → Enter Simulation → labeled dialogue → exit`.

- Chat simulasi memiliki namespace dan visual tone tersendiri.
- Tidak ada `task assigned`, `specialist dispatched`, atau `owner approval` yang muncul hanya dari dialog simulasi.
- CTA 'Buat misi nyata' **tidak** meneruskan teks tanpa review: transfer ke Ritsuka composer, tampilkan intent/scope, lalu owner submit secara sadar.

### J-FLOW-03: QA revision

`Deliverable (review due) → Rinne verdict FAIL/PASS_WITH_LIMITATIONS/BLOCKED/PASS/NOT_TESTED → findings → Ritsuka decides authorized remediation path → specialist revises if in scope → distinct review evidence`.

Setiap revisi mendapat `review_attempt`, `previous_review_ref`, dan risiko tersisa. Jika review FAIL berulang, kontradiksi review tak terselesaikan, atau perubahan membutuhkan izin di luar scope, **escalate ke owner** dan hentikan retry otomatis; tidak ada siklus tanpa batas. Jika **Rinne adalah penulis deliverable** (mis. test plan, test suite, QA policy), Rinne **tidak** menilai karyanya sendiri; **Reika** melakukan independent maker-checker review atas deliverable Rinne, dan Ritsuka mempertanggungjawabkan synthesis. Hasil Reika bukan izin owner dan tidak memulai recursive QA chain. Reika tetap tidak menggantikan Rinne untuk deliverable spesialis lain.

### J-FLOW-04: Approval

`Action request (exact tool/action + target + scope + risk + freshness) → authenticated owner decision (Allow Once / Deny / Clarify) → bounded server-side grant binding → runtime adapter verifies actual effective permission immediately before operation → actual action OR BLOCKED → execution evidence + immutable decision audit → owner report`.

**Mekanisme konseptual yang wajib dibuktikan saat implementasi:** (a) owner identity dan decision source valid; (b) approval terkait tepat ke *satu* operation envelope/task/target; (c) scope, expiry, least privilege, dan single-use/replay protection enforce pada execution layer, bukan hanya browser; (d) deny/expired/mismatched/stale/duplicate/revoked/runtime-unreachable = **deny by default**; (e) request tidak beralih menjadi `APPROVED` hanya karena UI menampilkan konfirmasi; (f) log mencatat decision, runtime acknowledgement, dan action outcome secara terpisah; (g) idempotency/partial failure dicegah melalui operation record. Bentuk konkret credential/token/protocol **belum dipilih** dan memerlukan capability audit + owner approval. `Always Allow` tidak tersedia secara otomatis.

## IA-11. Mission lifecycle vocabulary

State berikut adalah **kontrak konseptual untuk proyeksi**. Jangan menerapkan transisi hanya karena animasi atau button UI. Perubahan harus memiliki real event dengan provenance, actor, scope, dan timestamp; runtime mungkin punya nama state lain yang memerlukan mapping eksplisit.

| State | Makna / kondisi masuk | Transisi yang diizinkan secara konseptual | Guardrail |
|---|---|---|---|
| `RECEIVED` | Owner intent tercatat | `TRIAGED`, `CANCEL_REQUESTED` | Tidak menyebut executing |
| `TRIAGED` | Scope dan domain dianalisis Ritsuka | `ROUTED`, `NEEDS_CLARIFICATION`, `CANCEL_REQUESTED` | Tidak ada dispatch imajiner |
| `NEEDS_CLARIFICATION` | Owner harus menjawab | `TRIAGED`, `CANCEL_REQUESTED` | Tidak lanjut otomatis |
| `ROUTED` | Specialist assignment terbukti | `IN_PROGRESS`, `BLOCKED`, `CANCEL_REQUESTED` | Assignment ≠ output produced |
| `IN_PROGRESS` | Event eksekusi nyata berlangsung | `REVIEW_PENDING`, `BLOCKED`, `FAILED`, `TIMED_OUT`, `CANCEL_REQUESTED`, `ABORTED` | Animasi bukan event |
| `REVIEW_PENDING` | Deliverable menunggu reviewer | `QA_PASS`, `REVISION_REQUIRED`, `BLOCKED`, `CANCEL_REQUESTED` | Belum verified |
| `REVISION_REQUIRED` | Rinne meminta perbaikan | `ROUTED`, `BLOCKED`, `CANCEL_REQUESTED` | Tidak final/auto retry |
| `QA_PASS` | Deliverable memenuhi review gate | `APPROVAL_PENDING`, `REPORT_READY`, `CANCEL_REQUESTED` | QA ≠ izin eksekusi baru |
| `APPROVAL_PENDING` | Action memerlukan keputusan owner | `APPROVED`, `DENIED`, `CLARIFICATION`, `CANCEL_REQUESTED` | Izin efektif tetap diverifikasi saat action |
| `APPROVED` | Keputusan owner valid, *belum* memastikan action telah dieksekusi | `IN_PROGRESS`, `REPORT_READY`, `BLOCKED` | Jangan jalankan sebelum grant efektif |
| `DENIED` / `CLARIFICATION` | Izin ditolak atau masih ada pertanyaan | `BLOCKED` / `TRIAGED` setelah owner menjawab | No implied permission |
| `REPORT_READY` | Ritsuka synthesis dengan bukti tersedia | `COMPLETED`, `BLOCKED` | Named contributions harus berbasis actual run |
| `COMPLETED` | Output selesai dilaporkan | `ARCHIVED` | Tidak berarti deployed / rollback unnecessary |
| `ARCHIVED` | Rekam bukti immutable | — | Tidak menyunting evidence diam-diam |
| `BLOCKED` / `FAILED` | Terhenti karena ketergantungan atau error | `TRIAGED`, `CANCEL_REQUESTED`, `RECOVERY_PENDING` melalui keputusan berizin | Tidak disamakan done |
| `CANCEL_REQUESTED` | Owner/controller meminta pembatalan sesuai otoritas | `CANCELLING`, `CANCELLED`, `BLOCKED` | Permintaan cancel ≠ terbukti berhenti |
| `CANCELLING` | Upaya menghentikan active run berlangsung | `CANCELLED`, `ABORTED`, `BLOCKED` | Harus menunggu ack/termination proof |
| `CANCELLED` | Pekerjaan dihentikan terkendali dan diverifikasi | `ARCHIVED`, `ROLLBACK_PENDING` bila side effect perlu kompensasi | Tidak otomatis menghapus side effects |
| `ABORTED` | Run terhenti paksa/darurat dengan bukti | `RECOVERY_PENDING`, `ROLLBACK_PENDING`, `ARCHIVED` berdasar dampak | Jangan mengklaim rollback sukses |
| `TIMED_OUT` | Timeout terobservasi pada runtime | `RECOVERY_PENDING`, `CANCEL_REQUESTED`, `BLOCKED` | Timeout ≠ process terminated |
| `RECOVERY_PENDING` | Perlu keputusan safe retry/repair/resume | `TRIAGED`, `ROLLBACK_PENDING`, `BLOCKED` setelah penilaian | No unattended retries, particularly destructive actions |
| `ROLLBACK_PENDING` | Ada side effect nyata yang harus dipulihkan dan scope mengizinkan | `ROLLED_BACK`, `ROLLBACK_FAILED`, `BLOCKED` | Rollback terpisah, perlu otorisasi jika side effect berisiko |
| `ROLLED_BACK` | Restorasi/kompensasi terbukti via evidence | `ARCHIVED` | Tidak berarti semua external effects pasti reversible |
| `ROLLBACK_FAILED` | Pemulihan gagal / parsial | `BLOCKED`, `RECOVERY_PENDING` dengan eskalasi owner | Jangan tampilkan operation sukses |

**Modeling note:** `ABORTED`, `ROLLED_BACK` dan `CANCELLED` adalah outcome dari execution/action yang dapat diproyeksikan pada mission; per mission dengan banyak tindakan, rekam **action/attempt-level outcomes** terpisah agar satu rollback tidak menyamarkan tindakan lain yang masih aktif. `DENIED` tidak memberi izin untuk menjalankan operation. State tetap bisa berbeda per runtime dan adapter; jangan memaksakan dukungan yang belum dibuktikan.

**Invariants:** termination ack required before `CANCELLED`, compensating evidence before `ROLLED_BACK`, owner decision/effective grant before risky retry/rollback, idempotency key/scope check before repeat attempts, no QA self-review. Partial side effect memicu owner-visible exception dan bukan success.

## IA-12. World, rooms, dan edges

### Zoning

- **Grand Command Hall:** kantor simbolik Ritsuka dan owner briefing; bukan permission engine.
- **Astraea Wing:** navy/silver, governance culture; anggota usulan sesuai file #03.
- **Hermetica Wing:** charcoal/gold, research/forensics; bukan satu-satunya area QA/security.
- **Valkyrie Wing:** white/cobalt, rapid operations; bukan area eksklusif dev.
- **Cross-Dorm Operations Floor:** dispatch team campuran, shared mission state.
- **QA Chamber:** Rinne review, cross-dorm QA.
- **Owner Approval Chamber:** status keputusan owner dan risikonya.
- **Messenger Atrium:** threads dan channel; teks kerja vs sim dibedakan.
- **Archives & Memory Hall:** evidence dan keputusan dengan provenance; bukan auto-shared specialist memory.
- **Social Spaces:** commons/courtyard/library/rooftop; simulation only, kecuali owner membuka panel operasional eksplisit.

Satu persona dapat secara visual berinteraksi di berbagai ruang. Ruangan tidak boleh dipakai sebagai ACL untuk data, task, atau routing.

### Spatial navigation concepts

- Kamera isometric, pan, zoom dengan kontrol eksplisit; jump-to-room dan jump-to-persona.
- Room label selalu punya nama tekstual, type, dan count status **yang jelas basisnya**.
- Semantically meaningful overlays: Mission, Simulation, QA, Approval, Connectivity.
- Scene tidak perlu di-render penuh untuk mengakses data; selalu ada daftar/alternative view untuk aksesibilitas dan perangkat lemah.

## IA-13. Access, trust, dan governance

| Aktor | Boleh membaca | Boleh meminta | Boleh memberi approval? | Boleh langsung mengeksekusi? |
|---|---|---|---|---|
| Owner | Semua informasi dalam scope yang berizin | Mission, keputusan, feedback | **Ya**, dengan scope | Hanya melalui tool/effective authorization |
| Ritsuka | Project context yang diizinkan | Dispatch, review, clarification | **Tidak menggantikan owner** | Hanya sesuai owner scope dan runtime capabilities |
| Specialist | Subset scoped task + curated context | Handoff, clarification, dissent | Tidak | Hanya tool yang diizinkan dalam task envelope |
| Rinne | Deliverable/evidence scoped | Revisions, QA findings | Tidak untuk owner-risk actions | QA checks sesuai scope; no self-certification |
| Simulation Persona | Scene/character narrative context | Tidak ada operational request | **Tidak** | **Tidak pernah** |

**Approval trust boundary:** UI client tidak berwenang menerbitkan grant. Adapter hanya boleh mengeksekusi jika owner decision server-side valid, operation envelope sama, runtime permission efektif, dan grant belum kedaluwarsa/digunakan. Event replay, disconnect, token mismatch, dan partial acknowledgement harus fail-closed; bukti decision dan execution dicatat terpisah. Simulation message, scene gesture, atau CSS badge tidak pernah menjadi grant.

Sistem ini tidak menetapkan role/auth/SSO aktual ataupun mengklaim enforcement telah berjalan. Tidak ada invisible background execution, duplicated credentials, shared secret memory, atau delegated blanket privilege karena persona muncul di scene.

## IA-14. Desktop/mobile content architecture

- **Desktop:** HQ canvas sebagai large primary pane dengan contextual right inspector; global left nav ringkas, status strip; panel dapat ditutup.
- **Mobile:** mode daftar sebagai pilihan utama untuk operations; HQ sebagai view eksplorasi opsional dengan pan/zoom sederhana. Bottom/nav drawer berdasarkan prioritas; semua approvals/QA bisa diakses tanpa canvas.
- **Low power/reduced motion:** static room map/list; tanpa animasi berulang; tetap semua fungsi operasional tersedia.
- **Connection degraded:** banner sistem yang persisten; real-task data diberi waktu observasi; `Unknown` dan `0` harus terbedakan.

## IA-15. Accessibility dan quality criteria

- Keyboard navigable untuk semua aksi penting, termasuk daftar room/avatar tanpa drag.
- Accessible name dari setiap persona, room, status, dan badge; pengertian status tidak tergantung palette dorm.
- Screen reader announces `Simulation` sebelum dialog ambient; aktivitas nyata menyertakan source/time.
- Reduced-motion respected; custom camera/zoom mempunyai kontrol alternatif yang setara.
- Timezones explicit (default display Asia/Jakarta jika owner memilih) dan relative timestamps punya absolute detail.
- Content hierarchy dan kontras teks tidak kalah oleh ilustrasi/blur.
- Fokus keputusan utama tetap terlihat ketika side panel/scene bergerak.

## IA-16. IA acceptance checks (conceptual)

- **AC-IA-01:** Satu klik dari Overview menuju Approvals, Mission, QA, dan Messenger.
- **AC-IA-02:** Setiap task nyata memiliki link ke mission dan evidence/provenance atau status insufficient data.
- **AC-IA-03:** Setiap simulasi mempunyai label permanen dan tidak dapat mengirim action tool.
- **AC-IA-04:** Seluruh 21 identitas punya canonical IDs dan satu mapping dorm usulan yang jumlahnya 7-7-7.
- **AC-IA-05:** Real-task routing tidak dibatasi dorm affiliation.
- **AC-IA-06:** Pending approval menahan tindakan; audit read-only bukan implement permission.
- **AC-IA-07:** Semua specialist deliverables punya Rinne QA state dan verdict eksplisit sebelum disebut verified.
- **AC-IA-08:** Runtime `UNVERIFIED`, `ASSISTED`, dan `NATIVE` tidak digabung menjadi satu klaim kemampuan.
- **AC-IA-09:** UX dapat berfungsi sebagai read-only/unknown saat tidak ada connector live, tanpa fabricated progress.
- **AC-IA-10:** User mobile/keyboard bisa menyelesaikan approval/QA inspection tanpa dunia isometric.
- **AC-IA-11:** Owner decision `Allow Once` tidak berpengaruh sebelum operation-bound runtime acknowledgement; stale, replay, mismatch, deny, offline → blocked dengan provenance.
- **AC-IA-12:** Request cancel, ack cancel, abort, timeout, recovery dan rollback dibedakan; rollback bukan asumsi bahwa side effect dapat dihapus.
- **AC-IA-13:** Search default mengembalikan Operational Results saja; Simulation Lore memerlukan tab terpisah yang dipilih eksplisit.
- **AC-IA-14:** Rinne tidak dapat me-review output yang dia tulis; Reika memeriksa deliverable Rinne; revisi QA berulang tidak berjalan otomatis.
- **AC-IA-15:** `ExecutionRecord` mencatat wave dan role dengan evidence; pemenuhan concurrency tidak disimpulkan dari UI.

## IA-17. Open decisions dan dependencies

| ID | Keputusan | Otoritas | Status |
|---|---|---|---|
| OD-IA-01 | Nama final dan urutan primary navigation | Owner | PROPOSED |
| OD-IA-02 | 7-7-7 mapping nama persona | Owner | PROPOSED (lihat dokumen #03) |
| OD-IA-03 | Batas konten simulated dialogue, retention, privacy | Owner + security review saat implementation | OPEN |
| OD-IA-04 | Capability map runtime dan event provenance | Verified runtime audit, future | UNKNOWN |
| OD-IA-05 | Styling final dan scene art direction | Owner, design review | PROPOSED |
| OD-IA-06 | Role/access untuk non-owner users | Owner | OUT_OF_SCOPE until approved |

**Handoff:** lanjut ke [02 — Screen Blueprint](02-screen-blueprint.md) dan [03 — Persona/Dormitory Roster](03-persona-dormitory-roster.md) untuk detail experience dan identitas.
