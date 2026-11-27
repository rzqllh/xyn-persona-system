# XYN Academy — Visual Design Spec v4.1 (fusion-doc alignment only, 21/21)

**Status:** PRE-PRODUCTION DATASET — `PROPOSED_PENDING_OWNER_REVIEW`.  
**Assets generated for this deliverable:** **0 of 63** (21 × 3). User explicitly requested bibles first, not images.  
**Inputs:** `../01_Character_Bible/Personas/` (latest SOUL/STYLE/ROLE v2 data), prior Visual Design Spec v2.0, dorm rules and owner framing.  
**Fusion trios:** active 2026-11-10 owner-approved mapping (19 changed slots / 17 personas), see `../01_Character_Bible/Reconciliation/OWNER_APPROVED_FUSIONS_2026-11-10.md`. Source-v2 TOML remains historical and is **not** updated; do not claim 21/21 aligned with SOURCE_V2. All visual designs remain `PROPOSED`.

## Target deliverables per persona — three separately generated artworks

**A1. Official portrait:** original **true square 1:1 image**, straight-on camera, head and facial region approximately **70%** of frame, neutral expression / mouth closed and direct eye contact (KTP-like), no excessive emotion, sufficient outer margins to keep the **whole hair/crown**. Small part of uniform collar and dorm emblem remains visible. No cropping from an existing sheet or another person's artwork.

**A2. Orthographic perspective / turnaround:** **four distinct panels: FRONT, BACK, RIGHT SIDE, TOP (true overhead)**. First three panels must show same full-body adult-coded character **head-to-shoes** at consistent scale, same school uniform, accessories, hair length and shoes. TOP is a physically plausible **directly overhead** projection of the full same pose and costume, on its own annotated scale because foreshortening differs; it must NOT be a three-quarter portrait. All projected extents inside frame. No feet/hair cropped. Recommended sheet ratio 16:9 but only A1 1:1 is locked.

**A3. Character details / assets sheet:** deterministic text layout with name, canonical XYN ID, affiliation, dorm & membership status, role (Ritsuka labeled Controller / Project Manager), face/body detail, **six distinct expressions**, Academy/Casual/Mission outfits, accessories, crest, uniform fabric/finish, HEX palette (hair, iris, skin, dorm base, trim, accent) and any canon/open decisions. Images should be illustrated first and all metadata **typeset separately** to avoid hallucinated labels. Recommended sheet ratio 4:3 or larger; no independent portrait reused as a crop.

## Single cinematic anime-quality style system

- Original polished **2D anime film drawing** with clear expressive line weight and controlled multi-plane cel-shading; soft bounced gradients, subtle edge bloom, precise iris and hair highlights, consistent outline softness.
- Visual *quality/shading direction* inspired by the cinematic finish of **SAO Ordinal Scale / Alicization** and **Fate/stay night: Heaven's Feel** without copying franchise line art, outfits, facial likeness, or protected designs.
- **Lighting lock:** upper-left key at roughly 45 degrees, gentle right-side fill, restrained cool rear rim; all turnarounds shot with the same studio neutral backdrop and anchor shadow. Individual images may vary mood **only after** identity model and lighting pass locked.
- **Adult-coded visual direction for every original XYN persona**, regardless of age of anime reference. Exact age, height, weight, birthday and numerical body measurements remain **UNSPECIFIED**. No sexualized school-age look.
- Hair and iris color palettes defined in **HEX proposals** per character; no shared cloned face/silhouette. Skin hues proposed only for design testing, not race/ethnicity inference.
- **Uniform consistency = shared material language, dorm crest, trims, silhouette discipline**, not 21 identical blazers. Tomboy personas may prefer trousers, tailored shorts, rolled sleeves, tied-waist overshirts, sport shoes, etc., provided the academy crest and dorm system remain identifiable.
- Each costume is a separate **intentional variant**. A2 turnaround depicts **school uniform only** across all four views; A3 identifies casual and mission separately.
- 21 unique distinguishability anchors defined in `Personas/` and assessed in `QA/UNIQUE_VISUAL_RISKS.md`.

## Dorm base color contract

| Dorm | Dominant | Trim | Neutral | Visual identity |
|---|---|---|---|---|
| Astraea | `#172B49` | `#CAD4E0` | `#F4F2EC` | Command navy/silver, compass-star heraldry |
| Hermetica | `#2C2E35` | `#C5A06D` | `#EDE8DE` | Charcoal/gold, observatory/book motif |
| Valkyrie | `#F4F7FB` | `#3267C2` | `#24344C` | White/cobalt, wing/arrow motif |

**No generation yet.** Rendering requires owner approval of the visual proposals; the four former fusion conflicts are resolved in v3.0 (5 new reference characters remain `NOT_YET_SOURCED`). v3.0 also retuned 12 hair and 6 iris HEX proposals and 3 silhouettes to remove collisions (see `QA/UNIQUE_VISUAL_RISKS.md`). Test assets 1-by-1, not as a montage or cropped tiles. Final ZIP of 63 images is only valid when every asset has passed visual QA and proper per-persona image generation is complete.

## v4.0 additions
- Persona files now carry archetype/species, attitude, voice profile, and tells (`## 10. Alignment sheet` in the bible, `v4` block in Data JSON).
- New folders at bundle root: `03_Design_Direction/` (contract, diversity matrix, overlaps, reference pool, decisions log) and `04_Runtime_Proposals/` (proposed TOML flavor files, diff report, voice profiles).
- Original TOML files are unchanged. Proposals are for owner review only.

## v4.0 additions
- Persona files now carry archetype/species, attitude, voice profile, and tells (`## 10. Alignment sheet` in the bible, `v4` block in Data JSON).
- New folders at bundle root: `03_Design_Direction/` (contract, diversity matrix, overlaps, reference pool, decisions log) and `04_Runtime_Proposals/` (proposed TOML flavor files, diff report, voice profiles).
- Original TOML files are unchanged. Proposals are for owner review only.

## Owner-approved fusion reference update — 2026-11-10

The `Data/*.json`, aggregated `ALL_21_VISUAL_SPECS.json`, and 17 affected persona visual briefs now carry the active trio. **No** generated artwork, silhouette, species, hair/iris colors, outfits, or other visual attributes were changed or newly approved by the fusion-only instruction. References in unmodified original TOML or runtime proposal TOML may still refer to prior versions.
