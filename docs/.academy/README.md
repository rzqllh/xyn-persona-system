---
title: XYN Academy — Living Agentic Headquarters
version: 1.1.0-concept-remediation
date: 2026-11-04
language: id-ID
artifact_type: conceptual-blueprint-index
status: DRAFT_FOR_OWNER_REVIEW
implementation: prohibited
owner_approval_for_implementation: required
autonomy: OFF
canonical_roster: LOCKED_21
canonical_dormitories: LOCKED_3_BY_7
individual_dorm_assignments: PROPOSED_NOT_LOCKED
qa_status: REVIEWED_BY_RINNE_PASS_WITH_LIMITATIONS
---

# XYN Academy — Living Agentic Headquarters

**Blueprint konseptual v1.1 (documentation remediation of 12 findings)** · 4 November 2026 · **Design only / no implementation**

> **Topologi yang benar:** `.academy/` adalah **direktori dokumentasi**, bukan Git worktree mandiri. Dalam checkout project, tujuan yang dimaksud adalah `docs/.academy/` pada repository `persona-agent-project`. Paket sumber ini merupakan **salinan artefak offline**; keberadaan, branch, Git status, atau hash di mesin owner tidak dapat diverifikasi dari sini. Gunakan `git worktree list` hanya untuk memeriksa worktree nyata. Jangan membuat worktree baru tanpa keputusan owner.

## 1. Tiga deliverable

| File | Ruang lingkup | Status |
|---|---|---|
| [01-information-architecture.md](01-information-architecture.md) | Product IA, sitemap, navigasi, ontologi, rute konseptual, alur, batas kepercayaan | DRAFT |
| [02-screen-blueprint.md](02-screen-blueprint.md) | Spesifikasi screen-by-screen, layout, konten, aksi, states, responsive, accessibility, acceptance criteria | DRAFT |
| [03-persona-dormitory-roster.md](03-persona-dormitory-roster.md) | Roster kanonis 21 persona, pembagian dorm 7-7-7 **usulan**, kepribadian/identitas ruang, interaksi lintas dorm, QA/governance | DRAFT |

## 2. Input dan kontrak keputusan

### Keputusan yang telah dikunci

- Ritsuka Xyn (`xyn-01-xyn`) adalah **satu-satunya controller**, alias Quinella bukan agent lain.
- 21 persona kanonis: satu controller dan 20 spesialis; persona logis tidak sama dengan proses runtime.
- Tiga dormitory: **Astraea** (navy/silver, Command & Governance), **Hermetica** (charcoal/gold, Forensics & Theory), **Valkyrie** (white/cobalt, Vanguard & High-Velocity Operations).
- Ukuran masing-masing dormitory: **7 persona**; Ritsuka adalah **Astraea Sovereign**, namun mengendalikan seluruh Academy.
- Dormitory adalah afiliasi naratif/organisasional; **tidak membatasi routing** pekerjaan lintas domain.
- Skill/domain task membutuhkan dispatch specialist yang nyata, bila kemampuan/runtime tersedia; fallback harus dilabeli jujur.
- Setiap deliverable specialist, termasuk noncoding, memerlukan **QA Rinne** sebelum dinyatakan terverifikasi. Review spesialis lain tidak menggantikan QA Rinne.
- Audit/read-only bukan izin untuk mengubah kode. Implementasi, deployment, install, perubahan izin, dan tindakan berisiko memerlukan approval owner sesuai ruang lingkup.
- **AUTONOMY OFF** dan semua aksi riil tunduk pada owner approval dan scope.
- Ritsuka melaporkan specialist yang **benar-benar terlibat**, kontribusi, dan verdict QA. Tidak ada klaim fake native dispatch atau hasil kerja palsu.

### Preferensi produk yang disepakati untuk blueprint

- Hybrid **anime academy** + **office simulation** dengan sudut pandang **isometric 2.5D** sebagai arah visual konseptual, bukan keputusan engine.
- **Immersive character simulation with strict real-task separation**. Simulasi boleh naratif/ambient tetapi tidak punya kewenangan eksekusi nyata.
- Antarmuka **web app**, dapat terhubung dengan Hermes Agent, Antigravity CLI/IDE, Codex, dan sistem/tool lain yang benar-benar tersedia. Ketersediaan live **belum diverifikasi**.

### Keputusan yang masih terbuka

1. **Pemetaan nama persona ke dorm**: daftar 7-7-7 di file ketiga berasal dari proposal sebelumnya dan **belum dianggap persetujuan final**. Struktur, nama, dan kuota dorm tetap locked.
2. Detail world geometry, wireframe, visual tokens, animasi, dan engine tidak dikunci oleh dokumen ini.
3. Schema realtime, pemetaan endpoint runtime, penyimpanan, permission enforcement, serta prioritas platform membutuhkan discovery dan approval terpisah.
4. Penanganan `F-01` sampai `F-12` di versi 1.1 adalah **resolusi di tingkat kontrak desain**, belum bukti berfungsinya kontrol keamanan atau antarmuka.
5. Pilihan penempatan Git branch/worktree dan keputusan implementasi tidak disahkan oleh revisi dokumen ini.

## 3. Prinsip mendasar

