# Phase D · Satu pintu XYN

**Kandidat** `f6f94da932c1fdf393a91151c0a783d56b1bbbe2`, tree `7fc2a9f1189a1378b5b1581d7ceac836c40481fc`. Commit fitur `feat: single front door and alias map` ada di `portable/v3`. Gate proyek memakai Windows Python 3.13.13 dan pytest 9.1.1. `git status --short` kosong sebelum dan sesudah gate. Dibandingkan dengan penutupan C-cli `e68423b`, kandidat mengubah 513 file, dengan 4.707 baris ditambahkan dan 2.329 dihapus. [Log gate Windows](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-phase-d-gate-7cd38ac218c4467b9a16899e8b517bce/gate.stdout.log>)

## Status per langkah

| Langkah | Status | Bukti |
| --- | --- | --- |
| D1 · Intake Ritsuka | DONE | Satu pintu di delapan target. Instalasi Antigravity CLI di workspace temporer menemukan hanya Ritsuka sebagai main agent. |
| D2 · Empat trigger | DONE | `xyn <task>`, `xyn @<firstname> <task>`, `xyn review`, dan `xyn status` masuk melalui Ritsuka. Tes core memakai callback host simulasi. C-cli tetap menjadi CLI manajemen. |
| D3 · Handle dan alias | DONE | Semua 21 handle nama depan, ID `XYN-##`, dan alias legacy dari registry diuji dengan pencocokan eksak. File adapter tetap memakai slug runtime. |
| D4 · Tier dan opsi (a) | DONE | Tes membuktikan tier diumumkan sebelum dispatch, override diterapkan, satu asisten memakai satu slot support hingga depth 2, dan asisten yang ikut membuat artefak dikeluarkan dari kandidat checker. |
| D5 · Dokumentasi dan skill | DONE | `USAGE.md` 26 baris, tiga contoh di atas README, satu skill publik `xyn`. Tiga prosedur internal dipindah keluar dari jalur discovery. |
| Probe native Antigravity CLI | NOT_VERIFIED | Instalasi dan discovery lulus. Eksekusi tool subagent terhenti sebelum pemanggilan pertama karena kuota akun. |

`xyn review` membaca perubahan Git terlacak yang staged dan unstaged terhadap `HEAD`, dengan path terlindungi dikecualikan. File untracked berada di luar cakupan review. Temuan tetap bisa diberikan saat identitas pembuat perubahan belum ada. Gate independen saat itu berstatus `NOT_TESTED` dan hasilnya `NEEDS_HUMAN`. `xyn status` menampilkan identitas run, bukti, dan status gate yang tersimpan. [Tes core](../../tests/unit/test_front_door.py) [Panduan penggunaan](../../USAGE.md)

**Observed.** Opsi (a) menetapkan maksimal satu lead dan dua slot support aktif dalam satu wave. Setiap spesialis dapat memakai satu asisten pada depth 2 jika slot support tersedia. Asisten tidak dapat mendelegasikan. Jalur core untuk prompt eksplisit menyerialkan pekerjaan spesialis di workspace bersama. Kontrak adapter meminta serialisasi penulisan yang tumpang tindih atau isolasi workspace. Ritsuka menugaskan checker yang independen dari semua pembuat artefak. [Keputusan runtime](RUNTIME-DECISIONS.md) [Kontrak Ritsuka](../../personas/01_xyn_ritsuka-orchestrator/xyn-orchestrate.contract.md)

User-facing `@name` berlaku sebagai `xyn @<firstname> <task>` dan tetap masuk melalui Ritsuka. Profil spesialis Antigravity CLI hanya terdaftar sebagai subagent. Pemetaan bertingkat dan bukti independen mengikuti kemampuan host. [Registry](../../personas/registry.json) [Kemampuan Antigravity CLI](../../dist/antigravity-cli/CAPABILITIES.md)

## Verifikasi Windows

