# C-cli

**Status akhir.** C3, C4 dan C5 selesai. P3 lulus di Windows dan Ubuntu WSL pada percobaan kedua. [Amandemen v1.5](../contract/AMENDMENT-v1.5.md) · [Amandemen v1.6](../contract/AMENDMENT-v1.6.md)

| Langkah | Status | Hasil |
|---|---|---|
| P0b | PASS | Tiga suite penuh mengonfirmasi 23 subtes tetap berjalan. Koreksi W0 ada di `c48c901`. |
| P1 | PASS | Draft tersimpan di cabang lokal `wip/assistant-draft`. |
| Opsi A | PASS | Jumlah dan daftar path independen untuk delapan target, dengan uji penghapusan dan pemulihan. |
| P2 · C3–C4 | PASS | `ca57afc1b6d67443823fde99db66067b411ee1f1`. |
| P3 · C5 | PASS | Percobaan pertama tertahan pada metadata Windows. Percobaan kedua lulus pada kedua host. |
| P4 | DONE | Commit fitur dipromosikan ke `portable/v3` dan bukti gate dicatat. |

## P0b · Metrik tes

**Observed.** Ketiga snapshot diuji dari arsip Git dengan interpreter Windows Python 3.15.2 dan pytest 9.2.0. Koleksi menghitung node ID. Metrik run mengambil atribut JUnit `testsuite/@tests` dan mencakup subtes serta skip. XML berisi satu elemen `testcase` untuk setiap tes induk. Trace pytest merekam subtes secara terpisah. [Metrik JSON](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p0b-evidence-f6ef9e43ad294df3afc75eaf138cf7ee/corrected/metrics.json>) · [Log full suite dan koleksi](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p0b-evidence-f6ef9e43ad294df3afc75eaf138cf7ee/corrected/run.log>)

| Commit | Collect | Total run JUnit | Subtes |
|---|---:|---:|---:|
| P6 `78091d0` | 247 | 270 | 23 |
| Phase B `1c6b9ce` | 258 | 281 | 23 |
| C-build `fac4c5f` | 269 | 292 | 23 |

Empat induk JUnit memakai subtes yang sama pada ketiga commit.

| Kelas dan nama tes | Subtes |
|---|---:|
| `ControllerLaunchContract::test_specialist_and_reviewers_continue_using_real_profiles` | 3 |
| `TestBridge::test_routing_rejects_unknown_controller_and_duplicate` | 6 |
| `PluginTests::test_denies_unauthorized_and_group_without_inference` | 5 |
| `TestQARecovery::test_verdict_parses_markdown_without_guessing_from_prose` | 9 |

Jarak 12 muncul saat total run Phase B (281) dibandingkan dengan koleksi C-build (269). Pada skala koleksi, Phase B dan C-build masing-masing naik 11 dari snapshot sebelumnya. Pada skala run, keduanya juga naik 11. Phase B historis mencatat 257 tes induk lulus, satu skip, dan 23 subtes lulus. Total W0 yang dikoreksi adalah 292 pada tiap host. Windows mencatat 269 tes induk dan 23 subtes lulus. Ubuntu mencatat 267 tes induk lulus, dua skip live `agy` dan 23 subtes lulus. [Koreksi W0 dan daftar induk](C-BUILD.md) · [JUnit Phase B](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p0b-evidence-f6ef9e43ad294df3afc75eaf138cf7ee/corrected/1c6b9ce-full.xml>) · [JUnit C-build](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p0b-evidence-f6ef9e43ad294df3afc75eaf138cf7ee/corrected/fac4c5f-full.xml>)

Diff koleksi menemukan satu nama tes lama yang diganti pada `81fc331` untuk D-3. Tes baru memeriksa spesialis executor dengan batas workspace. Audit P0 mencatat pelonggaran parity di commit yang sama dan mempertahankan inventaris assertion yang berubah per file, termasuk fixture bridge Windows yang mempertahankan pemeriksaan return code, status, dan trace. C-build juga mencatat handoff 3-Output, pertanyaan Mode 1 `@name` dan usulan watchdog Ritsuka. [Inventaris P0 dan diff](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p0-evidence-0e_kwev5/P0-RECONCILIATION.md>) · [Handoff dan pertanyaan owner](C-BUILD.md)

## P1 · Draft asisten

**Observed.** Cabang lokal `wip/assistant-draft` memuat commit `a66719efd0ca0aa92477eed29af85d06c13cb551` dengan 2.972 path yang dipilih eksplisit. Lima binary Impeccable yang semula diabaikan Git disimpan terpisah dengan metadata dan SHA-256. Draft dipisahkan dari kandidat C-cli. [Daftar path](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p1-a-754db152b121/p1-filenames.txt>) · [Preservasi binary](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p1-a-754db152b121/p1-ignored-binary-preservation.json>) · [Log P1](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p1-a-754db152b121/p1.log>)

