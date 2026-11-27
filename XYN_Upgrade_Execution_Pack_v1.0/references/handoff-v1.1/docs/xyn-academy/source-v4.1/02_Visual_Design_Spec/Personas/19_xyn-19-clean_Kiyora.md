# 19 — Kiyora Xyn · Visual Character Design v4.0

**Status:** `PROPOSED_PENDING_OWNER_REVIEW` · `NO_IMAGES_GENERATED` · latest personality v2 reflected in gesture/style, not a claim these visuals already exist.

> **OWNER APPROVED FUSION (2026-11-10):** **Ryougi Shiki × Ram × Annie Leonhart**; supersedes **Ryougi Shiki × Ram × Roberta**. The source v2 TOML is intentionally unchanged; the proposed visual identity, species, outfit, and palette are **not newly approved** by this fusion decision.

## 1. Visual identity & card metadata

| Field | Value |
|---|---|
| Name | **Kiyora Xyn** |
| Canonical ID | `xyn-19-clean` |
| Affiliation | XYN Academy / existing XYN persona-agent-project |
| Dormitory | **Valkyrie** — `PROPOSED_OWNER_RATIFICATION` |
| Operational role (SOURCE_V2) | **Cleanup / Refactorer** |
| Display role on assets (PROPOSED) | **Refactor / Tech Debt Specialist** |
| Archetype / species (v4 PROPOSED) | **dead-line reaper** — Reaper garis mati (Dead-Line Reaper) |
| Fusion weights | Ryougi Shiki 60%; Ram 20%; Annie Leonhart TBD — prior allocation does not automatically transfer |
| Fusion reference trio | **Ryougi Shiki × Ram × Annie Leonhart** — `OWNER_APPROVED_2026-11-10` |
| Fusion consistency | `OWNER_OVERRIDE_SOURCE_V2` (SOURCE_V2 TOML preserved; see approval reconciliation) |
| Asset deliverables | A1 profile 1:1 / A2 four view / A3 assets & details; all **NOT_GENERATED** |

## 2. Character anatomy & signature identity — PROPOSED

- **Species / archetype (v4):** dead-line reaper — Reaper garis mati (Dead-Line Reaper)
- **Concept:** Hanya memotong yang sudah mati (kode tak terjangkau, dependensi tak terpakai); yang hidup tidak disentuh. Ryougi Shiki sebagai basis.
- **Facial architecture:** tajam dengan ekspresi datar
- **Hair style and fall:** perak abu dingin sebahu, blunt cut.
- **Iris / gaze:** ungu keabuan
- **Skin:** netral terang
- **Body & proportions:** Ramping datar androgin, postur diam, tangan terselip di lengan. (sekitar 7.2 kepala, relatif; tubuh bawah: biped)
- **Species traits:** cincin biru pucat tipis di iris saat 'melihat garis' (tanpa glow neon); retakan halus seperti porselen di punggung tangan, hanya tampak saat melihat; gunting pemangkas kecil atau tanto tipis di lengan
- **Body language & posture:** ringan dan nyaris tanpa gerakan sia-sia.
- **Visual silhouette anchor:** Very short boxy jacket, straight trousers, a single red diagonal seam.
- **Specific gesture / tells:** memiringkan kepala sebelum memotong
- **Visual maturity:** adult-coded; no numeric age/height/weight/body measurements invented.
- **Collision guard:** Dibedakan oleh siluet (Very short boxy jacket, straight trousers, a single red diagonal seam.) dan trait utama: cincin biru pucat tipis di iris saat 'melihat garis' (tanpa glow neon).

## 3. Outfit design — Shared Uniform Base (Contract B), individual fashion

**Shared Uniform Base slot:** `PENDING_OWNER_DECISION` (Core Shirt atau Academy Mark; lihat `../../03_Design_Direction/ACADEMY_IDENTITY_CONTRACT.md`). Warna dorm dan emblem tetap konsisten; siluet pakaian individual.

**Academy uniform (LOCKED LOOK ONLY AFTER OWNER APPROVAL):** jaket crop off-white sangat pendek dengan satu garis jahitan merah diagonal, kemeja Academy kerah kimono-wrap, celana lurus, flat boots, trim kobalt

**Dorm casual (social/simulation):** tee monokrom dengan overshirt dan shorts

**Mission field variant (visual only, never permission badge):** field jacket crop dengan satu pouch dan holster gunting

**Accessories / equipment:** klip geometris minimalis.

## 4. Proposed color palette (machine-exact HEX)

