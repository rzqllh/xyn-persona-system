# XYN Mini Dorm and Group Chat — Proposed Experience

**Direction:** mini-dorm terasa seperti **Gather** untuk kedekatan spasial dan pertemuan, **Claw3D/Hermes3D** untuk visualisasi pekerjaan nyata, **AI Town** untuk sosial agent yang menetap. Jangan mengadopsi seluruh sistem sekaligus.

## Navigation

- Academy hub dengan **3 dorms** beridentitas visual lock (Astraea Navy/Silver, Hermetica Charcoal/Gold, Valkyrie White/Cobalt); 7 slot penghuni per dorm, tetapi penempatan 20 persona selain Ritsuka tetap usulan hingga disetujui.
- Shared lounge / group chat; perpustakaan / taman / studio; Mission Room untuk status operational read-only; kamar privat untuk kebiasaan/istirahat.
- Desktop first bisa zoom/pan, avatar presence, bubble dialog, daftar chat, indikator event baru, drawer riwayat dan karakter; mobile responsive nanti.

## What owner can do

- **Observe mode:** karakter bertemu dan berbicara berdasarkan sim state. Owner dapat membaca bahasa Jepang dan adaptasi Indonesia berdampingan atau bergantian.
- **Interact (PROPOSED UI, BLOCKED external inference):** klik karakter → profil/voice/mood **simulasi**, relasi terkini, aktivitas, chat privat atau bergabung dengan group chat. **Chat privat owner tidak boleh dikirim ke API gratis sebelum persetujuan eksplisit provider dan retensi; UI tidak berarti izin berbagi data.**
- **Task handoff:** dari UI, teks dapat diklasifikasi sebagai perintah kerja dan **memerlukan otorisasi** sebelum melewati Task Gateway. Obrolan antarkarakter tidak boleh otomatis dianggap task.
- **History:** baca percakapan dan penyebab mood; cari event lama; lihat aktivitas offline yang benar-benar diproses.

## Spatial simulation

- World engine owns authoritative location/time/activity/scheduler; UI hanya render snapshot + events. Avatar berjalan atau duduk tanpa LLM call.
- Distinct character body shapes require animation rigs/layout collision per anatomy if v4 species ever approved; MVP pakai placeholder silhouette yang tidak menetapkan desain final.
- Keep camera style a decision, not a certainty: 2.5D isometric is low-cost recommendation; genuine 3D adds camera, models, rigging, asset pipeline complexity.
- Proximity initiates *eligibility* for conversation; turn initiation still considers character desire, emotional context, time, and chance of being interrupted.

## Important states

`idle`, `walking`, `socializing`, `reading`, `resting`, `at_event` are **fictional social simulation** states.

**PROPOSED canonical operational status enum (from `design/06_MEMORY_STATE_AND_EVENT_CONTRACT.md`):** `queued`, `running`, `waiting_approval`, `qa_running`, `completed_verified`, `failed`, `blocked`. These states require an evidence-backed authenticated runtime observation. **UNKNOWN:** no live runtime adapter is verified. Render operational data distinctly; social LLM cannot write task status.

## Event examples (illustrative, not executed)

- Hibiki wants Miori to critique an animation; they meet in studio, exchange short JP chat, record response and relationship changes.
- Yukari's sharp critique embarrasses Miori; following day they have a brief awkward encounter, then gradual repair.
- Reika is annoyed at Rinne in dorm; operational QA and audit still objective, permissions unchanged.
- If API quota is exhausted, characters still move, pause, read, or stay silent; no invented dialogue is attributed to the model.
