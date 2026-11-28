# XYN Personas — Laporan C-build

## Status per langkah

| Langkah | Status | Hasil |
|---|---|---|
| Dokumen Amandemen v1.4 | Observed | Commit pertama lanjutan fase `6b52f89` memuat [Amandemen v1.4](../contract/AMENDMENT-v1.4.md). |
| Tes live Antigravity | Observed / NOT_VERIFIED di Linux | Guard `agy` masuk commit tersendiri `351beef`; status live mengikuti ketersediaan CLI. |
| W0 sebelum build | PASS | Setelah perbedaan fixture bridge diperbaiki, snapshot `45e1166` melewati W0. Kedua host mengumpulkan 269 nodeid yang sama. |
| W0 pada objek akhir | PASS | Snapshot `fac4c5f` menghasilkan 269 node ID identik dan dua skip live `agy` yang diizinkan v1.4. Pytest dan empat pemeriksaan portable/runtime keluar 0. |
| C1 capability vocabulary | PASS | Delapan target memiliki `CAPABILITIES.md` yang dihasilkan generator. |
| C2 build portable | PASS | Delapan target prebuilt pada `dist/<target>/`, termasuk batas konten Hermes-only. |
| Keputusan D-3 dan deviasi Fuyuka | Observed | 21 persona dibandingkan terhadap baseline; hanya satu deviasi. |
| Satu asisten per spesialis | DECISION-REQUEST | Perubahan terkait tersimpan di working tree dan menunggu keputusan atas konflik dispatch serta audit. |
| Sintaks Python 3.10 | STATIC_PASS | `ast.parse(..., feature_version=(3, 10))` untuk `core/` dan `tools/`; runtime kompatibel diuji pada versi Linux di bawah. |
| C-cli | Menunggu gate | Scope laporan ini C1 dan C2. |

## W0 — satu objek Windows dan WSL

**Observed.** Pada percobaan v1.4 pertama (`351beef`), W0 tertahan karena `test_end_to_end_fake_executable_and_json_trace` berjalan di WSL dan bertanda skip khusus Windows. Commit `45e1166` mengadaptasi launch fixture Windows melalui interpreter Python dan mempertahankan subprocess CLI bridge, subprocess palsu, dan pemeriksaan JSON trace. Jalur POSIX tetap menggunakan executable fixture dengan shebang. W0 pada `45e1166` lulus setelah cleanup. Koleksi 269 nodeid di masing-masing host menghasilkan selisih kosong. Log WSL historis pada `81fc331` juga mencatat 269 item. Bukti run historis ada di `C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-w0-40904578c05640039bf5514d125962b5.log`. [Diff guard agy](../../tests/integration/test_antigravity_negative_suite.py) · [Fixture bridge](../../tests/integration/test_bridge_mock.py)

Kedua tes mengirim `--agent ... -p ping` ke `agy` lalu memeriksa return code dan respons `unknown agent`. Itu menguji keputusan CLI sendiri atas ID fiktif dan direct launch spesialis, sehingga keduanya dipertahankan sebagai probe live. Guard aktualnya `unittest.skipUnless(shutil.which("agy"), "live persona identity probes require the Antigravity CLI (agy) on PATH")`. Pada Linux tanpa `agy`, kedua nodeid di bawah tetap dikoleksi dengan verdict **NOT_VERIFIED**.

- `tests/integration/test_antigravity_negative_suite.py::TestNegativePersonaIdentities::test_cli_rejects_nonexistent_agent_identity`
- `tests/integration/test_antigravity_negative_suite.py::TestNegativePersonaIdentities::test_cli_rejects_direct_launch_of_subagent_specialist`

Ringkasan diff `351beef` untuk guard pada kedua probe. Diff lengkap tersimpan sebagai `agy-guard.diff` bersama bukti lokal.

```diff
+import shutil
+import unittest
-class TestNegativePersonaIdentities:
+@unittest.skipUnless(
+    shutil.which("agy"),
+    "live persona identity probes require the Antigravity CLI (agy) on PATH",
+)
+class TestNegativePersonaIdentities(unittest.TestCase):
```

### Hasil asli

