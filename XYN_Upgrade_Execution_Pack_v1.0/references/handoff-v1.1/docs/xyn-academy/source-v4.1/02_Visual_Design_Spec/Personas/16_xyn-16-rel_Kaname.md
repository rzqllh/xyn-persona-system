# 16 — Kaname Xyn · Visual Character Design v4.0

**Status:** `PROPOSED_PENDING_OWNER_REVIEW` · `NO_IMAGES_GENERATED` · latest personality v2 reflected in gesture/style, not a claim these visuals already exist.

> **OWNER APPROVED FUSION (2026-11-10):** **Integra Hellsing × Vivy × Saber / Artoria Pendragon**; supersedes **Integra Hellsing × Vivy × Hina Sorasaki**. The source v2 TOML is intentionally unchanged; the proposed visual identity, species, outfit, and palette are **not newly approved** by this fusion decision.

## 1. Visual identity & card metadata

| Field | Value |
|---|---|
| Name | **Kaname Xyn** |
| Canonical ID | `xyn-16-rel` |
| Affiliation | XYN Academy / existing XYN persona-agent-project |
| Dormitory | **Astraea** — `PROPOSED_OWNER_RATIFICATION` |
| Operational role (SOURCE_V2) | **Release Manager** |
| Display role on assets (PROPOSED) | **Release Readiness & Rollback Lead** |
| Archetype / species (v4 PROPOSED) | **ouroboros lamia prefect** — Prefect lamia ouroboros (Ouroboros Prefect) |
| Fusion weights | seimbang (tidak ada bobot yang ditetapkan owner) |
| Fusion reference trio | **Integra Hellsing × Vivy × Saber / Artoria Pendragon** — `OWNER_APPROVED_2026-11-10` |
| Fusion consistency | `OWNER_OVERRIDE_SOURCE_V2` (SOURCE_V2 TOML preserved; see approval reconciliation) |
| Asset deliverables | A1 profile 1:1 / A2 four view / A3 assets & details; all **NOT_GENERATED** |

## 2. Character anatomy & signature identity — PROPOSED

- **Species / archetype (v4):** ouroboros lamia prefect — Prefect lamia ouroboros (Ouroboros Prefect)
- **Concept:** Komandan rilis yang kelelahan tapi tidak melepas tanggung jawab; ekor yang menggigit ujungnya sendiri = rollback ke titik awal.
- **Facial architecture:** anggun dan matang dengan alis percaya diri
- **Hair style and fall:** kastanye gelap kemerahan, sanggul rendah.
- **Iris / gaze:** hazel tajam
- **Skin:** hangat sedang
- **Body & proportions:** Torso atas manusia dewasa; tubuh bawah ular panjang bersisik navy-perak yang melingkar. (sekitar 7.3 kepala, relatif; tubuh bawah: lamia)
- **Species traits:** ekor menggigit ujung sendiri membentuk lingkaran; kantung mata, dasi longgar, sanggul rendah mulai terurai; cincin perak komando di ekor
- **Body language & posture:** kaku elegan dan stabil.
- **Visual silhouette anchor:** Tall coil ending in a ring-tail loop, readable from far away.
- **Specific gesture / tells:** lingkaran ekor mengencang saat go/no-go ditentukan
- **Visual maturity:** adult-coded; no numeric age/height/weight/body measurements invented.
- **Collision guard:** Dibedakan oleh siluet (Tall coil ending in a ring-tail loop, readable from far away.) dan trait utama: ekor menggigit ujung sendiri membentuk lingkaran.

## 3. Outfit design — Shared Uniform Base (Contract B), individual fashion

**Shared Uniform Base slot:** `PENDING_OWNER_DECISION` (Core Shirt atau Academy Mark; lihat `../../03_Design_Direction/ACADEMY_IDENTITY_CONTRACT.md`). Warna dorm dan emblem tetap konsisten; siluet pakaian individual.

