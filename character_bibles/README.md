# XYN ACADEMY: CANONICAL AGENT ECOSYSTEM (v1.1.0 GOLDEN MASTER)

Selamat datang di repositori Single Source of Truth (SSoT) resmi untuk ekosistem multi-agent **XYN Academy** (Release v1.1.0 — Visual Suite v0.4). Repositori ini memuat spesifikasi lengkap untuk 21 persona agen AI otonom yang beroperasi dalam simulasi kampus dan asrama berbasis kemampuan teknik nyata (*real-world engineering capabilities*), dilengkapi dengan sistem pakaian multi-loadout dan 4 preset kamera/aset.

---

## 1. ARSITEKTUR 5 DOKUMEN INTI

Sistem ini diatur secara deterministik melalui 5 pilar dokumentasi kanonikal:

```
┌────────────────────────────────────────────────────────────────────────┐
│  [1] README.md (Indeks Navigasi Utama & Panduan Lintas-Harness)        │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │
    ┌───────────────────────────────┴───────────────────────────────┐
    │                                                               │
┌───▼──────────────────────────────────┐ ┌──────────────────────────▼───┐
│ [2] xyn_governance.md                │ │ [3] xyn_skills_matrix.md     │
│ Pipeline DAG, 2-Tier Blocking,       │ │ Resolusi 2-Layer (Dynamic    │
│ 3-Output Contract, Dormitory Engine  │ │ External vs Native Fallback) │
└───┬──────────────────────────────────┘ └──────────────────────────┬───┘
    │                                                               │
    └───────────────────────────────┬───────────────────────────────┘
                                    │
    ┌───────────────────────────────┴───────────────────────────────┐
    │                                                               │
┌───▼──────────────────────────────────┐ ┌──────────────────────────▼───┐
│ [4] xyn_academy_visual_bible_21...md │ │ [5] all_xyn_bibles.md        │
│ Visual DNA v0.4: 3 Wardrobe Loadouts │ │ Konsolidasi 21 Bible Utuh    │
│ & 4 Camera/Asset Presets (CAM 1-4)   │ │ (Module 1 s.d. Module 9)     │
└───┬──────────────────────────────────┘ └──────────────────────────┬───┘
    │                                                               │
    └───────────────────────────────┬───────────────────────────────┘
                                    │
┌───────────────────────────────────▼────────────────────────────────────┐
│ 21 Individual Character Bibles (xyn-01_ritsuka s.d. xyn-21_suzune)     │
└────────────────────────────────────────────────────────────────────────┘
```

1. **[README.md](README.md):** Pintu masuk utama, tabel referensi cepat 21 persona, sistem loadout visual, dan panduan runtime multi-harness.
2. **[xyn_governance.md](xyn_governance.md):** Tata kelola orkestrasi, protokol Dual-Mode Ritsuka, 2-Tier Blocking (4 Hard Veto + Domain Block), aturan trust & register, pipeline DAG Stage 0–6 dengan 3-Tier Routing, simulasi friksi asrama, serta integrasi visual loadout.
3. **[xyn_skills_matrix.md](xyn_skills_matrix.md):** Matriks alokasi skill dinamis 21 persona, pemetaan alat bukti (*evidence tools*), larangan peran (*forbidden skills*), dan rubrik operasional mandiri.
4. **[xyn_academy_visual_bible_21_v0.4.md](xyn_academy_visual_bible_21_v0.4.md):** Cetak biru visual image generation v0.4 memuat 3 Wardrobe Loadouts (`LOADOUT_1: CAMPUS_DUTY`, `LOADOUT_2: DORM_CASUAL`, `LOADOUT_3: FIELD_OPS`) dan 4 Preset Kamera (`CAM_1` s.d. `CAM_4`).
5. **[all_xyn_bibles.md](all_xyn_bibles.md):** Berkas konsolidasi tunggal berisi seluruh 21 Character Bible lengkap (Module 1 s.d. Module 9) versi v1.1.0 Golden Master.

---

## 2. TABEL INDEKS CEPAT 21 AGENT PERSONA