| Objek | Windows 3.13.13 | WSL Ubuntu 3.12.3 | Delta node ID |
|---|---|---|---|
| `351beef` (percobaan 1) | 268 passed, 1 skipped, 23 subtests passed | 267 passed, 2 skipped, 23 subtests passed | 0. W0 gagal karena skip bridge hanya di Windows. |
| `45e1166` (percobaan 2) | 269 passed, 23 subtests passed | 267 passed, 2 skipped, 23 subtests passed | 0. W0 lulus sebelum build lanjutan. |
| `fac4c5f` (build akhir) | 269 passed, 23 subtests passed in 30.54s | 267 passed, 2 skipped, 23 subtests passed in 8.76s | 0. Hanya dua verdict `agy` berbeda. |

Pada tiap host, koleksi menjalankan `python -m pytest --collect-only -q -o addopts= -p no:cacheprovider` dan full suite menggunakan `-v -ra` sebagai ganti `--collect-only -q`. Windows memakai `C:/Python313/python.exe` dan `--basetemp` di direktori kerja temporer. Ubuntu memakai `python3`, `PYTHONDONTWRITEBYTECODE=1`, serta `HOME`, `TMPDIR`, dan `PYTHONPATH` temporer. Setiap hasil akhir berisi 269 node ID; daftar yang hilang di WSL dan di Windows sama-sama kosong. Tes trace menjalankan child process dan lulus di dua host. Windows juga menjalankan kedua probe live `agy` dan keduanya lulus.

Di Windows dan Ubuntu, `python tools/generators/compile_runtime.py --check`, `python tools/generators/build_adapters.py --check`, `python tools/validators/verify_runtime.py`, dan `python tools/validators/verify_portable.py` masing-masing keluar 0. Check menghasilkan 45 artefak runtime dan 487 adapter dari delapan target, keduanya 0 drift; validasi runtime mencakup 24 entri. Ubuntu mencatat 0 CRLF pada 252 file dist di arsip, dan `ast.parse(..., feature_version=(3, 10))` lulus untuk 52 file di `core/` dan `tools/`. Ubuntu 3.12.3 sudah menjadi run dalam matrix kontrak sejak W0 sebelumnya yang memakai fallback `unittest`. `45e1166` menjadi full suite pertama yang lulus di dalam matrix ini pada sepasang host.

### Koreksi metrik W0 berdasarkan P0b

**Observed.** P0b menjalankan koleksi dan suite penuh di Windows Python 3.15.2 dengan pytest 9.2.0 pada tiga arsip commit. Kolom Collect menghitung node ID tes utama. Total JUnit memakai atribut `tests` pada elemen `testsuite`, yang mencakup subtes dan skip. XML pada ketiga run memuat satu elemen `testcase` per tes utama. [Amandemen v1.6](../contract/AMENDMENT-v1.6.md) · [Metrik dan parent JUnit P0b](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-ccli-p0b-evidence-f6ef9e43ad294df3afc75eaf138cf7ee/corrected/metrics.json>)

| Commit | Collect | Total JUnit | Subtes | Skip |
|---|---:|---:|---:|---:|
| `78091d0` | 247 | 270 | 23 | 1 |
| `1c6b9ce` | 258 | 281 | 23 | 1 |
| `fac4c5f` | 269 | 292 | 23 | 0 |

Baseline P6 mencatat 246 tes utama lulus, 23 subtes lulus, dan satu skip, dengan total 270. Angka 280 dari Phase B terdiri dari 257 tes utama lulus dan 23 subtes lulus. Satu skip membawa totalnya ke 281. W0 pada `fac4c5f` mencatat 292 hasil pada masing-masing host. Windows 3.13.13 mencatat 269 tes utama lulus dan 23 subtes lulus. WSL Ubuntu 3.12.3 mencatat 267 tes utama lulus, dua skip probe `agy`, dan 23 subtes lulus. Koleksi pada kedua host berisi 269 node ID. [Log W0 Windows](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-w0-v14-fac4c5f-evidence/windows-full.log>) · [Log W0 WSL](<C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-w0-v14-fac4c5f-evidence/wsl.log>)

Empat parent JUnit yang sama menghasilkan seluruh 23 subtes pada setiap commit.

