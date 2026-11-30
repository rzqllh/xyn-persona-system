# XYN Portable v3 · Current handoff

**Kandidat aktif** berada di branch `portable/v3` pada checkout `persona-agent-project`. Kandidat ini membawa competency lokal untuk 21 persona ke delapan target portable. Matriks mencatat seluruh kit sebagai `INCOMPLETE` untuk evaluasi persona di host. Bukti task mencakup fixture lokal, termasuk enam tangkapan layar Miori. Ledger kandidat ini berada di `build/xyn-release-candidate-20261129-r2/VERIFICATION.txt` relatif terhadap root checkout. Cocokkan Git tree dan SHA-256 arsip sebelum memakai hasilnya. Hasil historis di bawah merujuk pada ekspor yang tercantum di laporan Phase F. [Penerimaan native competency](../audits/native-competency-acceptance.md) · [Indeks bukti Miori](../audits/miori-reference-case/README.md) · [Phase F](../audits/PHASE-F.md)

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
- **E · PARTIAL · PASS_WITH_LIMITATIONS.** Governance core, CLI, bridge, dan tesnya tercakup. `PASS-to-Handler` tetap menghasilkan `release_authorized: false`. Preflight Stage 0, keputusan bisnis Stage 4, dan otorisasi serta eksekusi Handler Stage 5–6 belum dibuktikan live. [Phase E](../audits/PHASE-E.md)
- **F · PARTIAL · PASS_WITH_LIMITATIONS.** Pytest mengumpulkan dan meluluskan 325 tes serta 65 subtes unittest, total 390 hasil tanpa failure/error/skip. Matrix Windows dan Ubuntu WSL masing-masing meluluskan tujuh metode tes pada 16 sel. Rinne menerima handoff dengan batasan yang tercatat. Pemeriksaan statis memverifikasi generator, manifest, governance, persona, portable targets, dan scan publik. [Phase F](../audits/PHASE-F.md)
- **Enterprise release · NOT AUTHORIZED.** Gate produksi tetap tertutup sampai exact candidate menerima seluruh pemeriksaan yang diperlukan, tersedia sertifikat Stage 2 serta token `INFRA_ROLLBACK_READY` dan `PERF_A11Y_PASS`, pemeriksaan operasional yang disyaratkan owner terlaksana, dan Handler mengeluarkan keputusan eksplisit. Status engine `PASS-to-Handler` sendiri tetap bukan otorisasi rilis. Receipt paket kandidat dilacak secara eksternal di `VERIFICATION.txt`, mencakup Git tree, hash arsip, hash manifest, dan hasil gate. [Phase E](../audits/PHASE-E.md) · [Phase F](../audits/PHASE-F.md)

## Bukti dan batas klaim

**Observed · Phase F sebelumnya.** Bukti Git tree, SHA-256 arsip, suite, matrix, dan pemeriksaan statis untuk ekspor sebelumnya tercatat dalam `VERIFICATION.txt`. Angka tersebut berlaku untuk ekspor yang diidentifikasi di laporan Phase F. [Phase F](../audits/PHASE-F.md)

**Observed · AGY pada Phase F sebelumnya.** Dua putaran konsultasi terekam dari AGY CLI 1.5.20 di Windows Terminal. Dispatch spesialis dan penegakan governance live untuk kandidat competency masih berstatus `NOT_VERIFIED`. [Bukti Phase F](../audits/PHASE-F.md)

**Static evidence.** Pemeriksaan file, generator, dan paket tanpa trace sesi host diberi label `STATIC_PASS`, bukan `LIVE_PASS`.

## Keputusan terbuka dan proposal tertunda

- Checker saat Reika menjadi maker masih `PROVISIONAL`; runtime memetakan Sae dan Kaname. Minta owner menetapkan kebijakan checker tetap. [Runtime decisions](../audits/RUNTIME-DECISIONS.md#4-authority_tier--reviewers-mapping-decisions-d-1--d-5)
- Lima tool borderline tetap `net:none` sampai owner memutuskan izin jaringan. [Daftar tool](../audits/RUNTIME-DECISIONS.md#1-owner-decided-capabilities-amendment-v13-d-3)
- Proposal yang belum diadopsi meliputi pemetaan checker Reika ke Sae dan Kaname dengan pemeriksaan independensi per artefak, format handoff spesialis berbasis verdict dan bukti, serta threshold watchdog untuk integrasi host. [Phase E](../audits/PHASE-E.md#keputusan-owner--reika-sebagai-maker) · [C-build](../audits/C-BUILD.md#handoff-satu-pintu-dan-phase-e) · [Phase D](../audits/PHASE-D.md#unknown)
- `PASS-to-Handler` adalah admission, bukan izin rilis. `release_authorized` teramati `false`. [Phase E](../audits/PHASE-E.md)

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
