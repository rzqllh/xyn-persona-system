# Amandemen v1.5 — C-cli bersyarat

GO phase=C-cli — BERSYARAT (P0 harus lulus dulu)

Kontrak v1 + Addendum v1.1 + Amandemen v1.2/v1.3/v1.4 tetap berlaku
(termasuk aturan terminal, WSL + cleanup, dan proses lama: cek
IN_PROGRESS/STALLED/ERROR dengan bukti, kill hanya by PID sendiri).
Amandemen v1.5 (ini) menang kalau bentrok. Tulis ke
docs/contract/AMENDMENT-v1.5.md sebagai commit pertama.

## P0. Rekonsiliasi jumlah tes (gate, sebelum apa pun)

Angka dari laporan: baseline P6 = 270 (269 pass + 1 skip),
Phase B = 281 (280 + 1 skip, 11 tes baru), sekarang 269 collected.
Selisih 12 belum dijelaskan. "Asal 280 tidak diketahui" tidak
diterima.

1. Tanpa menyentuh working tree (git archive ke temp dir), jalankan
   `pytest --collect-only -q` di 78091d0, 1c6b9ce, dan fac4c5f.
   Diff nodeid antar commit.
2. Tiap nodeid hilang/rename: commit penyebab, alasan, ada
   penggantinya atau tidak. Daftarkan juga tes yang DIUBAH (bukan
   cuma dihapus): git diff --stat, ringkas per file, dan apakah
   assertion dilonggarkan (termasuk fix fixture bridge Windows).
3. Penghapusan/pelonggaran tanpa dasar tertulis di amandemen owner:
   STOP dan jadikan pertanyaan owner. Jangan restore atau biarkan
   diam-diam.
4. Jelaskan 491 -> 487 adapter dengan bukti (dugaan: draft asisten
   di working tree vs fac4c5f bersih; jangan asumsi).
5. Kalau belum ada di C-BUILD.md: jawab v1.3 §B (apakah 3-Output
   contract = handoff ke Ritsuka; `@name` vs satu pintu) dan
   Proposal watchdog Ritsuka.

## P1. Amankan draft "satu asisten"

Draft di working tree belum disetujui owner. Simpan tanpa membuang:
commit di branch lokal `wip/assistant-draft` (add path eksplisit,
bukan add -A; tanpa push), lalu kembali ke portable/v3 dengan
working tree bersih. Draft TIDAK masuk commit C-cli. Dilarang
stash/reset/clean yang bisa menghilangkan draft. Laporin SHA dan
daftar file. Keputusan (a)/(b) ada di owner; C-cli tidak bergantung.

## P2. C3 + C4: CLI

Stdlib-only. `python -m xyn` dan xyn.py tipis. HANYA 4 perintah:

```text
install --target <t> [--scope project|user] [--dry-run]
doctor | uninstall --target <t> | list
```

Ini perintah manajemen, bukan runner LLM (Addendum #3).
`xyn gate ...` itu Phase E: jangan dibuat sekarang.

- Idempotent: install dua kali = tidak ada perubahan (hash sama).
- Marker `xyn-managed` menyesuaikan jenis file. Kalau komentar
  merusak format (JSON, frontmatter di baris pertama), pakai key
  frontmatter atau ledger-only. Test: file hasil install tetap
  valid (frontmatter/JSON bisa di-parse).
- File preexisting tanpa marker: TOLAK kecuali --force. --force:
  backup ke .xyn-backup/<timestamp> dulu.
- Pointer file (CLAUDE.md, GEMINI.md, AGENTS.md) sering sudah
  dimiliki user: pakai managed block (marker start/end), uninstall
  hanya hapus block itu. Test: konten asli byte-for-byte sama
  setelah install lalu uninstall. (Tafsiran C3; kalau menurutmu
  bentrok, jadikan pertanyaan.)
- .xyn/installed.json: path + sha256 per file. uninstall hanya
  hapus file tercatat yang hash-nya masih sama; yang sudah diedit
  user jangan dihapus, laporin.
- doctor: yang terpasang, integritas (hash), Layer 1 skill
  eksternal di .agents/skills, .claude/skills, .codex/skills
  (project dan user). Skill tidak ada = pakai Layer 2, BUKAN error.
  Capability ENFORCED/ADVISORY/UNSUPPORTED dibaca dari
  CAPABILITIES.md. Exit non-zero hanya untuk masalah integritas.
- Hermes: wajib --dest eksplisit. JANGAN auto-detect
  %LOCALAPPDATA%\hermes. JANGAN instal ke Hermes live.
- Windows/macOS/Linux: pathlib, tanpa shell-out.
- Dist prebuilt: CLI mencari dist/ relatif lokasinya sendiri atau
  --dist <path>. Salin folder manual = file yang sama dengan hasil
  install (tanpa Python).
- .ps1 lama: git mv ke integrations/hermes/legacy/ (atau wrapper
  tipis ke CLI). JANGAN dieksekusi (menyentuh Hermes live). Update
  path di test/dokumen yang merujuknya.

## P3. C5: Install matrix

Tiap target P0/P1 (single-file, agents-md, codex, antigravity-cli,
antigravity-ide, hermes, claude-code, gemini-cli): temp dir ->
install -> doctor -> install lagi (idempotent) -> uninstall ->
dir bersih. Tambahan: file preexisting tanpa marker (ditolak),
pointer file preexisting (utuh), --dry-run (nol tulis).

KEAMANAN: --scope user HANYA di sandbox. Set HOME, USERPROFILE,
APPDATA, LOCALAPPDATA, XDG_* ke temp dir. Sebelum/sesudah catat
metadata (daftar + mtime, BUKAN isi) direktori nyata ~/.claude,
~/.codex, ~/.agents, ~/.gemini, dan hermes; harus tidak berubah.

OS yang dites: Windows (Python 3.15.2) dan WSL Ubuntu (3.12.3).
macOS = NOT_VERIFIED. Python 3.10/3.11/3.13 = NOT_VERIFIED kecuali
dijalankan; sintaks 3.10 = cek statis (ast.parse) untuk package xyn.
Dilarang menulis "cross-platform PASS".

File lock Windows (seperti cleanup W0): retry terbatas dengan
backoff, catat jumlah retry dan pemegang lock bila diketahui;
jangan kill proses asing.

Kalau hash dist beda antar OS karena line ending: laporin. Fix
minimal boleh (.gitattributes untuk dist/), jelaskan.

WSL: aturan v1.3 (git archive ke $WORK, tanpa install apa pun,
cleanup dengan bukti). Asal pytest di WSL: rujuk C-BUILD.md kalau
sudah tercatat, kalau belum tulis sekarang. Skrip matrix boleh
pakai unittest.

Gate: matrix dengan output asli per sel. Dua kali gagal: stop.

## P4. Commit dan gate

Commit (hanya file C-cli): `feat: portable targets and cross-platform xyn cli`

Laporan: status per langkah, Unknown, lalu
`Waiting for: GO phase=D`