| Parent JUnit | Subtes |
|---|---:|
| `tests.contract.test_controller_launch_contract.ControllerLaunchContract::test_specialist_and_reviewers_continue_using_real_profiles` | 3 |
| `tests.integration.test_bridge_mock.TestBridge::test_routing_rejects_unknown_controller_and_duplicate` | 6 |
| `tests.integration.test_gateway_plugin.PluginTests::test_denies_unauthorized_and_group_without_inference` | 5 |
| `tests.integration.test_ux_and_recovery.TestQARecovery::test_verdict_parses_markdown_without_guessing_from_prose` | 9 |

### Asal pytest dan cleanup

Owner menjawab “Boleh” pada 28 November 2026 setelah diminta izin memakai pytest di direktori sementara WSL. Runner yang dipakai adalah salinan offline modul Python dari `C:/Users/Hafizh Rizqullah/AppData/Roaming/Python/Python315/site-packages`, versi pytest `9.2.0`. Runner dikemas di scratch Windows, diekstrak ke `$WORK/runner` di Ubuntu, lalu dimuat lewat `PYTHONPATH`. Interpreter Ubuntu tetap `/usr/bin/python3` versi 3.12.3. `git archive` dari commit yang sama diekstrak ke `$WORK/source`; hanya arsip yang dibaca dari `/mnt/c`. Tidak ada pip, venv, instalasi binary atau tool WSL, maupun unduhan jaringan selama gate ini.

Log Ubuntu tahap suite dan validator masing-masing menunjukkan `CLEAN /tmp/xyn-w0-v14.cUWXWHLq` dan `CLEAN /tmp/xyn-w0-v14.yNjvXS07`. PID tes/validator tercatat telah keluar. Cache `~/.cache/pip`, `~/.venv`, dan `~/venv` tetap tidak ada, dengan metadata direktori `~/.local` identik sebelum dan sesudah. Cleanup scratch Windows sempat melaporkan `source is being used by another process`. Setelah proses selesai, penghapusan ulang pada path scratch yang sama menghasilkan `WINDOWS_CLEAN=True`; scratch validator juga bersih. Proses gate ditulis ke log dengan PID persis. Tidak ada diagnosis `STALLED` atau kill, sehingga threshold stall belum divalidasi. Untuk gate panjang berikutnya, usulan awal dua pemeriksaan berjarak 30 detik dengan pemeriksaan exit, kemajuan log, dan CPU/I/O bila tersedia, menunggu persetujuan owner.

**Bukti lokal.** Folder `C:/Users/Hafizh Rizqullah/AppData/Local/Temp/xyn-w0-v14-fac4c5f-evidence` berisi `windows-full.log`, `wsl.log`, `windows-nodeids.txt`, `wsl-nodeids.txt`, `nodeids.diff` (0 byte), `comparison.txt`, `orchestrator.log`, `orchestrator.stderr.log`, `wsl-w0bc.log`, `bc-orchestrator.log`, serta `windows-cleanup-recovery.log`. Bukti percobaan sebelum build berada di folder sejajar `xyn-w0-v14-351beef-evidence` dan `xyn-w0-v14-45e1166-evidence`.

### Objek yang diuji dan perubahan lokal

Objek verifikasi akhir `fac4c5f7f126b53222355c19df5ac3ad6d2671b6` diekspor dengan `git archive`; suite dan validator di dua host mencatat SHA-256 `40a9b9139fee5af2422e298d38bdd1b44a6618e726e9225d0e0d290cff698aab`. Snapshot hanya berisi file ter-commit. `git status --short` pada repo kerja dicatat sebelum dan sesudah. Selisih suite hanya baris `?? docs/audits/C-BUILD.md`, yakni draf laporan yang dibuat selama suite berjalan. Status selama validator identik. Bukti utuh disimpan sebagai `git-status-before.txt`, `git-status-after.txt` dan `worktree-status-delta.txt`.

```text
git diff --stat 81fc331 fac4c5f
 dist/gemini-cli/XYN.md                             | 80 +++++++++++-----------
 dist/single-file/XYN.md                            | 80 +++++++++++-----------
 docs/audits/RUNTIME-DECISIONS.md                   |  9 +++
 docs/contract/AMENDMENT-v1.4.md                    | 62 +++++++++++++++++
 .../integration/test_antigravity_negative_suite.py |  8 ++-
 tests/integration/test_bridge_mock.py              | 32 +++++++--
 tools/generators/build_adapters.py                 |  4 +-
 7 files changed, 188 insertions(+), 87 deletions(-)
```

