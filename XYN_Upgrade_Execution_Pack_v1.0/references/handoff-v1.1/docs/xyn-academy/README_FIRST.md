# XYN Living Academy — Repository Documentation Handoff

**Tanggal:** 2026-11-10  | **Jenis:** DOCUMENTATION ONLY  | **Target:** existing `persona-agent-project`  | **Status:** belum diintegrasikan ke repo.

Ini **bukan salinan folder Windows lokal**. Screenshot user hanya mengonfirmasi lokasi dan struktur tingkat atas (`adapters/`, `core/`, `docs/`, `integrations/`, `personas/`, `tests/`, `tools/`, `AGENTS.md`); tidak memberikan akses ke isi direktori. Paket berisi **snapshot Character Bible v4.1** yang tersedia dari lampiran percakapan dan spesifikasi/riset baru untuk Living Academy.

## Apa yang ada di dalamnya

- `source-v4.1/`: 134-berkas v4.1 source snapshot yang **dianotasi melalui dokumen v1.1** (hasilnya kini mencakup README peringatan tambahan), compared per file against the provided v4.1 source ZIP (`evidence/SOURCE_ZIP_FILE_COMPARISON.csv`); **v1.1 documentation edits mean the entire snapshot is no longer byte-identical**. Runtime TOML bytes remain unchanged, with comparison evidence. **Jangan otomatis menerapkan `04_Runtime_Proposals`** atau menganggap desain species final.
- `canonical/`: roster fusion 21×3 yang diambil dari catatan keputusan owner (JSON), plus ledger status.
- `design/`: kontrak pemisahan task/social, kehidupan sosial persisten, model emosi dan hubungan, arsitektur world, voiceprint JP→ID, keselamatan data, serta API/provider policy.
- `research/`: kandidat repositori, risiko reuse, dan tautan sumber.
- `planning/`: acceptance tests, tahapan tanpa instalasi, daftar unresolved decisions, dan prompt audit untuk AGY/Codex.
- `MANIFEST_SHA256.txt`: hash dokumen dan snapshot pada ZIP ini.

## Penggunaan di repo

Semua path arsip berada di `docs/xyn-academy/`. **Ekstrak di ROOT repo**, sehingga path hasilnya `<repo>/docs/xyn-academy/`. Jangan ekstrak langsung ke `<repo>/docs/xyn-academy/`, sebab itu akan membuat folder ganda. **Periksa konflik sebelum ekstraksi; belum ada izin write repo.** Jangan menyalin dokumen ke `personas/` atau `core/` sebagai konfigurasi berjalan. Jangan menimpa `AGENTS.md`, `.codex`, `.agents`, dependency manifest, database, kode, deployment, atau `.env`.

Target yang tampak di screenshot: `C:\Users\<USER>\Documents\Code\_sandbox\persona-agent-project`; tanda `<USER>` merupakan placeholder, bukan bagian dari path yang sudah terverifikasi. Alternatifnya, lakukan upload dokumen ke repo melalui proses review/PR. **Belum ada operasi repo oleh pembuat paket.**

## Priority / source of truth

1. Instruksi platform, izin owner terkini, dan kontrak kerja existing.
2. `source-v4.1/01_Character_Bible/Reconciliation/OWNER_APPROVED_FUSIONS_2026-11-10.md` untuk 19 substitusi fusion yang direkam dari konfirmasi owner (kutipan pesan juga tercatat di `canonical/DECISION_STATUS.md`).
3. Status terbatas per aspek dalam `canonical/DECISION_STATUS.md`; status historical/quoted/proposed tidak boleh disamakan.
4. Snapshot lain sebagai dokumentasi historis; petunjuk visual/characterization yang belum diratifikasi tetap `PROPOSED`.

**Jangan menyimpulkan paket ini izin untuk coding, install, perubahan AGENTS.md, konfigurasi auth, migrasi database, atau deployment.**

## v1.1 audit warnings

**VERIFIED:** `canonical/FUSION_DIVERGENCE_LEDGER.md` finds 17/21 historical TOML fusion divergences; neither Source V2 nor Runtime Proposals is ready to load as the new fusion. **BLOCKED:** social owner private chats cannot be sent to free providers until explicit consent. **UNKNOWN:** AGY/Hermes/Codex trustworthy event observation has not been verified.

**VERIFIED evidence:** `evidence/SOURCE_ZIP_FILE_COMPARISON.csv`, `evidence/SOURCE_ZIP_COMPARISON_REPORT.md`, `evidence/VERIFICATION_OUTPUT.txt`, `CHANGELOG_v1.1.md` and `MANIFEST_SHA256.txt` distinguish exact local checks from proposed execution tests.