**Observed.** Koleksi dan run penuh sama-sama mencatat **298 tes**. Semuanya lulus dalam 24,21 detik. JUnit memuat 298 elemen `testcase` dan atribut `tests=349`, dengan `failures=0`, `errors=0`, dan `skipped=0`. Run terfokus mencetak `55 passed, 51 subtests passed`. Selisih 51 berasal dari 23 subtes lama dan 28 subtes matrix instalasi. Kedua generator dan kedua validator keluar 0. Runtime memverifikasi 46 artefak. Adapter memverifikasi 494 file pada delapan target. Pemindaian mencakup 324 file non-Hermes, tanpa kebocoran aturan khusus Hermes atau Visual. Cek AST grammar Python 3.10 lulus untuk 60 file. [Output Windows](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-phase-d-gate-7cd38ac218c4467b9a16899e8b517bce/gate.stdout.log>) [JUnit XML](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-phase-d-gate-7cd38ac218c4467b9a16899e8b517bce/phase-d.junit.xml>) [Run terfokus](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-phase-d-gate-7cd38ac218c4467b9a16899e8b517bce/subtests.stdout.log>)

Gate menjalankan perintah berikut dari root kandidat. [Skrip gate](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-phase-d-gate-7cd38ac218c4467b9a16899e8b517bce/gate.ps1>)

```powershell
py -3.13 tools/generators/compile_runtime.py --check
py -3.13 tools/generators/build_adapters.py --check
py -3.13 tools/validators/verify_runtime.py
py -3.13 tools/validators/verify_portable.py
py -3.13 -m pytest -p no:cacheprovider --collect-only -q
py -3.13 -m pytest -p no:cacheprovider -ra -o 'addopts=' --junitxml $junitPath
```

| Target | C-cli | Phase D |
| --- | ---: | ---: |
| agents-md | 25 | 25 |
| antigravity-cli | 190 | 192 |
| antigravity-ide | 5 | 7 |
| claude-code | 24 | 25 |
| codex | 68 | 69 |
| gemini-cli | 3 | 4 |
| hermes | 170 | 170 |
| single-file | 2 | 2 |
| **Total** | **487** | **494** |

Antigravity CLI memindahkan 126 file wrapper dan referensi ke lokasi privat di bawah skill `xyn`. Kenaikan dua file berasal dari dua salinan entry point di mirror dan prebuilt. Antigravity IDE menambah dua salinan skill `xyn`, Codex dan Gemini masing-masing menambah satu, dan Claude menambah satu file pengaturan. Upgrade Antigravity CLI menghapus wrapper kanonis lama hanya jika tercatat dan hash masih sama. Wrapper lama yang sudah diedit menahan transaksi. Tes upgrade mencakup wrapper Tsumugi serta skill buatan pemilik. [Tes parity](../../tests/contract/test_adapter_parity.py) [Snapshot path](../../tests/contract/fixtures/adapter_paths.json) [Tes matrix instalasi](../../tests/contract/test_ccli_install_matrix.py)

File single-file berukuran 23.288 byte UTF-8, estimasi 6.654 token dengan `/3.5` atau 7.763 dengan `/3.0` dari budget 9.000. Kartu terpanjang dari 20 kartu berukuran 599 byte, estimasi 172 atau 200 token. Split Ritsuka berukuran 11.274 byte, estimasi 3.222 atau 3.758 token. [Single-file prebuilt](../../dist/single-file/XYN.md)

Rinne mengaudit kandidat dan log secara independen dengan verdict `PASS_WITH_LIMITATIONS`. Pada arsip kandidat, penghapusan `dist/antigravity-cli/agents/11_xyn_tsumugi-integrator.md` membuat tes parity gagal dengan exit 1 dan pesan path hilang. Pemulihan byte asli membuat tes lulus dengan exit 0. Salinan temporer dibersihkan dengan bukti `CLEAN`. Limitasi verdict ini adalah pembuktian pelaksanaan native di Antigravity CLI.

