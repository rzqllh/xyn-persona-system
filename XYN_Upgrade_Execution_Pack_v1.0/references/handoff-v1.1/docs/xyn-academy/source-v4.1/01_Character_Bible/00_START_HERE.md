# XYN Academy — Character Bible v4.1 (owner fusion documentation update, 21/21)

**Basis:** canonical XYN roster & canon-first reference catalog v1.0 + **latest user-supplied `xyn_agents_v2.zip`** (21 native TOML files, SOUL/STYLE/ROLE).  
**Status:** FUSION REFERENCES `OWNER_APPROVED_2026-11-10`; new primary-source verification `PENDING`; visual/species/wardrobe/dorm proposals `PROPOSED`; live runtime unchanged.  
**Dokumentasi fusion diperbarui:** 2026-11-10 (v4.0 visual/source snapshot remains historical).  
**Tidak ada image generation pada paket ini.**

> **CURRENT FUSION CANON — OWNER APPROVED 2026-11-10:** 19 slots across 17 personas changed; 63 slots / 63 unique characters. **Miori retains Touko Aozaki, not Mashiro Shiina.** Full approved mapping: `Reconciliation/OWNER_APPROVED_FUSIONS_2026-11-10.md`. Original SOURCE_V2 and runtime proposal TOMLs are intentionally not modified; they may list historical influences. **Visual/species/outfit/dorm proposals remain proposals**, NOT approved by this fusion-only change. New references are not yet primary-sourced.

## Pengenalan XYN Academy

XYN Academy adalah *Living Multi-Agent Headquarters* yang tumbuh **di dalam** `persona-agent-project`, bukan proyek pengganti. Terdapat **21 original XYN female identities**: Ritsuka Xyn merupakan **satu-satunya controller**, dibantu 20 specialist yang bertanggung jawab pada domain masing-masing. Sistem agentic existing tetap melayani orkestrasi Hermes, Antigravity CLI/IDE, dan Codex; Academy menambah pengalaman karakter dan observability. Dua ranah tetap dipisahkan: `OPERATIONAL` untuk kerja dengan evidence/QA/approval dan `SIMULATION` untuk dorm life, percakapan sosial generatif, serta narrative memory. Interaksi naratif tidak boleh membuat tool call atau menjadi bukti kerja.

### Tiga dormitory (afiliasi, bukan batas izin)

| Dorm | Identitas | Fokus naratif | Status |
|---|---|---|---|
| **Astraea** | Navy `#172B49` / silver `#CAD4E0` | Command, governance, keselarasan misi, pengelolaan tanggung jawab | **7 anggota**; Ritsuka Sovereign **LOCKED** |
| **Hermetica** | Charcoal `#2C2E35` / gold `#C5A06D` | Riset, forensik, teori, pemeriksaan bukti dan QA | **7 anggota**, alokasi individual **PROPOSED** |
| **Valkyrie** | White `#F4F7FB` / cobalt `#3267C2` | Implementation, vanguard, integrasi cepat dan operasi teknis | **7 anggota**, alokasi individual **PROPOSED** |

**Penting:** 20 alokasi individual specialist adalah PROPOSED. Keputusan 7–7–7, tiga nama dorm, warna/fokus dorm, serta afiliasi Ritsuka telah dikunci. Kelekatan ke dorm tidak menentukan skill routing ataupun runtime permission.

## Source precedence (sengaja eksplisit, tidak mengarang)

1. **Nama XYN, ID, accountable domain, keputusan dorm, dan trio fusion OWNER-APPROVED 2026-11-10**: 19 newly approved substitutions supersede conflicting historical v4.0/SOURCE_V2 reference names; v3.0 historical reconciliation preserved.
2. **Sifat operasional, cara respon, skema kepemimpinan, fusion *behavioral calibration* yang tertulis, serta role**: unggahan **`xyn_agents_v2.zip`** paling baru; sumber lengkap disertakan verbatim di `Source_SOUL_STYLE_ROLE_V2/`.
3. **Fakta karakter anime/game sumber**: katalog canon-first publik sebelumnya; tidak menyamar sebagai character bible internal studio. Sumber link lama dipertahankan, **belum diverifikasi ulang**; 19 nama baru dari owner belum memiliki verifikasi sumber primer dan 5 entri v3.0 juga berstatus `NOT_YET_SOURCED` secara historis.
4. **Wajah, tubuh, outfit, aksesori, hobi, relasi, dialog sosial, palet baru**: `PROPOSED_XYN_DESIGN`; jangan jadikan canon locked sebelum ratifikasi owner.
5. **Riwayat saja:** empat konflik v2.1→v3.0 dahulu diselaraskan ke SOURCE_V2, lalu beberapa referensi diganti lagi melalui keputusan owner 2026-11-10. Trio aktif selalu dari `Reconciliation/OWNER_APPROVED_FUSIONS_2026-11-10.md`, bukan rekaman TOML lama.

