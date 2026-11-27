GO phase=C-build — AMENDMENT v1.3

Berlaku: kontrak v1 + Addendum v1.1 + Amandemen v1.2 + v1.3 (ini).
v1.3 menang kalau bentrok. Tulis ke docs/contract/AMENDMENT-v1.3.md
di commit pertama fase ini (docs: amendment v1.3).
Evidence labels, status vocabulary, dan bahasa laporan tetap.

=== 0. WORKSPACE GUARD ===
Sebelum tiap fase dan sebelum tiap commit, jalankan:
  git rev-parse --show-toplevel ; git branch --show-current
Harus C2 (_sandbox\persona-agent-project) dan portable/v3. Sesi
bisa saja ter-set ke folder C1 (xyn-persona-system): jangan tulis
apa pun di C1. Kalau toplevel bukan C2: STOP dan laporin.

=== 1. KEPUTUSAN OWNER (jawaban laporan Phase B) ===
D-1 Rinne (XYN-13) & Yuzuki (XYN-18): authority_tier tetap "none".
    Admission Gate masuk governance.json Phase E sebagai gate
    checker (bisa BOUNCE). BIBLE-ISSUE-04 tetap open; bible tidak
    diedit.
D-2 model_tier XYN-01/03/04 tetap UNSPECIFIED. Jangan diubah.
D-3 (REVISI, menang atas D-3 versi Phase B) Semua 21 spesialis =
    executor, bukan reviewer saja:
      fs.read
      fs.write:<project-root>/**   (hanya dalam workspace)
      shell:test_only
      net:none  (kecuali bible Module 9 menyebut tool web/doc
                 untuk persona tertentu, mis. Fuyuka: ikuti bible.
                 Kalau bible diam: tetap none + jadikan pertanyaan
                 owner, jangan ngarang)
      spawn_subagent: hanya XYN-01
    Ini keputusan owner: RUNTIME-DECISIONS.md jadi OWNER-DECIDED.
    Regenerate runtime.json + adapter, update test yang
    mengasumsikan read-only, rerun semua gate, laporin angka asli.
D-4 Konflik skill: Character Bible menang. Fuyuka = research,
    deep-research, research-synthesis. Fumika Export Docx/PDF tetap
    on_demand. xyn_skills_matrix.md tidak diedit; catat divergensi
    di BIBLE-ISSUES.md.
D-5 Reviewer Reika saat Reika jadi maker: governance §5.2 diam.
    Jangan diputusin. Mapping ["XYN-15","XYN-16"] diberi label
    PROVISIONAL di runtime.json dan RUNTIME-DECISIONS.md. Angkat
    lagi sebagai pertanyaan owner di gate Phase E.

=== 2. IZIN TERMINAL & WSL ===
Terminal (PowerShell dan WSL) BOLEH, dalam batas kontrak. Tetap
DILARANG: git push, force-push, git clean, reset --hard, hapus/
timpa kandidat C1/C2 main, menyentuh Hermes live/gateway/.env/
credential/config.yaml, install dependency atau akses jaringan
(pip/apt/npm install), wsl --install/--unregister/--shutdown,
baca ~/.ssh atau token.
WSL: 
1. Jangan kerja di /mnt/c. Export commit HEAD ke temp dir WSL:
     WORK=$(mktemp -d); trap 'rm -rf "$WORK"' EXIT
     git archive HEAD | tar -x -C "$WORK"
   (hanya yang ter-commit; file ter-exclude tidak ikut).
2. PYTHONDONTWRITEBYTECODE=1 dan -p no:cacheprovider. Kalau pytest
   tidak ada di WSL: pakai `python3 -m unittest discover`.
3. Catat: nama distro, `python3 --version`, command, output asli.
4. CLEANUP WAJIB tiap sesi: hapus $WORK, bukti
   `test ! -e "$WORK" && echo CLEAN`, cek tidak ada proses sisa
   dari tes, dan repo Windows tidak berubah gara-gara WSL.
5. Cleanup gagal: STOP, laporin path persisnya; jangan rm di luar
   $WORK.
6. WSL = Linux. macOS tetap NOT_VERIFIED.

=== 3. ATURAN PROSES LAMA / HANG (cek dulu, jangan langsung kill) ===
Jalankan command panjang di background dengan output ke file log
(di luar repo, mis. $env:TEMP\xyn-run-N.log atau $WORK/…) dan
CATAT PID saat launch. Normal: pytest suite ~10 s, generator/
validator < 60 s. Lewat 120 s tanpa selesai -> mulai triage:
1. Sampling tiap 30 s: proses masih hidup? delta CPU time? log
   bertambah (ukuran/mtime)? ada child process aktif? menunggu
   stdin/prompt interaktif?
   Windows: Get-Process -Id <pid>, Get-CimInstance Win32_Process
   (child), Get-Item <log>.
   WSL: ps -o pid,stat,etime,time,cmd -p <pid>, /proc/<pid>/stat
   (utime+stime), ls -l <log>.
2. Klasifikasi (tulis di laporan, Observed):
   - PROGRESSING: CPU atau output naik di antara sampel.
   - STALLED: hidup tapi 4 sampel berturut-turut (2 menit) tanpa
     delta CPU, tanpa output baru, tanpa child aktif.
   - WAITING_INPUT: menunggu stdin/prompt.
   - ERRORED: sudah exit non-zero / traceback.
3. Tindakan:
   - PROGRESSING: JANGAN kill. Tunggu. Batas atas 30 menit per
     command. Lewat batas dan masih PROGRESSING: jangan kill,
     STOP, laporin PID + bukti, status PARTIAL; owner yang putusin.
   - ERRORED: laporin error apa adanya (bukan "hang").
   - STALLED / WAITING_INPUT: boleh dihentikan, urut: sinyal
     halus (Ctrl+C / SIGTERM) -> tunggu 10 s -> kill PID tsb.
     HANYA PID/process tree yang kamu mulai sendiri. DILARANG
     kill berdasar nama proses (taskkill /IM, pkill python):
     itu bisa kena proses lain termasuk Hermes live.
   - Ragu klasifikasinya: lanjut sampling sampai batas atas,
     jangan kill.
4. Command yang di-kill = gate attempt gagal (hitung ke aturan
   "dua kali gagal -> stop"), status BLOCKED, bukan PASS.
   Laporin: PID, sampel, klasifikasi, tindakan.

=== 4. PRE-C (W0, sebelum C1) ===
a. Di WSL: full suite. Ekspektasi 280 tests; test
   test_end_to_end_fake_executable_and_json_trace seharusnya JALAN
   (tidak skip). Gagal: STOP dan laporin, jangan fix dulu.
b. Di WSL: compile_runtime.py --check, build_adapters.py --check,
   verify_runtime.py (cek determinisme di LF). Ada drift
   (mis. line ending): laporin, jangan klaim "0 drift".
c. Cek sintaks 3.10: ast.parse(src, feature_version=(3,10)) untuk
   semua .py di core/ dan tools/. Ini STATIC_PASS, bukan pengganti
   run di 3.10-3.13 (Windows pakai 3.15.2, di luar matrix
   kontrak). Kalau python3 WSL ada di 3.10-3.13, catat: itu run
   pertama yang sesuai kontrak.

=== 5. C-BUILD (C1 + C2 saja) ===
C1. Capability vocabulary (fs.read, fs.write:<glob>,
    shell:<none|test_only|full>, net:<none|docs_only|full>,
    spawn_subagent). Tiap adapter menghasilkan
    dist/<target>/CAPABILITIES.md: per persona per capability ->
    ENFORCED / ADVISORY / UNSUPPORTED + alasan. ENFORCED HANYA
    kalau mekanisme native-nya Observed (config/dokumentasi di
    repo atau diuji). Tidak terbukti: ADVISORY. Single-file =
    semua ADVISORY.
C2. Target: single-file, agents-md, regenerate codex/
    antigravity-cli/antigravity-ide/hermes, claude-code,
    gemini-cli. Dilarang tambah target. Semua dihasilkan generator
    dari runtime files (tanpa hand edit); --check = 0 drift.
    Ship prebuilt dist/<target>/.
    - single-file: pakai split Ritsuka (persona + contract), bukan
      persona.runtime.md. Stance card per spesialis dihasilkan
      generator (<= ~200 token). Laporin total dengan /3.5 dan
      /3.0. Estimasi kasar 6.9-7.3K dari budget 9K; ukur beneran.
      Lewat budget: laporin angka, jangan potong rule diam-diam.
    - Hermes-only (Telegram, Quinella, Workspace Access, GitHub
      routing, Interfaces, Media) tidak boleh muncul di target
      non-hermes. Tambah ke validator.
    - Nama file claude-code/agents-md: pakai field `slug` dari
      runtime.json apa adanya. Kalau bukan first-name slug: jadi
      pertanyaan D3; jangan rename, jangan bikin alias map.
    - Laporan harus jelasin: persona.runtime.md Ritsuka (5.617 B)
      vs split (9.286 B): mana dipakai tiap target, kenapa dua-
      duanya ada. Duplikat -> Proposal.
    - Jangan deploy ke Hermes live.
Commit: feat: portable build targets and capability vocabulary

=== 6. HANDOFF & SATU PINTU (cek dulu, jangan bikin baru) ===
1. Baca governance §2.4 + xyn-orchestrate.contract.md (Stage 0/4).
   Laporin: apakah 3-Output contract sudah = handoff teknis
   spesialis -> Ritsuka, dan Ritsuka menerjemahkannya ke bahasa
   natural untuk owner? Sudah: pakai itu. Belum: tulis sebagai
   Proposal, jangan bikin format baru.
2. Semua trigger (xyn <task>, @name, review, status) lewat Ritsuka.
   Spesialis tidak bicara langsung ke owner. Cek bible README
   Mode 1 apakah `@name` bentrok; kalau bentrok: pertanyaan owner.

=== 7. CATATAN UNTUK PHASE D/E (requirement, jangan dibangun sekarang) ===
i.  E2 test ke-7: checker yang memodifikasi artefak yang sedang
    di-review menjadi maker untuk artefak itu; verdict checker tsb
    invalid dan chain minta checker lain. Maker-checker ditegakkan
    di kode, bukan lewat read-only.
ii. Triage run (konfirmasi owner pending): Ritsuka wajib cek
    errored vs in-progress sebelum menghentikan run spesialis
    (aturan seksi 3, versi runtime). `xyn status` menampilkan
    state run: running / progressing / stalled / errored.

=== 8. GATE & LAPORAN ===
Dua kali gagal: stop dan laporin. Keputusan bukan wewenang
executor: tulis sebagai pertanyaan, 2-3 opsi, plus rekomendasi.
Tutup laporan dengan: status per langkah, Unknown, lalu
`Waiting for: GO phase=C-cli`