## Sesi Antigravity CLI

**Observed.** `agy` 1.5.18 menyelesaikan dua putaran review dalam conversation `c2dd0af9-98cb-46fc-ab41-6ff2158e6d4d`. Putaran pertama memeriksa alias, batas dispatch, tier, dan parity. Putaran kedua menyusun cara membuktikan dispatch native dari trace. Kedua putaran merupakan review desain. [Respons review](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-phase-d-agy-f0ad618c9c564e9199c9ff1af2c4dcc2/stdout.log>) [Respons lanjutan](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-phase-d-agy-f0ad618c9c564e9199c9ff1af2c4dcc2/reply-stdout.log>)

**Observed.** Probe `xyn --tier TIER_1_PATCH @kanade …` memakai agent Ritsuka dari instalasi proyek temporer. `doctor` melaporkan integritas OK sebelum dan sesudah probe. Trace conversation `568fe921-31f9-47e5-ab1c-8c85bb5eadef` memperlihatkan skill `xyn` proyek dibaca dan `invoke_subagent` tersedia, dengan nol pemanggilan `invoke_subagent`. Host juga membaca sejumlah skill dari profil pengguna. `--mode auto` turun ke mode default karena akun tidak mendukungnya. Probe berakhir `ERROR RESOURCE_EXHAUSTED` (HTTP 429, kuota akun) setelah 45,39 detik. Probe ini dijalankan satu kali. Uninstall berhasil dan direktori workspace temporer dibersihkan dengan bukti `CLEAN`. [Discovery](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-phase-d-agy-f0ad618c9c564e9199c9ff1af2c4dcc2/live-discovery.log>) [Trace live](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-phase-d-agy-f0ad618c9c564e9199c9ff1af2c4dcc2/live-stdout.jsonl>) [Stderr](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-phase-d-agy-f0ad618c9c564e9199c9ff1af2c4dcc2/live-stderr.log>) [Cleanup](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-phase-d-agy-f0ad618c9c564e9199c9ff1af2c4dcc2/live-cleanup.log>)

Reviewer AGY memakai PID 32432 dan 7204. Probe native memakai PID 34716. Harness Windows memakai PID 27772 dan diagnostik subtes memakai PID 33528. Sampel probe menunjukkan CPU dan log bertambah saat masih aktif, lalu proses berakhir dengan error dari provider. Harness menyelesaikan semua tahap dan berakhir. Tidak ada pembatalan paksa. [Sampel probe](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-phase-d-agy-f0ad618c9c564e9199c9ff1af2c4dcc2/live-process.log>) [Sampel gate](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-phase-d-gate-7cd38ac218c4467b9a16899e8b517bce/process.log>)

## Unknown

- Dispatch, urutan pengumuman tier, dan asisten depth 2 di sesi Antigravity live berstatus `NOT_VERIFIED` karena probe berakhir sebelum dispatch. Penegakan per host tetap mengikuti `CAPABILITIES.md`.
- Watchdog core teruji dengan callback dan ledger simulasi. Threshold awalnya empat interval tenang dengan jeda 30 detik setelah observasi pertama. Threshold itu usulan untuk integrasi host. Cancel butuh bukti terkini untuk ID yang sama, dan cancel karena stall juga memerlukan bukti bahwa tidak ada child aktif. Wiring cancel host masih `NOT_VERIFIED`. [Watchdog](../../core/orchestration/watchdog.py)
- Phase D berjalan di Windows Python 3.13.13. Eksekusi Phase D di WSL/Linux, macOS, dan Python 3.10–3.12 masih `NOT_VERIFIED`. Hasil AST grammar 3.10 memiliki cakupan statis.
- Mapping checker saat Reika menjadi maker masih `PROVISIONAL` untuk gate E. Draft lokal `wip/assistant-draft` tetap di `a66719e`.

Waiting for: GO phase=E
