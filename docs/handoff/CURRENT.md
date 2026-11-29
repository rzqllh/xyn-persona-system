# XYN Portable v3 · Current handoff

**Kandidat:** branch `portable/v3`, checkout `persona-agent-project`. Phase F menguji paket ekspor dan mencatat syarat otorisasi produksi. Lihat [Phase F](../audits/PHASE-F.md).

## Fase dan gate

- **A–C · DONE menurut laporan historis.** Baseline, runtime portable, dan installer dilaporkan selesai. Phase C mencatat matrix installer lintas delapan target.
- **D · PARTIAL.** Jalur satu pintu dan adapter diuji. Dispatch Antigravity CLI live tidak terverifikasi setelah probe terdahulu berakhir karena kuota HTTP 429. [Phase D](../audits/PHASE-D.md)
- **E · PARTIAL · PASS_WITH_LIMITATIONS.** Governance core, CLI, bridge, dan tesnya tercakup. `PASS-to-Handler` tetap menghasilkan `release_authorized: false`. Preflight Stage 0, keputusan bisnis Stage 4, dan otorisasi serta eksekusi Handler Stage 5–6 belum dibuktikan live. [Phase E](../audits/PHASE-E.md)
- **F · PARTIAL · PASS_WITH_LIMITATIONS.** Pytest mengumpulkan dan meluluskan 325 tes serta 65 subtes unittest, total 390 hasil tanpa failure/error/skip. Matrix Windows dan Ubuntu WSL masing-masing meluluskan tujuh metode tes pada 16 sel. Rinne menerima handoff dengan batasan yang tercatat. Pemeriksaan statis memverifikasi generator, manifest, governance, persona, portable targets, dan scan publik. [Phase F](../audits/PHASE-F.md)
- **Enterprise release · NOT AUTHORIZED.** Gate produksi tetap tertutup sampai bukti sertifikat, token rollback dan performa, pemeriksaan owner, serta keputusan eksplisit Handler tersedia.

## Bukti dan batas klaim

**Observed.** Git tree, archive SHA-256, test logs, and static-check logs for the current candidate are recorded together in the external `%TEMP%/xyn-phase-f-evidence-b4318dcddccf443b8d7a7013b09b0168/VERIFICATION.txt`. Pytest collected and passed 325 tests plus 65 unittest subtests, with zero failures/errors/skips and exit 0. Windows and Ubuntu WSL matrices each passed seven test methods across 16 target/scope cells. Static output records a 1,212-file manifest, a public scan of 1,184 files with no credentials detected, 46 runtime artifacts, 494 adapters across eight targets, 21/21 personas, zero governance drift, and 8/8 portable targets verified.

**Observed · AGY.** Windows Terminal ran AGY CLI 1.5.20 with `WT_SESSION=True`. Two read-only prompt turns exited 0 and their transcript is in `agy-dialogue.txt` in the external evidence directory. A separate preliminary inspection attempt timed out with exit 3, as recorded in `agy-consultation.txt`. The successful turns establish consultation only. Native specialist dispatch and governance enforcement remain `NOT_VERIFIED`.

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

Baseline tercatat **7.625 / 8.896 token**. Ekspor final berukuran 23.288 byte, estimasi **6.654 / 7.763 token**. Angka menggunakan pembagian byte UTF-8 dengan 3,5 dan 3,0, bukan hitungan tokenizer. [C-build](../audits/C-BUILD.md#stance-card-dan-budget)

## Pemeriksaan owner sebelum rilis

1. Simpan dan tinjau ekspor serta log gate final.
2. Tetapkan checker Reika dan izin jaringan untuk lima tool yang masih `net:none`.
3. Lengkapi intake Stage 0, sertifikat Stage 2, token INFRA_ROLLBACK_READY dan PERF_A11Y_PASS pada Stage 3, serta keputusan admission Stage 4.
4. Uji Hermes dari DM Telegram owner dengan /xyn status dan uji dispatch dari Agent Mode Antigravity IDE bila menjadi target. Verifikasi perilaku watchdog pada host yang dipakai.
5. Berikan keputusan Handler eksplisit hanya setelah paket bukti siap. `PASS-to-Handler` sendiri tidak mengotorisasi rilis.