Urutan commit v1.4 adalah `6b52f89` (amandemen), `351beef` (guard live `agy`), `45e1166` (fixture trace Windows), `1d05908` (deviasi Fuyuka), `fac4c5f` (generator dan dua build stance), lalu commit yang berisi laporan ini. Commit terakhir hanya menambah laporan, sehingga objek suite/validator tetap `fac4c5f`.

Perubahan lokal yang sudah ada disimpan di luar commit fase ini. `git status --short` merangkum 538 path tracked yang dimodifikasi dan 9 entri untracked sebelum draf laporan. Dengan rincian penuh, 9 entri itu mencakup 2.434 file untracked. Perubahan tracked mencakup draft kebijakan spawn, runtime/profil dan adapter, dokumen Bible, serta perubahan generator dan tes yang sudah ada. Entri untracked mencakup adapter skill dan setting host, `package.json`, `bin/`, `tools/npm/`, `tools/generators/vendor_upstream.py`, serta `vendor/`. `git diff --stat 81fc331` pada tracked working tree sebelum commit laporan menunjukkan 540 file, 4.718 insertions, dan 1.495 deletions. Inventaris path lengkap dan kedua diff stat disimpan di `working-tree-inventory.txt` dalam folder bukti lokal. Export WSL tidak membaca perubahan tersebut.

## Capability vocabulary dan deviasi D-3

C1 menggunakan `fs.read`, `fs.write:<glob>`, `shell:<none|test_only|full>`, `net:<none|docs_only|full>` dan `spawn_subagent`. Setiap matriks menampilkan status per persona dan capability dengan alasan. `ENFORCED` membutuhkan mekanisme native yang sudah teramati, `ADVISORY` menyatakan batas yang mengandalkan instruksi, dan `UNSUPPORTED` menyatakan capability yang host tidak sediakan. Tujuh target menandai kelima capability `ADVISORY`, termasuk single-file. Hermes menandai `spawn_subagent` sebagai `UNSUPPORTED` pada profil Markdown dan empat capability lainnya `ADVISORY`. Matriks tidak mengklaim status `ENFORCED`. [Generator](../../tools/generators/build_adapters.py) · [Single-file capabilities](../../dist/single-file/CAPABILITIES.md)

Baseline D-3 untuk semua persona adalah `fs.read`, `fs.write:<project-root>/**`, `shell:test_only`, dan `net:none`; `XYN-01` juga memiliki `spawn_subagent`. Tabel membandingkan deklarasi 21 `runtime.json` pada snapshot akhir `fac4c5f` dengan baseline tersebut. Deklarasi runtime identik dengan `45e1166`.

| ID | Persona | Capability dihapus dari default | Capability ditambah ke default |
|---|---|---|---|
| XYN-01 | Ritsuka | — | — |
| XYN-02 | Yukari | — | — |
| XYN-03 | Fuyuka | `net:none` | `net:docs_only` |
| XYN-04 | Miori | — | — |
| XYN-05 | Kanade | — | — |
| XYN-06 | Kotone | — | — |
| XYN-07 | Hibiki | — | — |
| XYN-08 | Tamaki | — | — |
| XYN-09 | Kotoha | — | — |
| XYN-10 | Ritsuko | — | — |
| XYN-11 | Tsumugi | — | — |
| XYN-12 | Mayu | — | — |
| XYN-13 | Rinne | — | — |
| XYN-14 | Reika | — | — |
| XYN-15 | Sae | — | — |
| XYN-16 | Kaname | — | — |
| XYN-17 | Fumika | — | — |
| XYN-18 | Yuzuki | — | — |
| XYN-19 | Kiyora | — | — |
| XYN-20 | Ayumi | — | — |
| XYN-21 | Suzune | — | — |

Modul 9 Bible Fuyuka mencantumkan baris berikut di *Evidence Tools & Fallback Handling*.

> *Evidence Tools:* curl, web search API, RFC/Doc reader. Fallback: Ekstraksi kutipan manual dari file dokumentasi lokal.

