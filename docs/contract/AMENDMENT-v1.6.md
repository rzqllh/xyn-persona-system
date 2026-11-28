# Amandemen v1.6 — C-cli

LANJUT C-CLI. Gate P0: PARTIAL (aritmetika cocok, metrik belum konsisten).
Tulis ke docs/contract/AMENDMENT-v1.6.md (commit pertama). v1.6 menang
atas v1.5 kalau bentrok. P1-P4 di v1.5 tetap berlaku.

## P0b. Konsistensi metrik (read-only, sebelum P1)

Penjelasan "270 = 247 + 23 subtes" dan "281 = 258 + 23" belum cukup.
Angka lama itu total run (termasuk subtes). Angka 269 W0 itu hasil
collect. Dua metrik beda tidak boleh dibandingkan langsung.

1. Pakai SATU metode yang sama di tiga commit (78091d0, 1c6b9ce,
   fac4c5f): JUnit XML dari run penuh, hitung (a) node ID collect
   dan (b) total testcase termasuk subtes.
   Tabel: commit | collect | total run | subtes.
2. Total run di fac4c5f: 269 atau sekitar 292? Kalau tidak ada 23
   subtes di fac4c5f, sebutkan tes mana (nama dari JUnit) yang
   menghasilkan 23 subtes di 1c6b9ce dan apa yang terjadi padanya
   (diganti, dihapus, atau berhenti men-generate subtes).
3. Kalau W0 salah label ("lulus 269" yang sebenarnya collect, bukan
   run): koreksi di C-BUILD.md lewat commit koreksi terpisah, jangan
   tulis ulang history.
4. Subtes hilang selain yang dijelaskan Amandemen D-3: STOP dan jadikan
   pertanyaan owner.

## Keputusan owner (v1.6): Opsi A

Tes parity adapter kembali ke cek eksplisit. Dilakukan SETELAH P1
(working tree bersih), commit terpisah SEBELUM commit C-cli:
`test: restore exact per-target adapter parity`.

1. Jumlah adapter literal untuk delapan target (8 angka di test),
   plus snapshot daftar path per target (fixture file).
   Angka dan path diambil dari tree bersih yang lulus --check,
   dengan jumlah total yang sesuai. Perubahan angka di masa depan
   wajib terlihat di diff tes.
2. Kalau 23 subtes tadi ternyata hasil per-adapter di tes parity:
   kembalikan granularitas per-adapter (satu subtes per adapter atau
   setara). Bandingkan jumlah subtes sebelum/sesudah.
3. Mutation check (sekali, dicatat di laporan, tidak di-commit):
   di salinan temp, hapus satu adapter persona dari satu target dan
   jalankan tes parity; harus GAGAL. Kembalikan, harus LULUS.
   Tujuan: bukti tes ini beneran menangkap adapter hilang.
4. Validator lama tetap berjalan sebagai kontrol sekunder; bukan
   pengganti.
5. Perluasan target tetap diizinkan lewat amandemen, tapi jumlah/
   daftar baru harus ditulis di tes, bukan dilonggarkan.

## Pengingat P1

Draft "satu asisten per spesialis" disimpan ke branch lokal
wip/assistant-draft (git add path eksplisit, tanpa push), lalu
kembali ke portable/v3 dengan working tree bersih. Jumlah 487
dipakai sebagai angka tree bersih. Draft itu menambah 4 file
(3 indeks skill upstream + 1 file pengaturan kedalaman subagent
Claude). Keputusan (a)/(b) soal asisten masih milik owner, ditunda
sebelum Phase D.

## Urutan

P0b -> P1 -> test parity (A) -> P2 -> P3 -> P4.
Aturan terminal, WSL + cleanup, proses lama, dan dua kali gagal =
stop tetap berlaku. Tutup laporan dengan status per langkah, Unknown,
lalu `Waiting for: GO phase=D`.
