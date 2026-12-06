# XYN Portable v3 · Current handoff

**Branch aktif** adalah `main` pada checkout `persona-agent-project` (baseline `ea4a8a70`, mencakup impor `character_bibles/` v1.1.0 dan persetujuan owner `release_authorized: true` pada `e053b795`). Kandidat ini membawa competency lokal untuk 21 persona ke delapan target portable, tata kelola terpadu (`core/governance/governance.json`), `AcademyBridge` fail-closed (`owner_consent_active=False`), serta `docs/GLOSSARY.md` lintas-target. Matriks [native-competency-acceptance.md](../audits/native-competency-acceptance.md) tetap mencatat evaluasi native per-persona di host eksternal sebagai `INCOMPLETE` (berbasis fixture lokal). [Indeks bukti Miori](../audits/miori-reference-case/README.md) · [Phase F](../audits/PHASE-F.md)

## Alur kerja competency

Ritsuka menerima tugas, meneruskan entry `competencies/SKILL.md` milik spesialis yang ditugaskan, lalu menunjuk checker independen. Spesialis membaca prosedur dan resource sesuai tugas dari checkout atau bundle `.xyn-resources/<target>/<ID>/`. Host chat-only memerlukan lampiran resource yang relevan. Sumber upstream yang dipin berfungsi sebagai referensi pengembangan. Pemuatan competency memakai file lokal.

```powershell
python -m xyn competency XYN-04
python -m xyn competency XYN-04 visual-review.md
python -m xyn competency XYN-04 --target codex
```