1. **Operational truth before immersion** — sumber status kerja adalah task/evidence/review yang terverifikasi, bukan avatar atau animasi.
2. **Strict dual-plane** — `OPERATIONAL` dan `SIMULATION` adalah konteks berbeda. Simulasi tidak boleh memanggil tool, mengubah mission, mengirim approval, atau mengklaim progress.
3. **One controller** — semua instruksi kerja dari owner ke specialist dimediasi Ritsuka.
4. **Approval is enforceable** — approval bukan sekadar animasi atau pesan chat; izin harus dibuktikan oleh lapisan eksekusi.
5. **Evidence-first** — setiap klaim aktivitas nyata menampilkan provenance, mode eksekusi, waktu observasi, dan tautan evidence atau keterbatasannya.
6. **No silent identity rewrite** — SOUL/STYLE/ROLE/adapter existing tetap sumber identitas; dialog/pose/ruang di blueprint hanyalah rekomendasi UI.
7. **No overnight autonomous work** — avatar dapat memiliki ambient life saat pengguna melihat layar, tetapi tidak mengisyaratkan pekerjaan di background tanpa proses nyata yang diautentikasi.

## 4. Status produk vs bukti

| Label | Makna | Boleh mengubah sistem? |
|---|---|---|
| `REAL TASK` | Ada mission/job nyata dan sumber observasi terkait | Hanya melalui tool permission + approval |
| `SYSTEM STATUS` | Proyeksi status internal/integrasi, termasuk stale/unverified | Tidak sendiri |
| `QA REVIEW` | Review nyata oleh Rinne dengan verdict/evidence | Tidak otomatis memberi izin implementasi |
| `AWAITING APPROVAL` | Tindakan tertahan keputusan owner | Tidak sebelum izin sah |
| `SIMULATION` | Interaksi naratif/avatar/ambient, tidak terhubung ke eksekusi | **Tidak pernah** |
| `ARCHIVED EVIDENCE` | Rekam bukti pekerjaan yang selesai/dihentikan | Read-only |

**Perbedaan status wajib terlihat lewat teks, ikon, dan konteks, bukan warna saja.**

## 5. Pembacaan dan traceability

- Mulai dari [01-information-architecture.md](01-information-architecture.md) untuk modul, hierarchy dan object relationships.
- Lanjut [02-screen-blueprint.md](02-screen-blueprint.md) untuk spesifikasi layar (`SCR-01` s.d. `SCR-16`) dan acceptance criteria (`AC-SCR-*`).
- Lanjut [03-persona-dormitory-roster.md](03-persona-dormitory-roster.md) untuk profil 21 identitas, ID kanonis, dan daftar usulan dorm.
- ID dokumen stabil dalam paket ini; bukan migration key, database ID, atau API endpoint yang sudah disetujui.

## 6. Non-goals

Tidak ada kode, branch, git worktree asli, commit, deploy, installer, dependency, desain final aset, implementasi agent, automation, atau perubahan repo/arsitektur. Tidak mengubah aturan XYN v2.0. Tidak menyatakan dokumen ini telah diaudit oleh persona Rinne atau benar-benar dijalankan oleh 21 specialist.

## 7. Corrective design coverage (F-01—F-12)

Tabel ini memetakan **12 temuan pada laporan Full Review v2.0** ke kontrak dokumentasi yang direvisi. `DOCUMENTED` berarti ada persyaratan konseptual yang eksplisit, **bukan** bug aplikasi telah diperbaiki atau telah diuji di runtime. Tinjauan oleh persona Rinne **belum dijalankan** atas salinan ini.

| Finding | Penutupan pada tingkat dokumen | Batas bukti |
|---|---|---|
| F-01 | [SCR-12](02-screen-blueprint.md) + IA-10/IA-13: runtime-bound approval protocol, fail-closed | Belum ada runtime enforcement test |
| F-02 | [IA-11](01-information-architecture.md): cancel/abort/timeout/rollback lifecycle | Belum diuji terhadap adapter |
| F-03 | [SCR-06](02-screen-blueprint.md) + IA-03: operasional vs simulation route dan composer | Belum ada UI test |
| F-04 | [SCR-11](02-screen-blueprint.md): Rinne authored deliverable → Reika independent review | Rinne QA sendiri belum dijalankan |
| F-05 | [IA-08](01-information-architecture.md): wave/dispatch role/concurrency | Capability runtime belum diverifikasi |
| F-06 | [SCR-05](02-screen-blueprint.md): mobile QA/approval priority | Belum ada browser/device test |
| F-07 | [SCR-08](02-screen-blueprint.md): fictional chronicle labeling | Belum ada rendering test |
| F-08 | [SCR-14](02-screen-blueprint.md): explicitly on-demand briefing | Belum ada background scheduler/trigger test |
| F-09 | [SCR-15](02-screen-blueprint.md): sanitized diagnostics only | Belum ada pen-test |
| F-10 | [PER-04](03-persona-dormitory-roster.md): third-party influence metadata internal | Belum ada final content/legal review |
| F-11 | [SCR-04](02-screen-blueprint.md): pagination/virtualization requirement | Belum ada perf benchmark |
| F-12 | [IA-05](01-information-architecture.md): distinct operational vs simulation search | Belum ada UI test |

## 8. Review sebelum lanjut

- **GATE-A** — Owner memutuskan apakah mapping spesifik 7-7-7 diterima.
- **GATE-B** — Owner menyetujui IA dan definisi batas real-task/simulation.
- **GATE-C** — Owner menyetujui prioritas halaman, visual directions, dan UX contract.
- **GATE-D** — Bila nanti dibutuhkan implementasi, inspeksi repo dan capability runtime, approval scope, mitigasi risiko, lalu QA independen merupakan pekerjaan terpisah.

**Status sekarang:** 12 temuan telah mendapatkan **perbaikan spesifikasi konseptual dan telah diaudit secara independen oleh Rinne (`xyn-13-test`) dengan verdict `PASS_WITH_LIMITATIONS`**. Dokumen ini bukan proof of implementation, bukan bukti pengujian runtime, dan bukan approval owner. Owner membedakan penerimaan desain dari izin implementasi.
