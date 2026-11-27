GO baseline=2

Baseline = C2 (_sandbox\persona-agent-project), branch portable/v3.
Kontrak v1 + Addendum v1.1 tetap berlaku. Amandemen v1.2 di bawah
menang kalau bentrok. Evidence labels, status vocabulary, dan
bahasa laporan (Indonesia gua/lu, kode & commit English) tetap.

=== PRE-FLIGHT (sebelum B1) ===

P1. Branch portable/v3 dari HEAD C2. main jangan disentuh.
    Commit pertama: tulis kontrak v1 + Addendum v1.1 PERSIS seperti
    pesan user Turn 1 ke docs/contract/XYN-PORTABLE-CONTRACT.md,
    plus docs/contract/AMENDMENT-v1.2.md (isi = prompt ini).
    Alasan: executor di fase setelah hard stop tidak punya akses chat.

P2. DILARANG `git add -A` / `git add .`. Snapshot per kelompok,
    satu commit per kelompok, urutan:
    a. core/ + tests/ + tools/ + integrations/ (modified + untracked)
    b. personas/ (168 deleted + 189 untracked skema NN_xyn_*)
       dan adapters/, .agents/, .codex/ (rename skema, satu commit
       per direktori level-1). Tandai WIP; skema NN_xyn_* dan
       xyn-NN-* dua-duanya legacy per D3, jangan diputusin di sini.
    c. apps/ dan XYN_Upgrade_Execution_Pack_v1.0/
    d. docs/ (selain screenshots/ dan EXECUTOR_APPLY_AND_RINNE_QA_v3.md)
    Exclude dari snapshot lewat .git/info/exclude (BUKAN .gitignore):
    .playwright-mcp/, .runs/, docs/screenshots/,
    XYN_Upgrade_Execution_Pack_v1.0/evidence/AGY_*_RAW.txt,
    docs/EXECUTOR_APPLY_AND_RINNE_QA_v3.md.
    File exclude TIDAK dihapus. Laporin daftarnya.

P3. Secret: JANGAN baca isi .playwright-mcp/page-2026-11-12*.yml
    atau tampilin isi secret apa pun di chat. File itu sudah
    ter-exclude. Tulis di laporan: "owner wajib cek manual dan
    rotate kalau itu key asli". Fixture test (4 file) boleh
    di-commit, tapi sebelum commit, pastikan nilainya pola dummy.
    Kalau ragu, exclude dan laporin.

P4. Sebelum commit grup (c) dan (d): bandingkan file untracked C2
    vs file sejenis di C1 (byte diff, path yang beririsan).
    Output: daftar identik / beda / hanya-di-C1 / hanya-di-C2.
    Ini jadi carry-over list final di BASELINE-COMPARISON.md.
    Dari C1 ambil HANYA subagent-personas-bible.zip (+ visual-blueprints
    kalau belum ada di C2). C1 tidak diubah.

P5. BASELINE-COMPARISON.md: salin ke C2 docs/audits/. Boleh edit
    HANYA baris 48 dan 103 (teks lama bertentangan dengan revisi
    fakta), plus koreksi angka: 622 entri status = 1.281 file
    (399 deleted / 44 modified / 838 untracked). Lain-lain jangan.

P6. Re-run pytest di branch setelah snapshot. Catat versi Python
    dan pytest yang dipakai, command, dan output asli. Target
    pembanding: 269 passed / 1 skipped. Skip itu test POSIX
    (test_end_to_end_fake_executable_and_json_trace); jalur POSIX
    status NOT_VERIFIED, jangan dilaporin PASS. Kalau hasil beda
    dari 269/1: STOP, laporin, jangan lanjut.

=== PHASE B (dengan perubahan) ===

B-a. Generator harus gagal keras (exit non-zero) kalau heading
     Module 1-9 di salah satu dari 21 bible tidak sama persis
     set & urutannya. Jangan toleran/nebak.

B-b. Module 9 punya 2-3 baris pointer Visual Bible/Loadout di semua
     persona (hierarki otoritas, mapping CAMPUS_DUTY -> LOADOUT_1,
     dst). Filter di generator. Baris hierarki otoritas boleh
     diemit ulang tanpa kata "Visual Bible":
     xyn_governance.md > Character Bible > External Skills.
     Catat sebagai keputusan di RUNTIME-DECISIONS.md. Bible
     tetap read-only.

B-c. Validator B5 tambah cek: tidak ada token "LOADOUT_",
     "Visual Bible", "Visual DNA", atau heading Module 3/5/6/7/8
     di runtime file apa pun.

B-d. Ukuran: laporin bytes, chars, dan estimasi tokens (bytes/3.5
     DAN bytes/3.0, karena teks campur Indonesia/Inggris). Label
     estimasi. Kalau tokenizer lokal tersedia, boleh dipakai buat
     ngukur di luar repo (bukan dependency). Kalau lewat budget:
     potong prosa, bukan aturan; kalau tetap lewat, laporin sebagai
     Proposal, jangan diam-diam buang rule.

B-e. HARD STOP setelah Phase B:
     `Waiting for: GO phase=C`
     Laporan B harus berisi: 21/21 emitted, tabel ukuran,
     isi RUNTIME-DECISIONS.md (UNSPECIFIED), BIBLE-ISSUES.md.

=== PHASE C (dipecah) ===

C-build = C1 + C2 (capability vocabulary + semua target dist/).
  HARD STOP: `Waiting for: GO phase=C-cli`
C-cli = C3 + C4 + C5 (CLI, installer, install matrix).
  HARD STOP: `Waiting for: GO phase=D`
Install matrix: laporin OS yang beneran dites. OS yang tidak
dites = NOT_VERIFIED. Dilarang nulis "cross-platform PASS"
kecuali dijalanin di OS itu.
Budget single-file (~9K tokens) ketat: kalau stance card bikin
lewat, laporin angkanya, jangan potong rule diam-diam.

=== ATURAN TAMBAHAN ===

- Dua kali gate gagal: stop dan laporin (kontrak §1c).
- Kalau ketemu keputusan yang bukan wewenang executor (misalnya
  bible bentrok sama governance, atau skema nama), jangan putusin
  sendiri. Tulis sebagai pertanyaan di laporan dengan 2-3 opsi
  dan rekomendasi.
- Tutup tiap laporan dengan: status per langkah (DONE/PARTIAL/
  NOT_DONE), daftar Unknown, dan baris Waiting for.

Mulai dari P1. Berhenti sesuai gate.