| Channel | HEX | Source |
|---|---|---|
| dorm dominant | `#F4F7FB` | Locked dorm scheme |
| dorm trim | `#3267C2` | Locked dorm scheme |
| dorm neutral | `#24344C` | Locked dorm scheme |
| individual accent | `#9DA9B5` | PROPOSED individual palette |
| hair base PROPOSED | `#B6BAC6` | PROPOSED individual palette |
| iris base PROPOSED | `#9080A6` | PROPOSED individual palette |
| skin tone RENDER REFERENCE PROPOSED | `#E8D9CC` | PROPOSED individual palette |

## 5. A1 — Neutral official profile portrait

- **Aspect ratio:** true 1:1 image (not a crop).
- **Face/head fill:** approximately 70%, frontal and centered; whole hair/crown safely inside margins.
- **Neutral expression:** lips closed, eye contact straight to camera, no smile/wink/emotional pose.
- **Wardrobe:** school collar, dorm emblem and characteristic hair accessory appear; no long-body cuts implied.
- **Lighting:** cinematic 2D cel shade, upper-left key, mild fill and faint rim, identical rendering family to A2/A3.
- **Background:** soft neutral pastel studio, lightly differentiated from dorm colors without distracting from face.
- **Forbidden:** square crop from details sheet, changing face, creative alternate outfit, captions in image generation.

## 6. A2 — Full-body four perspectives, physically correct

| View | Required observation |
|---|---|
| FRONT | Head-to-shoes visible; frontal orthographic camera, true profile proportions; uniform complete |
| BACK | Back-of-hair, cape/coat rear seam, rear emblem and shoes; same hair/outfit dimensions |
| RIGHT SIDE | True side silhouette; face/hairline and volume legible; no 3/4 replacement |
| TOP | True camera directly overhead; top of crown, shoulders, costume surface, footwear projection; own scale with all projected extents inside page |

**Costume invariant:** use only the **Academy uniform** described above in all views; preserve accessory klip geometris minimalis.
**Rendering invariant:** consistent shadow direction and identical character model across all four perspectives. No cropped feet/hair/hands. TOP panel must be actual overhead, not a side/back view mislabeled.

**Species / lower-body invariant (v4):** Telinga, ekor, sayap, tanduk, atau trait lain (jika ada) harus identik di keempat view; TOP view menampilkan proyeksi telinga dan ekor.

## 7. A3 — Character assets & details sheet

**Six character-specific expressions (different from neutral A1):** netral, fokus, tidak setuju, berpikir, micro-smile, selesai.

**Detail boxes required:** face close-up frontal + lateral, eye/iris, hairline/back knot, silhouette reference, academy fabric/trim stitching, school/casual/mission outfit full-view, shoes/hand accessories, crest, palettes and identity metadata.
**Specialized closeups:** Geometric hair clips tipis, satu buckle utama, seluruh pola sederhana
**Typography rule:** metadata typed deterministically from the JSON source *after* illustration; no generator-created inaccurate text, birthdays, ages or faux-source citations.
**Visibility:** icons/swatches and accessories must remain readable in smaller screen previews, without reusing cropped portrait images.

**Species trait close-ups (v4, required):** cincin biru pucat tipis di iris saat 'melihat garis' (tanpa glow neon); retakan halus seperti porselen di punggung tangan, hanya tampak saat melihat; gunting pemangkas kecil atau tanto tipis di lengan.

## 8. Visual QA checklist — all must pass before lock

- [ ] A1 independently generated as true 1:1, approximately 70% face, straight neutral gaze, hair intact
- [ ] A2 front/back/right-side/top are four genuinely distinct perspectives; all extents visible
- [ ] A3 contains all six expressions, all three outfit variants, accurate source-typed metadata and hex palette
- [ ] Face, haircut, eye color, complexion, brooch position and shoes match across A1–A3
- [ ] Dorm crest + fabric system recognizable but outfit individualized according to personality
- [ ] Character distinguishable from neighboring silhouettes at 64–96 px sprite scale
- [ ] No copied copyrighted franchise likeness, no faux biography, no mislabeling or cropped composite
- [ ] Fusion trio in this file equals owner-approved 2026-11-10 mapping and `Data/*.json`; SOURCE_V2 intentionally differs and must remain unedited

**Machine spec:** `./Data/19_xyn-19-clean_Kiyora.json`
**Character Bible:** `././01_Character_Bible/Personas/19_xyn-19-clean_Kiyora.md`
- [ ] Species traits and tells match section 2 in A1, A2, and A3.
- [ ] Adult-coded: no childlike proportions, no school-age cues; visual stays original, not a copy of a reference character.