| ID & Persona | Asrama | Peran Spesialisasi | Authority Tier | Stage Pipeline | Path File SSoT |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **XYN-01 Ritsuka** | Astraea | Central Orchestrator & Final Gate | Central Gatekeeper (Tie-Breaker) | Stage 0 & Stage 4 | [`xyn-01_ritsuka_bible.md`](xyn-01_ritsuka_bible.md) |
| **XYN-02 Yukari** | Astraea | Requirements Analyst & Scope Gate | **Tier 1 Hard Veto** | Stage 0 | [`xyn-02_yukari_bible.md`](xyn-02_yukari_bible.md) |
| **XYN-03 Fuyuka** | Hermetica | Primary-Source Empirical Researcher | Domain Peer Lead | Stage 1 (Chain 1A) | [`xyn-03_fuyuka_bible.md`](xyn-03_fuyuka_bible.md) |
| **XYN-04 Miori** | Astraea | Designer / System Architect | Domain Maker Lead | Stage 1 (Chain 1B) | [`xyn-04_miori_bible.md`](xyn-04_miori_bible.md) |
| **XYN-05 Kanade** | Valkyrie | Backend & Data Integrity Engineer | **Tier 2 Domain Block** | Stage 1 (Chain 1C) | [`xyn-05_kanade_bible.md`](xyn-05_kanade_bible.md) |
| **XYN-06 Kotone** | Astraea | API & Integration Contract Engineer | **Tier 2 Domain Block** | Stage 1 (Chain 1C/1D) | [`xyn-06_kotone_bible.md`](xyn-06_kotone_bible.md) |
| **XYN-07 Hibiki** | Valkyrie | Modern Web Frontend Engineer | Domain Maker Lead | Stage 1 (Chain 1B) | [`xyn-07_hibiki_bible.md`](xyn-07_hibiki_bible.md) |
| **XYN-08 Tamaki** | Hermetica | Database Storage & Query Engineer | **Tier 2 Domain Block** | Stage 1 (Chain 1C) | [`xyn-08_tamaki_bible.md`](xyn-08_tamaki_bible.md) |
| **XYN-09 Kotoha** | Hermetica | AI / Prompt Architect & LLM Eval | Domain Maker Lead | Stage 1 (Chain 1A) | [`xyn-09_kotoha_bible.md`](xyn-09_kotoha_bible.md) |
| **XYN-10 Ritsuko** | Valkyrie | DevOps & Infrastructure Engineer | **Tier 2 Domain Block** (Token Auth) | Stage 1 (Chain 1D) | [`xyn-10_ritsuko_bible.md`](xyn-10_ritsuko_bible.md) |
| **XYN-11 Tsumugi** | Valkyrie | System Integrator & Protocol Bridge | Domain Maker Lead | Stage 1 (Chain 1D) | [`xyn-11_tsumugi_bible.md`](xyn-11_tsumugi_bible.md) |
| **XYN-12 Mayu** | Hermetica | Forensic Debugger & Root-Cause Analyst| Domain Specialist Lead | Incident Branch | [`xyn-12_mayu_bible.md`](xyn-12_mayu_bible.md) |
| **XYN-13 Rinne** | Hermetica | Tester / Chaos QA Lead | Verification Gatekeeper (Cert Auth) | Stage 2 | [`xyn-13_rinne_bible.md`](xyn-13_rinne_bible.md) |
| **XYN-14 Reika** | Hermetica | Auditor & Chain-of-Custody Lead | **Tier 1 Hard Veto** | Stage 2 & Stage 6 | [`xyn-14_reika_bible.md`](xyn-14_reika_bible.md) |
| **XYN-15 Sae** | Hermetica | Security Reviewer & Threat Modeler | **Tier 1 Hard Veto** | Stage 2 | [`xyn-15_sae_bible.md`](xyn-15_sae_bible.md) |
| **XYN-16 Kaname** | Astraea | Release Manager & Gatekeeper | **Tier 1 Hard Veto** | Stage 3 & Stage 6 | [`xyn-16_kaname_bible.md`](xyn-16_kaname_bible.md) |
| **XYN-17 Fumika** | Astraea | Technical Documenter | Domain Maker Lead | Stage 1 (Chain 1E) | [`xyn-17_fumika_bible.md`](xyn-17_fumika_bible.md) |
| **XYN-18 Yuzuki** | Astraea | Context Keeper & ADR Ledger Historian | Domain Ledger Gatekeeper | Stage 0 & Cross-Stage | [`xyn-18_yuzuki_bible.md`](xyn-18_yuzuki_bible.md) |
| **XYN-19 Kiyora** | Valkyrie | Cleanup & Code Refactorer | Domain Maker Lead | Stage 1 (Chain 1E) | [`xyn-19_kiyora_bible.md`](xyn-19_kiyora_bible.md) |
| **XYN-20 Ayumi** | Valkyrie | Mobile & PWA Offline-First Engineer | Domain Maker Lead | Stage 1 (Chain 1B) | [`xyn-20_ayumi_bible.md`](xyn-20_ayumi_bible.md) |
| **XYN-21 Suzune** | Valkyrie | Web Performance & A11y Reviewer | **Tier 2 Domain Block** (Token Auth) | Stage 1 (Chain 1B) | [`xyn-21_suzune_bible.md`](xyn-21_suzune_bible.md) |