Tree bersih menghasilkan 487 adapter. Draft menghasilkan 491. Empat tambahan teramati di indeks Antigravity IDE (mirror dan dist), `dist/gemini-cli/XYN-SKILLS.md`, serta `dist/claude-code/.claude/settings.json` yang mengatur kedalaman subagent. [Perbandingan generator dan path](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p0-adapters-evidence-94n5xn6i/adapter-counts.log>)

## Opsi A · Parity adapter

**Observed.** Commit `f582fee` menguji jumlah literal dan snapshot path untuk setiap target. Granularitas cek per path mencetak path yang hilang atau berlebih. Empat induk dari P0b tetap menyumbang 23 subtes. Validator menjaga determinisme sebagai kontrol terpisah. [Tes parity](../../tests/contract/test_adapter_parity.py) · [Hitungan baseline](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p1-a-754db152b121/parity-clean-baseline-counts.log>)

| Target | Artefak generator (dist dan mirror) |
|---|---:|
| single-file | 2 |
| agents-md | 25 |
| codex | 68 |
| antigravity-cli | 190 |
| antigravity-ide | 5 |
| hermes | 170 |
| claude-code | 24 |
| gemini-cli | 3 |

Uji mutasi pada salinan temporer menghapus `dist/codex/agents/02_xyn_yukari-requirements.toml`. Tes keluar 1 dan mencetak path yang hilang. Setelah file dipulihkan, tes keluar 0. [Kegagalan yang diharapkan](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p1-a-754db152b121/mutation-missing-expected-fail.log>) · [Pemulihan](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p1-a-754db152b121/mutation-restored-pass.log>) · [Audit Rinne](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p1-a-754db152b121/rinne-independent-audit.log>)

## P2 · CLI dan distribusi

Kandidat `ca57afc1` menyentuh 183 file C-cli. `python -m xyn` dan `xyn.py` menyediakan `install`, `doctor`, `uninstall`, dan `list` dengan stdlib. Installer menggunakan distribusi prebuilt. File baru mempertahankan byte dari dist dan memakai marker sesuai format atau ledger. Pointer milik user mendapat managed block yang bisa dilepas. Instalasi menolak konflik file biasa, dengan opsi `--force` untuk backup. Doctor memeriksa hash dan melaporkan Layer 1 atau fallback Layer 2 di tiap root. Uninstall mempertahankan file yang hash-nya berubah. Hermes memerlukan `--dest` eksplisit. Empat skrip PowerShell lama dipindah ke `integrations/hermes/legacy/` dan tetap tidak dieksekusi. [Panduan instal dan mapping](../../README.md) · [CLI](../../xyn/__main__.py) · [Log uji Windows](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p3-1795832938958/focused-windows.log>)

**Observed.** Pemeriksaan tambahan Reika pada Windows Python 3.13.13 berhasil mem-parse 65 YAML frontmatter, 42 dokumen JSON dan 22 dokumen TOML. Reika menjalankan pemeriksaan format pada arsip kandidat yang sama. Deskripsi 21 persona Claude memakai scalar berkutip agar titik dua dapat diparse. [Generator](../../tools/generators/build_adapters.py)

## P3 · Matrix instalasi

**ERROR · percobaan pertama.** Kandidat bersih yang sama dipakai pada awal dan akhir. Tahap runtime-build, adapter-build, runtime-verify, portable-verify, legacy-path-contract dan matrix Windows selesai dengan exit 0. AST Python 3.10 lulus untuk lima file. Checkpoint metadata direktori nyata mendeteksi perubahan, sehingga gate berhenti sebelum sesi Ubuntu. Penyebab perubahan metadata belum terverifikasi. Launcher PID 4816 dan matrix PID 22500 sudah berakhir. Direktori kerja Windows dibersihkan. Pemeriksaan proses berjarak 5 detik mendapati log bertambah, dengan CPU tercatat dan I/O tidak tersedia. [Observasi percobaan pertama](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p3-1795832938958/round-1-observations.txt>) · [Output mentah Windows per sel](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p3-1795832938958/combined.log>)

**PASS · percobaan kedua.** Supervisor PID 17488 menunggu 12 detik sebelum melakukan dua snapshot metadata berjarak lima detik dengan hasil sama. Launcher PID 32288 keluar 0. Windows menjalankan `C:/Python315/python.exe` 3.15.2. WSL menjalankan Ubuntu dengan `/usr/bin/python3` 3.12.3. Kedua host menguji commit `ca57afc1b6d67443823fde99db66067b411ee1f1`, tree `623c6e0b790a09d8399c0ce30926563953af6ac8` dan tar yang sama dengan SHA-256 `8a06bc9b9d3f761826b02ffb5180327d86e5baf2263347868521df5d44e0553e`. Seluruh 252 payload prebuilt punya path dan SHA-256 yang sama, dengan nol pasangan CRLF di kedua host. [Supervisor](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p3-1795832938958-round2/supervisor.log>) · [Windows dan perbandingan akhir](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p3-1795832938958-round2/combined.log>) · [Ubuntu](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p3-1795832938958-round2/ubuntu.log>)