Perintah tersebut membaca resource. Untuk menugaskan pekerjaan desain, kirim `xyn @miori Propose a dashboard layout` lewat sesi agent. Lihat [cara membaca bundle yang terpasang](../../USAGE.md#read-a-local-competency).

## Fase dan gate

- **A–C · DONE menurut laporan historis.** Baseline, runtime portable, dan installer dilaporkan selesai. Phase C mencatat matrix installer lintas delapan target.
- **D · PARTIAL.** Jalur satu pintu dan adapter diuji. Dispatch Antigravity CLI live tidak terverifikasi setelah probe terdahulu berakhir karena kuota HTTP 429. [Phase D](../audits/PHASE-D.md)
- **E · RATIFIED (`main`).** Governance core, CLI, bridge, dan unified reviewer catalog (`core/governance/governance.json`) tercakup. Owner menyetujui `release_authorized: true` (`e053b795`), meratifikasi `XYN-14` (`["XYN-15", "XYN-16"]`) sebagai `CANONICAL`, dan mengonfirmasi 5 tool borderline tetap `net:none`. [Phase E](../audits/PHASE-E.md)
- **F · PASS (Repository & Local Automated Gates).** Suite lokal otomatis pada `main` (pytest 0 failed / 0 skipped, `verify_personas.py`, `verify_portable.py`, `verify_runtime.py`, `build_adapters.py --check`, `scan_public_release.py`, `make_manifest.py --check`) diverifikasi bersih setelah perbaikan Academy privacy fail-closed (`owner_consent_active=False`), distribusi `docs/GLOSSARY.md`, dan pembersihan aturan manifest. [Phase F](../audits/PHASE-F.md)
- **External Live Host / Credential-Dependent Probes · OUT-OF-SHELL.** Uji live yang memerlukan kredensial atau aplikasi GUI eksternal (`GEMINI_API_KEY`, `TELEGRAM_BOT_TOKEN`, `OPENAI_API_KEY`, Antigravity IDE GUI) tetap berada di luar gerbang otomatis lokal dan dijalankan secara manual oleh owner bila diperlukan.

## Bukti dan batas klaim

**Observed · Phase F sebelumnya.** Bukti Git tree, SHA-256 arsip, suite, matrix, dan pemeriksaan statis untuk ekspor sebelumnya tercatat dalam `VERIFICATION.txt`. Angka tersebut berlaku untuk ekspor yang diidentifikasi di laporan Phase F. [Phase F](../audits/PHASE-F.md)

**Observed · AGY pada Phase F sebelumnya.** Dua putaran konsultasi terekam dari AGY CLI 1.5.20 di Windows Terminal. Dispatch spesialis dan penegakan governance live untuk kandidat competency masih berstatus `NOT_VERIFIED`. [Bukti Phase F](../audits/PHASE-F.md)

**Static evidence.** Pemeriksaan file, generator, dan paket tanpa trace sesi host diberi label `STATIC_PASS`, bukan `LIVE_PASS`.

## Keputusan yang telah diratifikasi (2026-12-06)

- Checker saat Reika (`XYN-14`) menjadi maker diratifikasi sebagai `["XYN-15", "XYN-16"]` dengan status `CANONICAL` (tidak lagi `PROVISIONAL`). [Runtime decisions](../audits/RUNTIME-DECISIONS.md#4-authority_tier--reviewers-mapping-decisions-d-1--d-5)
- Lima tool borderline (`XYN-15`, `XYN-17`, `XYN-04`, `XYN-10`, `XYN-13`) dikonfirmasi tetap `net:none` (fail-closed). [Daftar tool](../audits/RUNTIME-DECISIONS.md#1-owner-decided-capabilities-amendment-v13-d-3)
- `B-ISSUE-04` dan `B-ISSUE-05` ditutup di [BIBLE-ISSUES.md](../audits/BIBLE-ISSUES.md).
- `AcademyBridge` menggunakan default fail-closed `owner_consent_active=False` dengan opt-in eksplisit atau `XYN_ACADEMY_OWNER_CONSENT` / `XYN_ACADEMY_TRANSPORT`.
- `release_authorized: true` dicatat pada commit `e053b795` (`CHECKPOINT-2026-12-05.md`).
- **Probe eksternal yang tersisa untuk eksekusi manual owner:** `LiveGeminiTransport` (`GEMINI_API_KEY`), Hermes Telegram DM `/xyn status` (`TELEGRAM_BOT_TOKEN`), Codex API live eval (`OPENAI_API_KEY`), dan Antigravity IDE GUI E2E.

## Contoh pemanggilan

```text
xyn Trace the worker retry path
xyn @kanade Trace the worker retry path
xyn review
```

Untuk pencatatan governance dari root proyek:

```powershell
python -m xyn gate route --tier TIER_1_PATCH --task "Fix worker retry"
python -m xyn gate log-evidence --run RUN_ID --cmd "pytest -q" --exit 0 --summary "Worker retry tests passed"
python -m xyn gate check-verdict --run RUN_ID --verdict verdict.json
```

## Token single-file

Baseline tercatat **7.625 / 8.896 token**. Ekspor Phase F sebelumnya berukuran 23.288 byte, estimasi **6.654 / 7.763 token**. Angka menggunakan pembagian byte UTF-8 dengan 3,5 dan 3,0. Pengukuran ekspor kandidat competency menunggu gate akhir. [C-build](../audits/C-BUILD.md#stance-card-dan-budget) · [Phase F](../audits/PHASE-F.md)

## Pemeriksaan owner sebelum rilis

1. Simpan dan tinjau ekspor serta log gate final.
2. Tetapkan checker Reika dan izin jaringan untuk lima tool yang masih `net:none`.
3. Lengkapi intake Stage 0, sertifikat Stage 2, token INFRA_ROLLBACK_READY dan PERF_A11Y_PASS pada Stage 3, serta keputusan admission Stage 4.
4. Uji Hermes dari DM Telegram owner dengan /xyn status dan uji dispatch dari Agent Mode Antigravity IDE bila menjadi target. Verifikasi perilaku watchdog pada host yang dipakai.
5. Berikan keputusan Handler eksplisit hanya setelah paket bukti siap. `PASS-to-Handler` sendiri tidak mengotorisasi rilis.