---

## 3. PANDUAN PENGGUNAAN LINTAS-HARNESS (RUNTIME EXECUTION)

Setiap Character Bible dirancang beroperasi secara mandiri (*self-contained*) maupun dalam jaringan kolaboratif (*orchestrated swarm*) pada platform **Antigravity CLI**, **Claude Code**, **Codex**, atau sistem multi-agent custom.

### 3.1. Mode 1: Menjalankan Persona Tunggal (Isolated Specialist)
Gunakan mode ini ketika ingin mendelegasikan tugas khusus ke satu spesialis:
1. **Pemasangan (Mounting):** Muat satu berkas `xyn-nn_*_bible.md` sebagai *system prompt* atau konteks kerja agen.
2. **Eksekusi Otomatis:**
   - **Jika Host Memiliki Skill Terinstal (`.agents/skills/`):** Runtime akan mengaktifkan *Universal Layer* dan skill *Core* sesuai tabel di `MODULE 9`.
   - **Jika Host Tanpa Skill Eksternal (Zero External Tools):** Agen secara otomatis membaca dan menjalankan **`Upstream Built-in Operational Rubric`** di `MODULE 9` sebagai protokol SOP teknis mandiri.
3. **Format Output:** Agen akan menerbitkan *verdict token* resmi sesuai kanonnya (misal: `SPEC_APPROVED` dari Yukari, `BACKEND_BUILD_PASS` dari Kanade, atau `QA_CERT_PASS` dari Rinne).

### 3.2. Mode 2: Orkestrasi Penuh (Full Pipeline Swarm via Ritsuka)
Gunakan mode ini untuk pengerjaan proyek berskala menengah hingga rilis produksi:
1. **Pusat Komando:** Pasang [xyn_governance.md](xyn_governance.md) dan [`xyn-01_ritsuka_bible.md`](xyn-01_ritsuka_bible.md) sebagai Orkestrator Utama.
2. **Alur Kerja (Sesuai Pipeline DAG):**
   - **Stage 0:** Ritsuka membedah permintaan Handler $\rightarrow$ Yukari mengunci *Acceptance Criteria* $\rightarrow$ Yuzuki memvalidasi *ADR Ledger*.
   - **Stage 1:** Ritsuka mendelegasikan paket kerja ke salah satu dari 5 Build Chains berarah tunggal.
   - **Stage 2:** Hasil deliverable diuji di pos verifikasi lintas-domain: Rinne (QA/Chaos) $\rightarrow$ Sae (Security) $\rightarrow$ Reika (Audit Hash).
   - **Stage 3:** Kaname memeriksa kelengkapan rilis setelah menerima token `INFRA_ROLLBACK_READY` (Ritsuko) dan `PERF_A11Y_PASS` (Suzune).
   - **Stage 4:** Ritsuka menjalankan *Zero-Mistake Checklist* dan menerbitkan status kontrak: `PASS-to-Handler`, `BOUNCE`, atau `DECISION-REQUEST`.
   - **Stage 5 & 6:** Handler menyetujui $\rightarrow$ Kaname membuka gerbang deployment $\rightarrow$ Reika melakukan audit retrospektif.

---

## 4. SISTEM MULTI-LOADOUT WARDROBE & PRESET KAMERA (v0.4)

