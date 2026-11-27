# Fusion resolution — v2.1 → v3.0 (historical) + owner-approved 2026-11-10

> **CURRENT OWNER-APPROVED FUSIONS: 2026-11-10.** See `OWNER_APPROVED_FUSIONS_2026-11-10.md`. The v3.0 SOURCE_V2 alignment recorded below is **historical**, superseded for active fusion choice, and source TOMLs are not modified.

**Keputusan historis v3.0:** empat trio yang berbeda antara baseline v2.1 dan TOML SOUL/STYLE/ROLE v2 **diselaraskan ke TOML v2**. Dasar: owner menyetujui seluruh perbaikan v3 (“Buat semua fixnya”, 2026-11-05) setelah rekomendasi ini diajukan. Owner dapat membalikkannya; kalau dibalik, TOML runtime di repo juga harus diubah (paket ini tidak menyentuh TOML).

| Persona | Trio v2.1 (baseline) | Trio v3.0 (= SOURCE_V2) | Slot yang berubah |
|---|---|---|---|
| Kanade Xyn (`xyn-05-be`) | Cardinal × Raphael × Violet Evergarden | Cardinal × Raphael × Rei Ayanami | slot 3: Violet Evergarden → Rei Ayanami |
| Tamaki Xyn (`xyn-08-db`) | Cardinal × Shion Karanomori × Yuki Nagato | Mitsuru Kirijo × Shion Karanomori × Yuki Nagato | slot 1: Cardinal → Mitsuru Kirijo |
| Tsumugi Xyn (`xyn-11-int`) | Vivy × Bishamon × C.C. | Makoto Niijima × Bishamon × Yui Yuigahama | slot 1: Vivy → Makoto Niijima; slot 3: C.C. → Yui Yuigahama |
| Reika Xyn (`xyn-14-aud`) | Olivier Armstrong × Kyoko Kirigiri × Ryougi Shiki | Olivier Armstrong × Kyoko Kirigiri × Riza Hawkeye | slot 3: Ryougi Shiki → Riza Hawkeye |

## Alasan mengikuti SOURCE_V2
1. TOML adalah perilaku yang benar-benar dijalankan agent; bible yang berbeda dari TOML menggambarkan persona yang tidak ada.
2. Menghapus **5 referensi ganda** dari v2.1 (Cardinal, Violet Evergarden, C.C., Vivy, Ryougi Shiki): kini **63 slot = 63 karakter unik**, tiap referensi dipakai tepat satu persona.
3. Konflik hanya ada pada 4 persona; 17 persona lain sudah identik dengan TOML (nama alias dinormalkan).

## Konsekuensi yang masih terbuka
- 5 referensi baru berstatus `NOT_YET_SOURCED` (REF-59 s/d REF-63 di katalog): Rei Ayanami, Mitsuru Kirijo, Makoto Niijima, Yui Yuigahama, Riza Hawkeye. Ringkasan dari pengetahuan model, tanpa URL; perlu riset sumber resmi.
- Beberapa referensi baru berusia sekolah di kanon aslinya. Usia tidak diwarisi: semua persona XYN tetap **adult-coded**, usia/tinggi/berat `UNSPECIFIED`.
- Visual spec 4 persona tersebut tidak bergantung pada trio lama; hanya label fusion yang berubah.

## Normalisasi alias (bukan konflik)
`Victorique` / `Victorique de Blois`, `Olivier Armstrong` / `Olivier Mira Armstrong`, `Sinon` / `Sinon / Shino Asada`, `Yoruichi` / `Yoruichi Shihouin`, `Raphael` / `Ciel/Raphael`.