## Konten dan cara pakai

- `Personas/01...21_*.md`: 21 Character Bible yang sudah direkonsiliasi, keunikan sifat, fusion **per persona**, role, voice, dialog, kehidupan dorm dan relasi.
- `Source_SOUL_STYLE_ROLE_V2/*.toml`: **21 sumber terbaru asli**, utuh, tanpa modifikasi (untuk memastikan seluruh perilaku tetap bisa diperiksa).
- `Reference_Canon/ORIGINAL_CHARACTERS_63_SOURCE_PROFILES.md`: katalog **82 entri historis** (63 lama + 19 baru yang belum terverifikasi primer), dengan **63 referensi aktif**. Nama berkas bertahan untuk kompatibilitas link.
- `Reconciliation/RELATIONSHIP_MATRIX.md` dan `.json`: hubungan sosial dua arah, interaksi lintas dorm, QA gates terpisah.
- `Reconciliation/SHARED_GOVERNANCE.md`: aturan bersama yang tidak perlu ditempel identik ke setiap profil.
- `Reconciliation/FUSION_RESOLUTION.md`: resolusi empat trio (v2.1 → v3.0), alasan, dan 5 referensi baru yang belum bersumber.
- `Reconciliation/TRACEABILITY.json`: pemetaan setiap profil ke TOML, trio, dan visual spec.
- `../02_Visual_Design_Spec/`: 21 visual spec individual, desain pakaian, HEX, dan 63 *planned* outputs **belum digambar**.

**Status klaim:** `SOURCE_V2` = eksplisit pada TOML terlampir; `LOCKED_REFERENCE_CHOICE` = keputusan XYN owner sebelumnya yang identik dengan SOURCE_V2; `OWNER_RESOLVED_SOURCE_V2` = trio lama diganti mengikuti TOML pada v3.0; `NOT_YET_SOURCED` = referensi baru tanpa sumber resmi; `PUBLIC_CANON_SUMMARY_PREVIOUS_RESEARCH` = ringkasan dari katalog lama beserta URL; `PROPOSED` = rancangan baru yang boleh owner ubah; `RUNTIME_NOT_TESTED` = belum diuji pada checkout lokal AGY.

## v4.0 additions
- Persona files now carry archetype/species, attitude, voice profile, and tells (`## 10. Alignment sheet` in the bible, `v4` block in Data JSON).
- New folders at bundle root: `03_Design_Direction/` (contract, diversity matrix, overlaps, reference pool, decisions log) and `04_Runtime_Proposals/` (proposed TOML flavor files, diff report, voice profiles).
- Original TOML files are unchanged. Proposals are for owner review only.

## v4.0 additions
- Persona files now carry archetype/species, attitude, voice profile, and tells (`## 10. Alignment sheet` in the bible, `v4` block in Data JSON).
- New folders at bundle root: `03_Design_Direction/` (contract, diversity matrix, overlaps, reference pool, decisions log) and `04_Runtime_Proposals/` (proposed TOML flavor files, diff report, voice profiles).
- Original TOML files are unchanged. Proposals are for owner review only.

## 2026-11-10 owner fusion update (documentation only)

- **19 replacement choices LOCKED** as references only; 17 personas affected. `Reconciliation/OWNER_APPROVED_FUSIONS_2026-11-10.md` is the authoritative table.
- **Miori:** Kana Arima × Marin Kitagawa × Touko Aozaki; Mashiro Shiina explicitly excluded from replacement.
- **Candidate pool not approved:** Power, Zero Two, Reze, Yuno Gasai, Mashiro Shiina.
- **Original 21 SOURCE_V2 TOMLs and 21 runtime-proposal TOMLs:** unchanged; references within them can be old. This mismatch is intentional and blocks deploying runtime flavor until separately reviewed.
- **Visual design and species:** do not change from this fusion decision alone; new imagery NOT generated.