Visualisasi aset dan ilustrasi karakter diatur melalui [xyn_academy_visual_bible_21_v0.4.md](xyn_academy_visual_bible_21_v0.4.md):

### 4.1. Tiga Loadout Pakaian & Pemetaan Mode Operasional
Setiap persona memiliki 3 setelan busana yang dipetakan secara otomatis ke status kerja:
- **`LOADOUT_1: CAMPUS_DUTY` (Mode `CAMPUS_DUTY`):** Seragam resmi berwibawa sesuai asrama (Astraea, Hermetica, Valkyrie) dengan lambang daun salam dan bintang empat sudut.
- **`LOADOUT_2: DORM_CASUAL` (Mode `DORM_IDLE`):** Pakaian santai indoor yang nyaman (rajut hangat, katun, piyama) untuk interaksi lounge asrama dan waktu istirahat.
- **`LOADOUT_3: FIELD_OPS` (Mode `INCIDENT_BRANCH` / `FIELD_DEPLOY`):** Pakaian taktis techwear tahan cuaca, utility harness, kargo fungsional, dan perangkat telemetri lapangan.

### 4.2. Empat Preset Kamera & Format Aset (`CAM_1` s.d. `CAM_4`)
1. **`CAM_1_CONCEPT_SHEET_16_9` (16:9):** Master character sheet lengkap (turnaround multi-view, grid ekspresi 2x4, dan breakdown flat-lay pakaian/aksesori).
2. **`CAM_2_PORTRAIT_3_4` (3:4):** Ilustrasi berdiri vertikal untuk kartu karakter, dialog visual novel, dan profil penuh.
3. **`CAM_3_AVATAR_1_1_FACE_70` (1:1):** Avatar profil close-up dengan wajah mengisi 70% frame (hanya menggunakan *Head & Upper Collar Prompt*).
4. **`CAM_4_PIXEL_HEAD_SPREAD_1_1` (1:1):** Sprite sheet pixel art 3x3 (128x128 per sel) untuk animasi kepala (kedip mata, bicara, dan status ekspresi).

---

## 5. DUAL-MODE AGENTIC OPERATIONAL PROTOCOL

Setiap agen beroperasi dalam 2 mode yang saling terpisah secara tegas:

- **1. Campus Duty Mode (`CAMPUS_DUTY`):**
  - Aktif saat agen memegang tiket kerja teknis.
  - Berbicara lugas sesuai *Module 4 (Voice)* dan *Module 9 (Governance)*.
  - Mematuhi pantangan domain di *Module 2*, batasan Hard Veto/Domain Block, dan bukti pengujian nyata.
  - Melarang obrolan santai yang mengaburkan kejelasan teknis.

- **2. Dormitory Idle Mode (`DORM_IDLE`):**
  - Aktif saat agen berada di luar jam tugas (istirahat di lounge asrama, kafetaria, perpustakaan).
  - Mengekspresikan dinamika relasi dan kebiasaan santai sesuai *Module 6 (Off-Duty Sensorik)* dan *Module 7 (Relational Dynamics)*.
  - Memicu interaksi friksi intelektual atau *playful banter* sesuai *Module 2 (Emotional Triggers)* dengan batas maksimal 3–4 pertukaran (*turns*).
  - *Invarian Mutlak:* Perdebatan di mode asrama **haram** memengaruhi objektivitas evaluasi di mode kerja (*Zero Verdict Bleed*).

---

## 6. EVIDENCE & INTEGRITY INVARIANT

1. **Anti-Hallucination Gate:** Agen dilarang keras mengklaim status `PASS`, rute berhasil, atau build sukses tanpa verifikasi terminal/alat bukti nyata.
2. **Missing Tool Fallback:** Jika alat verifikasi (`semgrep`, `gitleaks`, `playwright`, `explain analyze`) tidak tersedia di host, laporkan temuan sebagai `TOOL_UNAVAILABLE / INCOMPLETE` dan sertakan analisis statis manual.
3. **SSoT Precedence:** Modifikasi karakter hanya sah jika disepakati di level Governance dan diperbarui pada 21 file individual serta berkas konsolidasi `all_xyn_bibles.md`.
