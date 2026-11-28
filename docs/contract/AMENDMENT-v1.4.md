# Amandemen v1.4 — C-build

LANJUT C-BUILD. Status: PARTIAL, W0 BLOCKED. Belum ada gate C-cli.
Amandemen v1.4 menang atas v1.3 kalau bentrok.

## 1. Tes Antigravity

- DILARANG install agy atau binary/tool apa pun di WSL.
- Baca kedua tes. Putuskan dengan bukti: (i) cuma butuh executable bernama agy -> pakai fake executable seperti pola test bridge; (ii) live probe -> skipUnless(shutil.which("agy")) dengan reason jelas.
- Hasil di mesin tanpa agy = skip dengan alasan, bukan fail. Status keduanya di Linux: NOT_VERIFIED. Tunjukkan diff, commit terpisah: `test: skip antigravity tests when agy missing`.

## 2. Selisih jumlah tes (269 vs 280)

- Di commit/tree yang SAMA, jalankan `pytest --collect-only -q` di Windows dan di WSL, simpan nodeid, diff.
- Laporin nodeid yang hilang di WSL + sebabnya (Observed). Dugaan "11 tes baru Phase B" = Inference; jangan klaim sebelum diff.

## 3. Satu objek verifikasi

- Semua gate (Windows dan WSL) dijalankan di commit atau tree bersih yang sama. Laporin `git status --short` dan `git diff --stat` terhadap 81fc331.
- Jalankan full pytest di Windows pada objek yang sama, angka asli. Perubahan working tree yang belum di-commit: daftarkan, jangan di-commit dulu (lihat item 5).

## 4. Capability vs D-3

- Fuyuka net:docs_only vs D-3 net:none. Kutip baris bible (Module 9 / evidence tools) yang jadi sumbernya. Ada sumber -> docs_only menang (D-3 net:none cuma default, bukan keputusan owner); catat sebagai deviasi di RUNTIME-DECISIONS.md. Tidak ada sumber -> kembali net:none.
- Tampilkan tabel selisih capability vs D-3 untuk semua 21 persona.

## 5. Satu asisten per spesialis

Arahan owner, dikutip persis:

> Noo, semua boleh spawn asisten mereka 1, kalau ritsuka bebas

Perubahan terkait sudah ada di working tree. Dampak yang perlu keputusan:

- `spawn_subagent`: D-3 mengizinkan spawn hanya untuk XYN-01. Satu asisten per spesialis memerlukan perubahan eksplisit pada batas itu.
- Dispatch: kewenangan “ritsuka bebas” bertemu batas maksimum satu lead dan dua support per grup. Memakai asisten pada lapis kedua bertemu batas depth 2 dan perlu mempertahankan jalur review independen tanpa lapis tambahan jika depth tetap.
- Governance: maker dan checker tetap berbeda. Belum ditentukan siapa checker asisten atau bagaimana artefak yang ditulis asisten diatribusikan kepada maker untuk pemeriksaan.
- Skema `runtime.json`: perlu keputusan apakah kapasitas satu asisten dinyatakan lewat capability tambahan atau batas terstruktur. Konsumen schema dan adapter perlu meneruskannya secara konsisten.

Kalau bentrok: jadikan pertanyaan owner, jangan diputusin. Jangan commit perubahan ini sampai owner setuju.

## 6. Stance card dan budget

- Kartu terpanjang 257–299 token (target ~200). Trim lewat generator: potong prosa, BUKAN rule. Laporin sebelum/sesudah per kartu dan total single-file (/3.5 dan /3.0; sekarang 7.571 / 8.833). Tidak bisa tanpa buang rule -> Proposal.
- Ukur ulang kalau item 5 disetujui.

## 7. Pytest di WSL

- Jelasin asalnya (path, versi, cara masuk, siapa yang izinin).
- Cleanup harus mencakup semua di luar $WORK (cache pip, venv, ~/.local) dengan bukti. Tanpa bukti cleanup: STOP.
- Jangan install apa pun lagi tanpa izin eksplisit owner.

## 8. Aturan

- "Konfirmasi independen" oleh persona yang sama bukan verifikasi independen: tulis Observed + path log.
- W0 harus lulus sebelum build berikutnya; jangan balik urutan.
- W0 lulus bila: hasil WSL = Windows kecuali 2 tes agy (NOT_VERIFIED), dan selisih nodeid = 0 atau terjelaskan.
- Gate gagal 2x = stop.

## 9. Tutup

Commit, laporan penutup C-build (status per langkah, Unknown), lalu `Waiting for: GO phase=C-cli`.