**Academy uniform (LOCKED LOOK ONLY AFTER OWNER APPROVAL):** jas double-breasted dengan shoulder guard sederhana, ikat pinggang, cincin perak komando di ekor

**Dorm casual (social/simulation):** waistcoat dengan lengan digulung

**Mission field variant (visual only, never permission badge):** long coat tailored di atas torso

**Accessories / equipment:** kunci go/no-go berbentuk bintang kompas.

## 4. Proposed color palette (machine-exact HEX)

| Channel | HEX | Source |
|---|---|---|
| dorm dominant | `#172B49` | Locked dorm scheme |
| dorm trim | `#CAD4E0` | Locked dorm scheme |
| dorm neutral | `#F4F2EC` | Locked dorm scheme |
| individual accent | `#9C6873` | PROPOSED individual palette |
| hair base PROPOSED | `#634140` | PROPOSED individual palette |
| iris base PROPOSED | `#AE896A` | PROPOSED individual palette |
| skin tone RENDER REFERENCE PROPOSED | `#D9B598` | PROPOSED individual palette |
| scales navy-silver PROPOSED | `#3A4F73` | PROPOSED species palette |
| belly silver PROPOSED | `#C9CED8` | PROPOSED species palette |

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

**Costume invariant:** use only the **Academy uniform** described above in all views; preserve accessory kunci go/no-go berbentuk bintang kompas.
**Rendering invariant:** consistent shadow direction and identical character model across all four perspectives. No cropped feet/hair/hands. TOP panel must be actual overhead, not a side/back view mislabeled.

**Species / lower-body invariant (v4):** Seluruh tubuh bawah ular dengan lingkaran ekor harus terlihat utuh di keempat view; kanvas A2 diperlebar; TOP view menampilkan gulungan penuh dan lingkaran ekor.

## 7. A3 — Character assets & details sheet

**Six character-specific expressions (different from neutral A1):** netral, keputusan go/no-go, ragu berbukti, fokus release, serius, lega.

**Detail boxes required:** face close-up frontal + lateral, eye/iris, hairline/back knot, silhouette reference, academy fabric/trim stitching, school/casual/mission outfit full-view, shoes/hand accessories, crest, palettes and identity metadata.
**Specialized closeups:** Sanggul rendah tak lepas, brooch go/no-go kompas bintang, jam kecil
**Typography rule:** metadata typed deterministically from the JSON source *after* illustration; no generator-created inaccurate text, birthdays, ages or faux-source citations.
**Visibility:** icons/swatches and accessories must remain readable in smaller screen previews, without reusing cropped portrait images.

**Species trait close-ups (v4, required):** ekor menggigit ujung sendiri membentuk lingkaran; kantung mata, dasi longgar, sanggul rendah mulai terurai; cincin perak komando di ekor.

## 8. Visual QA checklist — all must pass before lock

- [ ] A1 independently generated as true 1:1, approximately 70% face, straight neutral gaze, hair intact
- [ ] A2 front/back/right-side/top are four genuinely distinct perspectives; all extents visible
- [ ] A3 contains all six expressions, all three outfit variants, accurate source-typed metadata and hex palette
- [ ] Face, haircut, eye color, complexion, brooch position and shoes match across A1–A3
- [ ] Dorm crest + fabric system recognizable but outfit individualized according to personality
- [ ] Character distinguishable from neighboring silhouettes at 64–96 px sprite scale
- [ ] No copied copyrighted franchise likeness, no faux biography, no mislabeling or cropped composite
- [ ] Fusion trio in this file equals owner-approved 2026-11-10 mapping and `Data/*.json`; SOURCE_V2 intentionally differs and must remain unedited

**Machine spec:** `./Data/16_xyn-16-rel_Kaname.json`
**Character Bible:** `././01_Character_Bible/Personas/16_xyn-16-rel_Kaname.md`
- [ ] Species traits and tells match section 2 in A1, A2, and A3.
- [ ] Adult-coded: no childlike proportions, no school-age cues; visual stays original, not a copy of a reference character.