Amandemen v1.4 §4 mengizinkan `net:docs_only` untuk Fuyuka berdasarkan baris ini. Keputusan dicatat sebagai deviasi dari default. [Fuyuka Module 9](../bible/xyn-03_fuyuka_bible.md#module-9-agent-runtime-governance--upstream-skill-fallback) · [Runtime Decisions](RUNTIME-DECISIONS.md)

## C2 — Ritsuka dan target portable

**Observed.** Ukuran blob Ritsuka pada `45e1166` adalah 5.617 B untuk `persona.runtime.md`, 3.113 B untuk `ritsuka.persona.md`, dan 6.172 B untuk `xyn-orchestrate.contract.md`. Sumber split berjumlah 9.285 B dan hasil penggabungannya pada Antigravity CLI `RUNTIME.md` berukuran 9.286 B setelah generator menambahkan pemisah. Bentuk konsolidasi merupakan keluaran kompilasi Phase B dan masih dibaca generator, antara lain untuk ekstraksi verdict dan Module 4 pada Hermes `STYLE.md`. Bentuk split memisahkan karakter dari kontrak kontrol sehingga generator dapat memasang kontrak di dokumen aturan dan keduanya di instruksi Ritsuka.

| Target | Sumber instruksi Ritsuka |
|---|---|
| `single-file` | Persona split + kontrak + kartu stance spesialis dalam `XYN.md`. |
| `agents-md` | Keduanya di profil Ritsuka; kontrak juga ada pada instruksi root dan governance rule. |
| `codex` | Keduanya di `developer_instructions` pada profil Ritsuka; kontrak juga ada pada `AGENTS.md`. |
| `antigravity-cli` | Keduanya pada profil agent dan `RUNTIME.md` dari skill Ritsuka. |
| `antigravity-ide` | Kontrak di governance rule; README memuat inventaris persona. |
| `hermes` | Keduanya pada `SOUL.md` ditambah ekstensi Hermes; `STYLE.md` mengekstrak Module 4 dari bentuk konsolidasi, `ROLE.md` dari `runtime.json`. |
| `claude-code` | Keduanya pada agent Ritsuka; `CLAUDE.md` memuat ringkasan jalur masuk dan roster. |
| `gemini-cli` | `GEMINI.md` mengimpor `XYN.md` yang identik dengan single-file. |

**Proposal.** Inventaris konsumen Metadata, Module 4, dan verdict sebelum mempertimbangkan satu sumber untuk Ritsuka; ganti input konsumennya dan buktikan parity keluaran sebelum menghapus bentuk konsolidasi. [Generator](../../tools/generators/build_adapters.py) · [Validator](../../tools/validators/verify_runtime.py)

Hermes-specific routing dan interface tetap dalam distribusi Hermes. Validator memeriksa material Telegram, Quinella, Workspace Access, GitHub Tool Routing, Interfaces, dan Media pada target lain. Hasil scan 317 file di tujuh target dist non-Hermes dan mirror adapter/profil yang tercantum di validator adalah 0 kebocoran. Artefak C2 tersedia di dist; deploy Hermes live berada di luar gate ini. [Validator distribusi](../../tools/validators/verify_portable.py)

### Stance card dan budget

Generator menyisakan satu contoh `Voice` per kartu dan menghapus pengulangan slug dari judul; slug canonical masih ada di roster. Perbandingan 20 kartu menunjukkan teks `Stance`, `First`, `Distrust`, `Forbidden`, dan `Verdicts` identik dengan baseline `45e1166`. Contoh suara lengkap tetap tersedia di sumber. Angka di bawah mengikuti estimasi generator berdasarkan pembagian ukuran byte dengan 3,5 dan 3,0, dibulatkan ke atas. Keduanya adalah estimasi, tanpa hitungan tokenizer host.

| Kartu | Sebelum B | Sebelum /3.5 | Sebelum /3.0 | Sesudah B | Sesudah /3.5 | Sesudah /3.0 |
|---|---:|---:|---:|---:|---:|---:|
| XYN-02 Yukari | 897 | 257 | 299 | 599 | 172 | 200 |
| XYN-03 Fuyuka | 807 | 231 | 269 | 519 | 149 | 173 |
| XYN-04 Miori | 786 | 225 | 262 | 523 | 150 | 175 |
| XYN-05 Kanade | 819 | 234 | 273 | 581 | 166 | 194 |
| XYN-06 Kotone | 785 | 225 | 262 | 528 | 151 | 176 |
| XYN-07 Hibiki | 757 | 217 | 253 | 530 | 152 | 177 |
| XYN-08 Tamaki | 807 | 231 | 269 | 552 | 158 | 184 |
| XYN-09 Kotoha | 754 | 216 | 252 | 530 | 152 | 177 |
| XYN-10 Ritsuko | 773 | 221 | 258 | 558 | 160 | 186 |
| XYN-11 Tsumugi | 726 | 208 | 242 | 503 | 144 | 168 |
| XYN-12 Mayu | 713 | 204 | 238 | 486 | 139 | 162 |
| XYN-13 Rinne | 707 | 202 | 236 | 476 | 136 | 159 |
| XYN-14 Reika | 748 | 214 | 250 | 496 | 142 | 166 |
| XYN-15 Sae | 808 | 231 | 270 | 540 | 155 | 180 |
| XYN-16 Kaname | 787 | 225 | 263 | 556 | 159 | 186 |
| XYN-17 Fumika | 752 | 215 | 251 | 506 | 145 | 169 |
| XYN-18 Yuzuki | 760 | 218 | 254 | 509 | 146 | 170 |
| XYN-19 Kiyora | 752 | 215 | 251 | 503 | 144 | 168 |
| XYN-20 Ayumi | 703 | 201 | 235 | 456 | 131 | 152 |
| XYN-21 Suzune | 817 | 234 | 273 | 571 | 164 | 191 |
| single-file total | 26687 | 7625 | 8896 | 21751 | 6215 | 7251 |

Dokumen berubah dari 26.558 menjadi 21.634 karakter. Baseline committed yang diukur adalah 7.625 / 8.896; angka acuan 7.571 / 8.833 dalam v1.4 dilaporkan untuk working tree sebelumnya, dengan hash sumber yang belum terverifikasi. Hasil akhir 6.215 / 7.251 berada di bawah budget 9.000 dan kartu terbesar mencapai estimasi 172 / 200. Pengukuran diulang saat draft spawn mendapat persetujuan owner.

## Handoff, satu pintu, dan Phase E

**Observed.** Stage 0 memanggil Yukari untuk scope dan acceptance criteria serta Yuzuki untuk cek ADR sebelum dispatch. Stage 4 meminta bukti dan retrospektif Reika. Governance §2.4 dan kontrak Stage 4 menetapkan tiga verdict dari Ritsuka ke owner, `PASS-to-Handler`, `BOUNCE`, dan `DECISION-REQUEST`. Stage 4 menerima bukti dan artifact refs untuk admission. Kedua sumber belum menetapkan format handoff teknis spesialis ke Ritsuka atau langkah penerjemahan ke bahasa natural. [Governance §2.4](../bible/xyn_governance.md) · [Kontrak Stage 0/4](../../personas/01_xyn_ritsuka-orchestrator/xyn-orchestrate.contract.md)

**Proposal.** Pakai verdict dan bukti domain yang telah ditetapkan sebagai isi handoff spesialis, lalu minta Ritsuka menjelaskannya ke owner dengan verdict final yang berlaku. Bentuk handoff diputuskan setelah meninjau kebutuhan Phase D/E. Jalur portable yang dibangun menempatkan Ritsuka sebagai pintu masuk.

Phase E tetap memuat keputusan berikut.

- Rinne dan Yuzuki memiliki `authority_tier: none` serta peran Admission Gate checker yang perlu ditetapkan pada `governance.json` di Phase E. Gate bisa menerbitkan `BOUNCE`. BIBLE-ISSUE-04 (dicatat sebagai `B-ISSUE-04`) tetap `OPEN`.
- Bila Reika bertindak sebagai maker, pasangan Sae dan Kaname (`["XYN-15","XYN-16"]`) berstatus `PROVISIONAL`. Keputusan permanen kembali ke owner di gate E.
- Test E2 ke-7 perlu memastikan checker yang mengubah artefak yang sedang diperiksa menjadi maker untuk artefak tersebut. Chain membatalkan verdict-nya dan memilih checker lain. Implementasinya masuk governance runtime Phase E.
- D-2 mempertahankan `model_tier: UNSPECIFIED` untuk XYN-01/03/04. D-4 memakai Bible untuk skill Fuyuka dan meletakkan Export Docx/PDF Fumika di `on_demand`. [Catatan divergensi Bible](BIBLE-ISSUES.md)

**Proposal Phase D/E — triage run dengan stdlib.** Simpan status child, ID dispatch yang pasti, waktu mulai/cek terakhir, perubahan output atau heartbeat, exit code, serta CPU/I/O bila host menyediakannya di ledger `core/`. Ekspos ringkasan lewat `xyn status`. Kemajuan yang terlihat menghasilkan `IN_PROGRESS`; exit non-zero atau trace error menghasilkan `ERROR`; dua cek yang berjeda tanpa progres dapat menghasilkan `STALLED` sesuai threshold yang dilaporkan. Tindak hanya child tepat bila `STALLED` terbukti atau owner menyuruh stop. Ledger merekam pembatalan, alasan, bukti, dan hasil cleanup. Threshold per jenis command dan ketersediaan telemetri host dibawa ke gate implementasi.

## Pertanyaan owner

1. **Mode 1 dan `@name`.** Bible README Mode 1 menunjukkan cara mount sebuah Bible langsung sebagai system prompt untuk persona terisolasi. Mode 1 tidak menyebut sintaks `@name`. Jika Mode 1 adalah mode penggunaan langsung oleh owner, rutenya bertemu aturan satu pintu untuk `xyn <task>`, `@name`, review, dan status. Pilih (A, rekomendasi) Mode 1 untuk isolation/test internal dan `@name` sebagai petunjuk routing yang diproses Ritsuka, atau (B) nyatakan Mode 1 sebagai pengecualian akses langsung owner. [Bible Mode 1](../bible/README.md#31-mode-1-menjalankan-persona-tunggal-isolated-specialist)
2. **Nama file slug D3.** `agents-md/.agents/agents/<slug>.md` dan `claude-code/.claude/agents/<slug>.md` memakai nilai `runtime.json.slug` persis, seperti `01_xyn_ritsuka-orchestrator`. Pilih (A, rekomendasi) pertahankan slug canonical lintas target atau (B) setujui migrasi slug nama depan setelah mapping referensi dan kompatibilitas dibahas di D3. Belum ada rename atau alias map.
3. **Satu asisten per spesialis.** Arahan persis owner dikutip di Amandemen v1.4 §5. Working tree memuat draft `spawn_subagent:one`. Draft perlu resolusi atas D-3 (hak spawn saat ini hanya XYN-01), arti kapasitas Ritsuka terhadap batas satu lead dan dua support, kedalaman maksimum 2, identitas checker asisten, dan skema `runtime.json`. Pilih (A, rekomendasi) pertahankan batas lead + dua support/depth 2, hitung asisten dalam batas kerja aktif, beri tiap spesialis satu slot child pada depth 2, audit artefak oleh checker yang didispatch terpisah oleh Ritsuka, dan simpan batas child secara terstruktur; atau (B) ubah batas dispatch dengan amendemen eksplisit dan tetapkan ulang skema serta rantai reviewer sebelum aktivasi. Maker meliputi pihak yang menulis artefak, termasuk asisten. [Amandemen §5](../contract/AMENDMENT-v1.4.md#5-satu-asisten-per-spesialis)
4. **Gate E, Reika sebagai maker.** Pilih (A, rekomendasi untuk dibawa ke E) sepakati Sae dan Kaname setelah validasi independensi, atau (B) pertimbangkan pasangan lain berdasarkan domain artefak. Mapping sekarang tetap `PROVISIONAL` sampai keputusan owner.

Audit independen Reika atas log akhir, matriks capability, dan kesetaraan aturan stance card menghasilkan `PASS_WITH_LIMITATIONS` karena dua probe live Linux dan macOS masih belum terverifikasi. W0 memenuhi kriteria v1.4.

## Unknown

- Kedua probe live Antigravity di Linux tetap `NOT_VERIFIED` tanpa `agy`. macOS `NOT_VERIFIED`. Pemeriksaan sintaks Python 3.10 adalah `STATIC_PASS`; dokumentasi W0 mencatat interpreter yang benar-benar menjalankan suite.
- Keputusan Mode 1, slug D3, batas spawn asisten, dan pasangan permanen reviewer Reika menunggu owner.
- Runtime one-door, triage child, dan deteksi checker-yang-menjadi-maker akan diverifikasi di gate yang mengimplementasikannya.

Waiting for: GO phase=C-cli