| Target | Windows project | Windows user | Ubuntu project | Ubuntu user |
|---|---|---|---|---|
| single-file | PASS | PASS | PASS | PASS |
| agents-md | PASS | PASS | PASS | PASS |
| codex | PASS | PASS | PASS | PASS |
| antigravity-cli | PASS | PASS | PASS | PASS |
| antigravity-ide | PASS | PASS | PASS | PASS |
| hermes | PASS | PASS | PASS | PASS |
| claude-code | PASS | PASS | PASS | PASS |
| gemini-cli | PASS | PASS | PASS | PASS |

Setiap sel mencatat `PASS install/doctor/idempotence/uninstall/dry-run` beserta stdout dan exit code tiap command dalam log host. Untuk Hermes kedua sel memakai `--dest` eksplisit. Tes tambahan meliputi konflik file biasa di delapan target, backup `--force`, empat round-trip pointer (termasuk pointer yang identik dengan payload), retensi file yang diedit, deteksi skill eksternal, fallback Layer 2 dan integritas hash. Windows mencatat `Ran 6 tests in 16.487s`, Ubuntu `Ran 6 tests in 5.445s`. Kedua host juga meluluskan delapan tes kontrak legacy, keempat pemeriksaan generator dan validator, serta mencatat `STATIC_PASS Python 3.10 grammar: 5 files`. Output determinisme mencatat 45 artefak runtime dan 487 adapter. [Output Windows per sel](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p3-1795832938958-round2/combined.log:341>) · [Output Ubuntu per sel](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p3-1795832938958-round2/ubuntu.log:110>)

Semua aksi instalasi terjadi dengan home, app-data dan variabel XDG diarahkan ke sandbox. Kedua snapshot metadata nyata hanya memakai nama dan mtime dan mencatat `PROTECTED_METADATA UNCHANGED`. Audit Reika membandingkan tujuh root dan 5.265 entri di Windows, serta sepuluh root dan 14 entri di Ubuntu. Ubuntu menjalankan arsip dari `/tmp/xyn-ccli-work-KtwTcBig`, menghapusnya dan mencatat `CLEAN`, `WSL_WORKER_REMAINS none`, serta `PROCESSES_REMAINING ... none` per sesi. Matrix dan kontrak legacy memakai `unittest`. Asal salinan offline pytest untuk W0 dicatat di C-build. Windows mencatat `CLEAN` untuk sandbox akhir dengan nol retry lock. `git status --short` kosong sebelum dan sesudah gate, dengan HEAD yang sama. `git diff --stat 81fc331 HEAD` pada kandidat mencatat 192 file, 2.387 insertions dan 125 deletions. [Bukti cleanup Ubuntu](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p3-1795832938958-round2/ubuntu.log:1282>) · [Bukti Windows, status Git, dan diff](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p3-1795832938958-round2/combined.log>) · [Asal pytest W0](C-BUILD.md#asal-pytest-dan-cleanup)

Monitor melakukan polling tiap lima detik. Saat proses masih aktif, ukuran log bertambah. CPU sampel Windows ikut naik, dan WSL melaporkan CPU serta I/O. Satu percobaan ulang dilakukan setelah error metadata pertama dengan kandidat dan cakupan snapshot yang sama. Kedua percobaan selesai tanpa terminasi paksa. Threshold deteksi stall pada runner adalah dua interval lima detik tanpa kemajuan yang teramati. Jalur `STALLED` belum teruji. [Log monitor](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p3-1795832938958-round2/combined.log>)

## P4 · Commit dan gate

Commit fitur `ca57afc` berjudul `feat: portable targets and cross-platform xyn cli`. Verifikasi dilakukan di cabang kandidat lokal lalu commit dipromosikan ke `portable/v3` melalui fast-forward. Laporan ditambahkan pada commit dokumentasi tersendiri. Keputusan asisten tetap diperlukan sebelum eksekusi Phase D.

## Unknown

- macOS dan matrix Python 3.10, 3.11, serta 3.13 masih `NOT_VERIFIED`. Python 3.10 memiliki pemeriksaan sintaks statis. Hasil parsing Reika pada Python 3.13.13 memiliki cakupan tersendiri.
- Dua probe live Antigravity di Linux tetap `NOT_VERIFIED` dari W0. Matrix C5 menguji instalasi artefak target di sandbox.
- Owner perlu menyetujui threshold watchdog sebelum Phase D/E. C-build mengusulkan dua cek dengan jeda 30 detik untuk gate panjang, disertai bukti perubahan log, status, dan CPU/I/O bila tersedia. Polling matrix 5 detik hanya memberi observasi pada run ini. [Usulan watchdog](C-BUILD.md)
- Keputusan asisten (a)/(b) tetap milik owner sebelum Phase D. Opsi (a), rekomendasi, memberi satu slot child pada depth 2 per spesialis dalam batas satu lead dan dua support yang menghitung kerja aktif, dengan checker independen yang ditugaskan oleh Ritsuka. Opsi (b) mengamendemen fanout, skema runtime dan rantai maker-checker sebelum diaktifkan. Ritsuka tetap controller menurut D-3 sampai keputusan berlaku. [Pertanyaan owner](C-BUILD.md#pertanyaan-owner)

Waiting for: GO phase=D
