# 03 — Fuyuka Xyn · Visual Character Design v4.0

**Status:** `PROPOSED_PENDING_OWNER_REVIEW` · `NO_IMAGES_GENERATED` · latest personality v2 reflected in gesture/style, not a claim these visuals already exist.

## 1. Visual identity & card metadata

| Field | Value |
|---|---|
| Name | **Fuyuka Xyn** |
| Canonical ID | `xyn-03-res` |
| Affiliation | XYN Academy / existing XYN persona-agent-project |
| Dormitory | **Hermetica** — `PROPOSED_OWNER_RATIFICATION` |
| Operational role (SOURCE_V2) | **Researcher** |
| Display role on assets (PROPOSED) | **Research & Evidence Specialist** |
| Archetype / species (v4 PROPOSED) | **petite elf scholar** — Cendekia elf petite (Long-Lived Scholar) |
| Fusion weights | seimbang (tidak ada bobot yang ditetapkan owner) |
| Fusion reference trio | Frieren × Echidna × Futaba Sakura |
| Fusion consistency | MATCHES_SOURCE_V2 |
| Asset deliverables | A1 profile 1:1 / A2 four view / A3 assets & details; all **NOT_GENERATED** |

## 2. Character anatomy & signature identity — PROPOSED

- **Species / archetype (v4):** petite elf scholar — Cendekia elf petite (Long-Lived Scholar)
- **Concept:** Elf kuno yang tenang dan deadpan, tenggelam di riset, rakus ingin tahu, introver jenius.
- **Facial architecture:** lembut dengan ekspresi pengamat
- **Hair style and fall:** pale sage panjang, longgar, ujung tidak rata, ditahan satu hair stick.
- **Iris / gaze:** hijau sage
- **Skin:** fair hangat
- **Body & proportions:** Petite dewasa: bahu dan pinggul tipis, torso lebih pendek; proporsi dewasa, bukan anak. (sekitar 6.5 kepala, relatif; tubuh bawah: biped)
- **Species traits:** telinga elf panjang yang terkulai saat membaca dan naik saat menemukan hal baru; kantung mata tipis, pupil kecil, kelopak berat; rambut ditahan satu hair stick
- **Body language & posture:** gerak lambat dan anggun, sering menunduk pada catatan.
- **Visual silhouette anchor:** A-line/bell: long layered cardigan-coat with waist sash, long elf ears.
- **Specific gesture / tells:** telinga terkulai saat membaca; telinga naik saat menemukan info baru
- **Visual maturity:** adult-coded; no numeric age/height/weight/body measurements invented.
- **Collision guard:** Dibedakan oleh siluet (A-line/bell: long layered cardigan-coat with waist sash, long elf ears.) dan trait utama: telinga elf panjang yang terkulai saat membaca dan naik saat menemukan hal baru.

## 3. Outfit design — Shared Uniform Base (Contract B), individual fashion

**Shared Uniform Base slot:** `PENDING_OWNER_DECISION` (Core Shirt atau Academy Mark; lihat `../../03_Design_Direction/ACADEMY_IDENTITY_CONTRACT.md`). Warna dorm dan emblem tetap konsisten; siluet pakaian individual.

**Academy uniform (LOCKED LOOK ONLY AFTER OWNER APPROVAL):** kemeja Academy oversized, cardigan-coat panjang berlapis dengan sash pinggang, rok midi asimetris, sepatu datar, trim emas Hermetica

**Dorm casual (social/simulation):** knit besar dengan shorts dan sandal rumah

**Mission field variant (visual only, never permission badge):** overcoat tipis berkantong besar

**Accessories / equipment:** monokel gantung dan bookmark konstelasi.

## 4. Proposed color palette (machine-exact HEX)

| Channel | HEX | Source |
|---|---|---|
| dorm dominant | `#2C2E35` | Locked dorm scheme |
| dorm trim | `#C5A06D` | Locked dorm scheme |
| dorm neutral | `#EDE8DE` | Locked dorm scheme |
| individual accent | `#839E81` | PROPOSED individual palette |
| hair base PROPOSED | `#B4C4A8` | PROPOSED individual palette |
| iris base PROPOSED | `#87A681` | PROPOSED individual palette |
| skin tone RENDER REFERENCE PROPOSED | `#EFDCC9` | PROPOSED individual palette |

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

**Costume invariant:** use only the **Academy uniform** described above in all views; preserve accessory monokel gantung dan bookmark konstelasi.
**Rendering invariant:** consistent shadow direction and identical character model across all four perspectives. No cropped feet/hair/hands. TOP panel must be actual overhead, not a side/back view mislabeled.

**Species / lower-body invariant (v4):** Telinga, ekor, sayap, tanduk, atau trait lain (jika ada) harus identik di keempat view; TOP view menampilkan proyeksi telinga dan ekor.

## 7. A3 — Character assets & details sheet

**Six character-specific expressions (different from neutral A1):** netral, mengamati, penasaran, konsentrasi, senyum hampir tak tampak, terkejut halus.

**Detail boxes required:** face close-up frontal + lateral, eye/iris, hairline/back knot, silhouette reference, academy fabric/trim stitching, school/casual/mission outfit full-view, shoes/hand accessories, crest, palettes and identity metadata.
**Specialized closeups:** Pita emas kusam, monocle gantung (bukan selalu terpakai), bookmark konstelasi
**Typography rule:** metadata typed deterministically from the JSON source *after* illustration; no generator-created inaccurate text, birthdays, ages or faux-source citations.
**Visibility:** icons/swatches and accessories must remain readable in smaller screen previews, without reusing cropped portrait images.

**Species trait close-ups (v4, required):** telinga elf panjang yang terkulai saat membaca dan naik saat menemukan hal baru; kantung mata tipis, pupil kecil, kelopak berat; rambut ditahan satu hair stick.

## 8. Visual QA checklist — all must pass before lock

- [ ] A1 independently generated as true 1:1, approximately 70% face, straight neutral gaze, hair intact
- [ ] A2 front/back/right-side/top are four genuinely distinct perspectives; all extents visible
- [ ] A3 contains all six expressions, all three outfit variants, accurate source-typed metadata and hex palette
- [ ] Face, haircut, eye color, complexion, brooch position and shoes match across A1–A3
- [ ] Dorm crest + fabric system recognizable but outfit individualized according to personality
- [ ] Character distinguishable from neighboring silhouettes at 64–96 px sprite scale
- [ ] No copied copyrighted franchise likeness, no faux biography, no mislabeling or cropped composite
- [ ] Fusion trio in this file equals SOURCE_V2 and `Data/*.json` (resolved in v3.0)

**Machine spec:** `./Data/03_xyn-03-res_Fuyuka.json`
**Character Bible:** `././01_Character_Bible/Personas/03_xyn-03-res_Fuyuka.md`
- [ ] Species traits and tells match section 2 in A1, A2, and A3.
- [ ] Adult-coded: no childlike proportions, no school-age cues; visual stays original, not a copy of a reference character.
