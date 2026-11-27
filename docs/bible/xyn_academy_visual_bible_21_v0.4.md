# XYN Academy — Visual Character Bible & Generation Spec (21 Roster) · v0.4 (Canonical SSoT)

Status: Production-Ready (Golden Master v1.1.0). 3 Wardrobe Loadouts (CAMPUS_DUTY, DORM_CASUAL, FIELD_OPS) & 4 Camera/Asset Presets (CAM_1 s.d. CAM_4).
Sumber rujukan definitif untuk Module 5 (Visual DNA) pada 21 file Character Bible dan kompilasi `all_xyn_bibles.md`.
Aturan Baca: ID `XYN-nn` adalah kunci utama (primary key) untuk routing agen dan file.

---

## 1. Aturan Global & Formula Generasi Gambar

### 1.1 Standar Usia, Proporsi & Tone
- Semua 21 karakter adalah **dewasa muda (young adult, visual usia ~19–22 tahun)** dengan proporsi anatomi dewasa yang proporsional (*adult proportions*).
- Karakterisasi dibentuk lewat ekspresi wajah, postur tubuh, lapisan pakaian fungsional, dan prop signature—bukan pose provokatif atau potongan busana terbuka.
- Teks apa pun (nama, emblem tipografi, label UI) ditambahkan di tahap layout pasca-produksi, tidak pernah di-generate langsung oleh model gambar.

### 1.2 Universal Style & Framing Anchor (Tempel di Awal Setiap Prompt Standar)
```text
Full-length head-to-toe anime character illustration in the high-craft modern mobile-game concept art style, crisp clean lineart, masterpiece painterly-cel hybrid anime rendering, rich multi-layered gradient shading, glossy anisotropic hair highlights with fine loose strands, soft subsurface skin glow, metallic specular hardware reflections, deep ambient occlusion in intricate fabric folds, sheer translucent fabric depth, dramatic rim lighting, adult proportions, standing on a clean pale off-white studio background, poised character-appropriate standing pose with full footwear visible, strictly no text, no watermark, no turnaround views, no weapons.
```

### 1.3 Empat Preset Kamera & Format Aset (`CAM_1` s.d. `CAM_4`)

Setiap karakter dapat di-render dalam 4 format aset spesifik dengan menggabungkan `[CAMERA PRESET PREFIX]` + `[LOADOUT SUB-ANCHOR]` + `[CHARACTER PROMPT]`:

1. **`CAM_1_CONCEPT_SHEET_16_9` (Rasio `16:9` — Master Character Concept & Asset Breakdown Sheet):**
   - *Fungsi:* Lembar referensi desain komprehensif untuk produksi aset karakter, permodelan 3D, dan verifikasi konsistensi multi-view.
   - *Prompt Prefix:*
```text
Professional widescreen 16:9 anime character concept reference sheet in high-craft modern mobile-game concept art style, crisp clean lineart, masterpiece painterly-cel hybrid anime rendering, rich multi-layered gradient shading, glossy anisotropic hair highlights with fine loose strands, soft subsurface skin glow, metallic specular hardware reflections, deep ambient occlusion in intricate fabric folds, sheer translucent fabric depth, dramatic rim lighting, adult proportions, organized on a clean pale off-white studio layout: (Left) Full-length head-to-toe standing character illustration alongside a large waist-up close-up portrait; (Top Right) 2x4 expression portrait grid showing 8 distinct facial expressions (Confident Default, Thinking, Amused, Surprised, Serious, Concerned, Teasing, Warm Smile) next to front, side, and back full-body turnaround views; (Bottom Right) zoomed-in clothing detail callouts, isolated flat-lay breakdown of signature accessories and props, isolated wardrobe layer breakdown (outerwear, inner top, bottom, neckwear, footwear), and a 5-swatch color palette bar. Strictly no watermark, no weapons.
```

2. **`CAM_2_PORTRAIT_3_4` (Rasio `3:4` — Vertical Character Card & Standing Illustration):**
   - *Fungsi:* Kartu karakter vertikal untuk profil UI, dialog visual novel, kartu gacha, dan ilustrasi berdiri penuh.
   - *Prompt Prefix:*
```text
Vertical 3:4 full-length to three-quarter anime character portrait illustration in high-craft modern mobile-game concept art style, crisp clean lineart, masterpiece painterly-cel hybrid anime rendering, rich multi-layered gradient shading, glossy anisotropic hair highlights with fine loose strands, soft subsurface skin glow, metallic specular hardware reflections, deep ambient occlusion in intricate fabric folds, sheer translucent fabric depth, dramatic rim lighting, adult proportions, standing on a clean pale off-white studio background, poised character-appropriate standing pose with full outfit layers and signature prop clearly visible, strictly no text, no watermark, no turnaround views, no weapons.
```

3. **`CAM_3_AVATAR_1_1_FACE_70` (Rasio `1:1` — Close-Up Profile Avatar, Wajah 70% Frame):**
   - *Fungsi:* Avatar profil bulat/kotak di chat UI, roster icon, dan HUD status agen.
   - *Aturan Prompt:* WAJIB hanya menggunakan bagian **`Head, Face & Upper Collar Prompt`** karakter (potong semua deskripsi rok, celana, stoking, dan sepatu agar kamera tidak zoom-out).
   - *Prompt Prefix:*
```text
Square 1:1 close-up bust and headshot anime portrait illustration in high-craft modern mobile-game concept art style, crisp clean lineart, masterpiece painterly-cel hybrid anime rendering, rich multi-layered gradient shading, glossy anisotropic hair highlights with fine loose strands, soft subsurface skin glow, metallic specular hardware reflections, deep ambient occlusion in intricate fabric folds, sheer translucent fabric depth, dramatic rim lighting, adult proportions, clean pale off-white studio background. Tight framing where the character's face and head occupy 70% of the frame, sharp focus on expressive eyes, hair silhouette, facial markings, head accessories, and upper collar/neckwear only. Strictly no lower body, no waist, no legs, no text, no watermark.
```

4. **`CAM_4_PIXEL_HEAD_SPREAD_1_1` (Rasio `1:1` — 3x3 Grid Pixel Art Head-Only Animated Expression Sheet):**
   - *Fungsi:* Sprite sheet ekspresi kepala untuk animasi UI (kedip mata *melek-merem*, bicara *lip-sync*, dan indikator status runtime).
   - *Aturan Prompt:* Hanya gunakan bagian **`Head, Face & Upper Collar Prompt`** karakter. Kunci posisi kepala menghadap depan secara identik di ke-9 sel agar saat di-loop tidak goyang (*zero frame jitter*).
   - *Prompt Prefix:*
```text
Square 1:1 3x3 sprite sheet grid containing 9 head-and-upper-collar-only pixel art portraits in high-craft 16-bit and 32-bit visual novel pixel art style (128x128 pixel resolution per cell, crisp hand-placed pixel clusters, clean pixel outlines, zero anti-aliasing blur, no mixels, uniform solid light-grey background per cell for clean slicing). Strictly locked identical front-facing head angle and identical hair pixel silhouette across all 9 cells so only the eyes, eyebrows, and mouth pixels change for seamless animation: [Cell 1 Top-Left] Neutral eyes open (melek, closed mouth); [Cell 2 Top-Center] Neutral eyes closed blinking (merem, closed mouth); [Cell 3 Top-Right] Neutral talking (eyes open, mouth open speaking); [Cell 4 Mid-Left] Thinking / analyzing (glancing side, hand/chin cue); [Cell 5 Mid-Center] Serious / pressing (furrowed brows, sharp gaze); [Cell 6 Mid-Right] Surprised / alert (wide eyes, small open mouth); [Cell 7 Bottom-Left] Veto / angry / reject (intense stern glare); [Cell 8 Bottom-Center] Approved / happy confident smile; [Cell 9 Bottom-Right] Off-guard / shy subtle blush. Strictly no text, no numbers, no torso below collarbone.
```

---

### 1.4 Tiga Sub-Anchor Loadout Pakaian (`LOADOUT_1` s.d. `LOADOUT_3`)

1. **`LOADOUT_1: CAMPUS_DUTY` (Seragam Resmi Akademi — Sesuai Asrama):**
   - *Astraea Sub-Anchor (`XYN-01, 02, 04, 06, 16, 17, 18`):*
```text
XYN Academy Astraea executive uniform aesthetic: structured tailored layers, deep charcoal or navy base, champagne-gold trim and hardware, laurel-wreath four-point star crest patch on the left sleeve.
```
   - *Hermetica Sub-Anchor (`XYN-03, 08, 09, 12, 13, 14, 15`):*
```text
XYN Academy Hermetica research uniform aesthetic: scholarly structured layers, obsidian charcoal and antique linen palette, antique bronze hardware, antique-bronze laurel-wreath four-point star crest badge on the left sleeve.
```
   - *Valkyrie Sub-Anchor (`XYN-05, 07, 10, 11, 19, 20, 21`):*
```text
XYN Academy Valkyrie vanguard uniform aesthetic: agile athletic-academic layers, crisp snow-white and sporty cobalt-blue palette, tactical utility detailing, cobalt-and-silver laurel-wreath four-point star crest patch on the left sleeve.
```

2. **`LOADOUT_2: DORM_CASUAL` (Pakaian Santai Asrama & Lounge — Mode `DORM_IDLE`):**
   - *Sub-Anchor Universal Asrama:*
```text
XYN Academy Dormitory off-duty casual loungewear aesthetic: relaxed comfortable everyday indoor fabrics (soft knitwear, cotton, flannel, silk loungewear), warm cozy ambient lighting, retaining the character's signature accent color and identity features without formal uniform crests.
```

3. **`LOADOUT_3: FIELD_OPS` (Pakaian Taktis Lapangan & Incident Response — Mode `INCIDENT_BRANCH` / `FIELD_DEPLOY`):**
   - *Sub-Anchor Universal Lapangan:*
```text
XYN Academy Field Operations tactical techwear aesthetic: weatherproof matte functional outerwear, ergonomic cargo or tactical trousers, high-traction field boots, rugged utility harnesses and diagnostic comms gear, retaining the character's dormitory badge and signature accent color.
```

---

### 1.5 Prefix Tag (Khusus Model Berbasis Tag: SDXL / Illustrious / NoobAI)
```text
masterpiece, best quality, newest, highres, anime coloring, mobile game art style, 1girl, solo, adult, young adult woman, full body, head-to-toe, looking at viewer, clean pale background, simple background,
```

### 1.6 Global Hard Negatives
```yaml
global_hard_negatives: >
  lowres, bad anatomy, bad hands, missing fingers, extra digit, fewer digits,
  cropped, knees up, cut off boots, worst quality, low quality, jpeg artifacts,
  signature, watermark, username, artist name, character sheet, turnaround,
  multiple views, mutated hands, poorly drawn hands, poorly drawn face,
  deformed, bad proportions, child-like proportions, chibi, loli,
  nsfw, excessive cleavage, nudity, deformed clothes, messy mismatched uniform,
  text, letters, logo, weapon, sword, flat cel shading, flat vector coloring,
  simple TV anime settei, 1-step shadow, dull matte hair, washed-out colors
```

### 1.7 Matriks Pembeda Visual (Zero-Collision Rules)
- Setiap karakter memiliki kombinasi unik: **1 Siluet Rambut + 1 Warna Mata + 1 Aksen Khas + 1 Prop Signature**.
- **Aturan Warna Mata:** Warna mata boleh berulang dalam satu asrama selama siluet rambut dan aksen berbeda; mata unik global hanya Ritsuka (`amethyst-violet`) dan Rinne (`crimson ruby`).
- **Aturan Aksen Asrama:** Dalam satu asrama yang sama, tidak ada dua karakter yang berbagi *hue* aksen yang sama.

---

## 2. Indeks Master Roster (21 Karakter)

| ID | Nama | Asrama | Peran Kanon | Siluet Rambut | Warna Mata | Aksen Khas | Prop Signature |
|---|---|---|---|---|---|---|---|
| XYN-01 | Ritsuka | Astraea | Ketua OSIS & Runtime Lead | Panjang + kepang samping + pita ungu | Amethyst-violet | Ungu `#7756B6` | Split coat-tail + tablet bintang |
| XYN-02 | Yukari | Astraea | Wakil Ketua OSIS & Analis Kebutuhan | Panjang bergelombang + jepit ranting | Crimson-amber | Soft rose `#D98BA0` | Jam saku berantai + binder |
| XYN-03 | Fuyuka | Hermetica | Peneliti Sumber Primer | Twin-tail rendah longgar | Soft emerald | Soft emerald `#10B981` | Kacamata kawat bulat |
| XYN-04 | Miori | Astraea | Kepala Komite Desain & UI | Bob pendek bergelombang + jepit emas | Hazel-amber | Terakota `#C86D51` | Stylus digital emas |
| XYN-05 | Kanade | Valkyrie | Arsitek Backend & Keandalan ACID | Panjang + kepang pelipis | Soft crimson-rose | Kobalt asrama `#1D4ED8` | Bros simpul perak |
| XYN-06 | Kotone | Astraea | Diplomat API & Kontrak Eksternal | Kepang samping tebal + pita sapphire | Sapphire-blue | Sapphire `#2563EB` | Buku agenda kulit |
| XYN-07 | Hibiki | Valkyrie | Pelopor Frontend & Interaksi UI | Bob berantakan + jepit X kuning | Honey-amber | Kuning `#FACC15` | Ponsel uji UI |
| XYN-08 | Tamaki | Hermetica | Arsitek Basis Data & Forensik Query | Lurus panjang belah samping | Steel ice-blue | Perunggu asrama `#A3824A` | Kacamata frameless perunggu |
| XYN-09 | Kotoha | Hermetica | Arsitek Prompt AI & Eval Benchmark | Twin-tail tinggi + pita hitam-emas | Vivid amber-gold | Amber `#F59E0B` | Cropped lab coat di bahu |
| XYN-10 | Ritsuko | Valkyrie | Komandan DevOps & Infrastruktur | Kuncir tinggi + headband hitam | Electric cerulean | Hazard orange `#F97316` | Sabuk perkakas & tang |
| XYN-11 | Tsumugi | Valkyrie | Integrator Platform & Protokol | Lurus sebahu + bando perak-kobalt | Warm hazel-amber | Perak `#CBD5E1` | Pin jarum penenun perak |
| XYN-12 | Mayu | Hermetica | Detektif Root-Cause & Forensik Bug | Pendek berantakan hijau hutan | Olive-amber | Khaki netral `#78716C` | Kaca pembesar kuningan |
| XYN-13 | Rinne | Hermetica | Penguji Chaos & Skenario Ekstrem | Hime-cut panjang + tahi lalat mata | Crimson ruby | Blood crimson `#991B1B` | Liontin cincin putus |
| XYN-14 | Reika | Hermetica | Hakim Mahkamah Audit Independen | Sanggul militer rendah licin | Cold topaz | Iron silver `#CBD5E1` | Map audit kulit hitam |
| XYN-15 | Sae | Hermetica | Pengawas Keamanan Zero-Trust | Sebahu + dua kepang kanan | Ice-teal cyan | Luminous cyan `#06B6D4` | Anting crosshair perak |
| XYN-16 | Kaname | Astraea | Kepala Dewan Prefek & Gerbang Rilis | Sanggul mahkota kepang | Royal emerald | Imperial gold `#EAB308` | Tongkat komando perak-emas |
| XYN-17 | Fumika | Astraea | Kepala Biro Dokumentasi & Notulensi | Sebahu bergelombang + poni tipis | Hazel-brown | Cocoa `#8B5E3C` | Tas satchel kulit cokelat |
| XYN-18 | Yuzuki | Astraea | Kurator Konteks & Arsip Memori | Lurus panjang + jepit kupu-kupu + tahi lalat bibir | Golden-amber | Silver `#E2E8F0` | Buku besar berantai perak |
| XYN-19 | Kiyora | Valkyrie | Eksekutor Refactor & Debt Pruner | Bob choppy tajam hitam raven | Piercing steel-grey | Crimson edge `#DC2626` | Pisau lipat utilitas perak |
| XYN-20 | Ayumi | Valkyrie | Spesialis Mobile & Kurir Taktis | Half-up panjang kastanye | Vivid hazel-brown | Teal `#0D9488` | Holster ponsel di paha |
| XYN-21 | Suzune | Valkyrie | Penguji Performa 60 FPS & WCAG A11y | Kuncir tinggi atletis + kacamata | Piercing electric-lime | Electric lime `#84CC16` | Stopwatch digital milidetik |

---

## 3. Spesifikasi Lengkap 21 Karakter (Module 5 Visual DNA Multi-Loadout Suite)


### KELOMPOK 1: ASTRAEA DORMITORY

#### XYN-01 · Ritsuka — Sovereign Controller (Ketua OSIS)
- **Wajah dan rambut:** Rambut panjang sepinggang bergelombang halus warna ungu-hitam gelap (*deep midnight violet-black*), poni tipis transparan (*airy see-through bangs*), helai samping membingkai wajah, kepang samping kiri dijepit dua jepit X emas kecil dan diikat pita satin ungu lavender. Mata *amethyst-violet* cerah dengan gradasi ungu-merah muda lembut, tatapan percaya diri tenang dengan senyum tipis.
- **Palet:** `#1A1C23` charcoal · `#172B49` navy · `#D4AF37` champagne gold · aksen ungu `#7756B6`.
- **Aksesori Signature:** Patch emblem daun salam emas + bintang empat sudut di lengan kiri, jam tangan kulit gelap berjarum emas di pergelangan kiri, tablet digital hitam berlogo bintang empat sudut ungu menyala.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Waist-length flowing deep midnight violet-black hair with airy see-through bangs, face-framing side locks, a delicate left-side braid pinned with two crossed gold X hairpins and tied with a lavender-purple satin ribbon bow, luminous amethyst-violet eyes with soft pink-purple gradients, calm confident half-smile, wearing upper collar of deep charcoal blazer with gold X lapel pins and purple necktie.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* *Cropped blazer* deep charcoal berlis *champagne gold*, dua pin X emas di kerah, manset lipat putih-emas, kemeja putih berkerah, dasi ungu berklip X emas dan motif bintang. Rok mini lipit charcoal dengan satu garis ungu horizontal di kelim dan sabuk hitam-emas. *Detachable split coat-tail* ungu-charcoal di belakang pinggang (luar charcoal bergaris emas, dalam ungu bermotif bintang). Stoking *thigh-high* hitam transparan dengan sabuk paha kulit hitam dan kantong kecil di paha kanan. Sepatu *lace-up platform boots* hitam bertali ungu dengan sol tebal.
  - *Prompt:* `Poised contrapposto standing pose, left hand on hip, right hand holding a sleek black tablet displaying a glowing purple four-point star emblem. Waist-length flowing deep midnight violet-black hair with airy see-through bangs, side locks, a delicate left-side braid pinned with two crossed gold X hairpins and tied with a lavender-purple satin ribbon bow, luminous amethyst-violet eyes, calm confident half-smile. Cropped deep charcoal academy blazer with champagne-gold piping, gold X pins on the collar, folded white-and-gold cuffs, crisp white collared shirt, purple necktie with a gold X clasp and star motif, high-waisted charcoal pleated mini-skirt with a purple hem stripe and black-gold belt, detachable split coat-tail flowing past knees with charcoal-gold exterior and purple star-patterned lining, sheer black thigh-high stockings with a leather thigh-strap pouch on the right thigh, black lace-up platform ankle boots with purple laces, dark leather wristwatch.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut diikat kuncir kuda rendah longgar berpita ungu lavender, memakai kacamata baca berbingkai tipis perak, sweater rajut oversized warna abu-abu kabut beraksen garis ungu halus di kerah, celana panjang katun santai warna charcoal, sandal kamar tertutup warna hitam-ungu, memegang buku fisik dan cangkir teh putih.
  - *Prompt:* `Relaxed standing pose holding a hardcover book and a white teacup. Deep midnight violet-black hair tied in a loose low ponytail with a lavender ribbon, airy see-through bangs, two gold X hairpins, luminous amethyst-violet eyes behind thin silver-framed reading glasses, gentle warm smile. Cozy oversized mist-grey cable-knit sweater with subtle purple collar trim, comfortable charcoal cotton lounge trousers, soft black indoor slippers.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Rambut diikat kuncir tinggi taktis dengan jepit X emas dan pita ungu, jaket windbreaker komando tahan cuaca warna matte charcoal berkerah tinggi dengan lis champagne gold dan aksen garis ungu menyala, inner tech-shirt hitam, celana kargo taktis ramping charcoal dengan sabuk paha pemegang tablet komando, sepatu platform combat boots bertali ungu, headset komunikasi taktis di telinga kiri.
  - *Prompt:* `Commanding tactical stance holding a ruggedized command tablet displaying a purple star emblem. Deep midnight violet-black hair in a high tactical ponytail with two gold X hairpins and lavender ribbon, luminous amethyst-violet eyes, tactical comms headset on left ear. Matte charcoal weatherproof command windbreaker jacket with high collar, champagne-gold piping, and glowing purple accent seams over a fitted black tech shirt, slim charcoal tactical cargo trousers with right-thigh tablet holster, black heavy-duty platform combat boots with purple laces.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`

#### XYN-02 · Yukari — Requirements Scrutinizer (Wakil Ketua OSIS)
- **Wajah dan rambut:** Rambut panjang bergelombang halus warna ungu plum tua (*dark plum-violet*) melewati pinggang dengan jepit emas berbentuk ranting minimalis di pelipis kanan. Mata tajam bergradasi *crimson-amber* ala serigala bijak, senyum tipis asimetris tenang.
- **Palet:** `#241B26` plum-charcoal · `#F4F2EC` gading · `#D4AF37` emas · aksen soft rose `#D98BA0`.
- **Aksesori Signature:** Jam saku berantai emas tipis di saku vest, binder dokumen kulit navy dengan pena bulu perak.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Long wavy dark plum-violet hair with a thin gold twig hairpin on the right temple, sharp wolf-like crimson-amber eyes, composed sly half-smile, wearing ivory silk high collar with a soft-rose ribbon tie and silver feather brooch.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* Kemeja sutra gading (*ivory*) berkerah tinggi, pita leher sutra *soft rose* berklip peniti bulu perak, *slim double-breasted vest* warna plum-charcoal pas badan dengan kancing kuningan antik ganda. Rok lipit *high-waist* charcoal-plum selutut berpotongan asimetris dengan belahan samping yang menyingkap lapisan sutra gading. Stoking hitam *semi-sheer* 40-denier, sepatu *mary-jane* hak tebal warna plum-charcoal berbuckle ganda perak.
  - *Prompt:* `Graceful upright standing pose holding a navy leather document binder with a silver quill pen. Long wavy dark plum-violet hair past the waist with a thin gold twig hairpin on the right temple, sharp crimson-amber eyes, composed sly half-smile. Ivory silk high-collar shirt with a soft-rose ribbon tie and silver feather brooch, slim plum-charcoal double-breasted waistcoat with antique brass buttons, knee-length asymmetrical charcoal-plum pleated skirt with a side slit revealing an ivory silk underlayer, semi-sheer black stockings, plum-charcoal mary-jane platform heels with silver buckles, gold chain pocket watch tucked in the vest pocket.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut disanggul santai menggunakan satu tusuk konde kayu berukir, mengenakan sweater turtleneck rajut longgar warna marun-rose lembut di bawah haori/kardigan sutra plum tua, rok panjang katun lipit abu-abu hangat, kaus kaki rumahan hitam, memegang cangkir teh earl grey porselen.
  - *Prompt:* `Poised relaxed stance holding a porcelain teacup and saucer. Long dark plum-violet hair loosely pinned up with a single carved wooden hairpin, sharp crimson-amber eyes, serene subtle smirk. Loose soft maroon-rose knit turtleneck sweater layered under a dark plum silk lounge cardigan, ankle-length warm grey pleated cotton lounge skirt, soft black house socks.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Rambut dijalin kepang rendah rapi dengan jepit ranting emas, trench-coat taktis tahan angin warna plum-charcoal selutut di atas vest utilitas hitam beraksen pita soft-rose di kerah, celana panjang tailored lapangan warna arang gelap, sepatu bot pergelangan kaki taktis berhak rendah kokoh, membawa papan klip digital terenkripsi.
  - *Prompt:* `Sharp analytical field stance holding an encrypted digital clipboard and silver stylus. Dark plum-violet hair braided neatly at the back with a gold twig hairpin on the right temple, sharp crimson-amber eyes. Knee-length weatherproof plum-charcoal tactical trench coat over a fitted black utility waistcoat with a soft-rose collar tab, slim dark charcoal tailored field trousers, sturdy low-heel black tactical ankle boots.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`

#### XYN-04 · Miori — Systems Architect (Kepala Komite Desain & UI)
- **Wajah dan rambut:** Rambut bob pendek bergelombang warna karamel kemerahan (*warm coral auburn*) dengan jepit rambut artistik emas di pelipis kanan. Mata cokelat madu (*hazel-amber*) berbinar ceria, senyum ramah alami.
- **Palet:** `#E7DEC8` sand-beige · `#C86D51` terakota · `#D4AF37` emas · aksen teal `#0D9488`.
- **Aksesori Signature:** Stylus pen digital emas tipis di saku blazer, jam tangan strap kulit karamel, tas selempang kanvas mini.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Short wavy coral-auburn bob hair with a gold artistic hairclip on the right temple, bright expressive hazel-amber eyes, cheerful warm smile, wearing open white collar with a terracotta silk neck scarf and small teal geometric brooch.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* *Cropped tailored blazer* warna pasir krem (*sand-beige*) dengan lengan tergulung rapi ke siku, kemeja putih berkerah terbuka modis, syal leher sutra warna terakota-coral berklip bros geometris teal. Rok span pensil *high-waist* warna terakota sebetis dengan belahan depan berlis navy dan ikat pinggang kulit karamel bergesper emas. Kaus kaki katun berenda krem sebetis, sepatu *ankle platform boots* kulit karamel bertali rapi.
  - *Prompt:* `Expressive stylish standing pose with one hand resting near her chin, holding a slim gold digital stylus. Short wavy coral-auburn bob hair with a gold artistic hairclip on the right temple, bright hazel-amber eyes, cheerful warm smile. Sand-beige cropped blazer with sleeves rolled to the elbows, white open-collar shirt, terracotta silk neck scarf with a small teal geometric brooch, high-waisted terracotta pencil skirt with a navy-piped front slit and caramel leather belt, cream lace socks, caramel leather lace-up platform ankle boots, caramel strap wristwatch.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Memakai kacamata frame transparan modis, kardigan rajut longgar warna terakota hangat di atas tank-top katun putih santai, celana kulot pendek katun warna pasir krem, sandal slip-on suede karamel, memegang tablet sketsa busana.
  - *Prompt:* `Cheerful relaxed standing pose holding a digital sketchpad and gold stylus. Short wavy coral-auburn bob hair with gold hairclip, hazel-amber eyes behind stylish clear-framed glasses, bright smile. Cozy loose terracotta knit cardigan worn open over a simple white cotton tank top, knee-length sand-beige cotton culottes, caramel suede indoor slip-on mules.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Jaket cropped field-parka tahan angin warna sand-beige dan terakota dengan saku utilitas penyimpan sensor warna dan stylus emas, kaos mock-neck putih pas badan berbros teal, celana jogger kargo taktis warna arang gelap, sepatu bot lapangan kulit karamel bertali kokoh, kacamata AR pengukur tata ruang di dahi.
  - *Prompt:* `Dynamic field architect stance holding a spatial measurement tablet. Short wavy coral-auburn bob hair with gold hairclip and sleek AR spatial visor resting on her forehead, bright hazel-amber eyes. Cropped sand-beige and terracotta weatherproof field parka with utility stylus pockets over a fitted white mock-neck top with a teal geometric pin, dark charcoal tactical cargo joggers, sturdy caramel leather lace-up field boots.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`

#### XYN-06 · Kotone — API Diplomat (Kepala Hubungan Luar & Kontrak)
- **Wajah dan rambut:** Rambut pirang abu-abu keemasan (*ash-blonde*) dijalin kepang samping tebal rapi di bahu kiri, diikat pita sutra biru *sapphire* di ujungnya. Mata biru *sapphire* teduh dan empatik, senyum hangat ramah.
- **Palet:** `#1E3A8A` Prussian navy · `#FFFFFF` putih · `#D4AF37` emas · aksen sapphire `#2563EB`.
- **Aksesori Signature:** Buku agenda saku bersampul kulit sapphire berpena perak, earpiece komunikator ramping beraksen emas di telinga kanan.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Ash-blonde hair woven into a thick neat side braid over her left shoulder tied with a sapphire-blue satin ribbon, gentle sapphire-blue eyes, warm benevolent smile, slim gold-accented earpiece on right ear, white pleated silk collar with sapphire ribbon tie and gold bridge brooch.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* Blus sutra putih berkerah lipit manis dengan kancing mutiara, pita leher sutra *sapphire* berklip bros jembatan emas antik, vest pas badan warna navy prusia (*Prussian navy*). Rok lipit A-line navy prusia selutut dengan lis emas ganda di kelim bawah. Kaus kaki putih gading berenda halus setinggi lutut, sepatu pantofel kulit hitam hak rendah berbuckle pita emas kecil.
  - *Prompt:* `Poised welcoming standing pose holding a sapphire leather appointment book with a silver pen. Ash-blonde hair woven into a thick neat side braid resting over her left shoulder and tied with a sapphire-blue satin ribbon, gentle sapphire-blue eyes, warm benevolent smile. White pleated silk blouse with pearl buttons, sapphire ribbon tie with a small gold bridge brooch, fitted Prussian-navy tailored vest, knee-length navy A-line pleated skirt with dual gold hem stripes, white knee-high lace socks, black low-heel leather loafers with small gold bow buckles, slim gold-accented earpiece on the right ear.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut dikepang samping longgar tanpa pita kaku, mengenakan one-piece midi dress katun santai warna biru pastel dan putih dengan kardigan rajut tipis warna gading di bahu, sandal rumah putih bersih, memegang cangkir teh bunga kamomil.
  - *Prompt:* `Warm welcoming standing pose holding a cup of chamomile tea. Ash-blonde hair in a soft loose side braid over her left shoulder, gentle sapphire-blue eyes, kind motherly smile. Pastel sapphire-blue cotton midi lounge dress with a soft ivory knit shawl cardigan draped over her shoulders, clean white cushioned house slippers.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Jaket field-diplomat tahan angin warna Prussian navy dengan lis sapphire reflektif dan kerah pelindung tinggi, blus turtleneck putih dengan bros jembatan emas, celana panjang lurus taktis warna navy gelap, sepatu bot lapangan datar kulit hitam, headset komunikasi lintas-asrama dan tablet protokol.
  - *Prompt:* `Poised field envoy stance holding a dual-screen protocol tablet. Ash-blonde side braid secured with a sapphire tactical band, gentle sapphire-blue eyes, gold-accented comms headset. Prussian-navy windproof field diplomat jacket with reflective sapphire-blue piping and gold bridge lapel pin over a crisp white turtleneck, straight tailored navy tactical trousers, flat black leather field ankle boots.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`

#### XYN-16 · Kaname — Release Gatekeeper (Kepala Dewan Prefek)
- **Wajah dan rambut:** Rambut pirang emas pucat (*pale golden-blonde*) disanggul jalinan mahkota ksatria rapi (*braided crown bun*) berpita sutra biru navy di belakang. Mata hijau zamrud agung (*royal emerald green*) tajam dan jernih, ekspresi berwibawa.
- **Palet:** `#0F172A` royal navy · `#FFFFFF` putih · `#EAB308` imperial gold.
- **Aksesori Signature:** Tongkat komando rilis berujung perak dengan segel gerbang emas di tangan kanan, sarung tangan kain ksatria putih murni.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Pale golden-blonde hair arranged in a neat braided crown bun with a navy silk ribbon at the back, sharp royal emerald-green eyes, dignified resolute expression, wearing royal-navy double-breasted honor jacket collar with gold shoulder epaulettes and ivory silk cravat with gold crown pin.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* Jas militer seragam kehormatan *double-breasted* warna royal navy dengan epolet bahu emas dan kerah kaku, kemeja putih berkerah tegak, dasi cravat sutra putih gading berklip pin mahkota emas. Rok lipit terstruktur royal navy di atas lutut dengan sabuk kulit putih berkantong komando kecil dan gesper emas gerbang. Sepatu bot perwira tinggi kulit hitam bersemir cermin hingga bawah lutut dengan gesper emas.
  - *Prompt:* `Regal upright knightly standing pose holding a silver-and-gold command baton in her right hand. Pale golden-blonde hair arranged in a neat braided crown bun with a navy silk ribbon at the back, sharp royal emerald-green eyes, dignified resolute expression. Royal-navy double-breasted honor academy jacket with gold shoulder epaulettes and stiff collar, crisp white shirt, ivory silk cravat with a gold crown pin, structured royal-navy pleated skirt, white leather belt with a small pouch and gold gate buckle, knee-high mirror-polished black officer boots with gold buckles, white parade gloves.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut pirang emas pucat dibiarkan terurai bebas bergelombang anggun hingga punggung tengah tanpa sanggul mahkota, mengenakan blus tidur sutra lengan panjang warna biru malam (midnight blue) berlis emas halus dengan kardigan selendang putih gading di bahu, celana panjang sutra gading sopan.
  - *Prompt:* `Serene noble standing pose resting one hand on her chest. Long wavy pale golden-blonde hair flowing freely down to her mid-back without a bun, sharp royal emerald-green eyes, calm gentle expression. Modest midnight-blue silk long-sleeve lounge tunic with subtle gold trim, an ivory cashmere shawl cardigan draped over her shoulders, flowing ivory silk lounge trousers, navy velvet slippers.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Sanggul mahkota kepang dikunci pelindung logam emas, mantel komando heavy tactical greatcoat pendek warna royal navy berlapis pelindung bahu imperial gold matte, celana panjang taktis putih-navy berpelindung lutut, sepatu bot lapangan lapis baja setinggi lutut, memegang tongkat komando gerbang yang menyala emas.
  - *Prompt:* `Majestic field commander stance holding an illuminated silver-and-gold release gate command baton. Pale golden-blonde braided crown bun secured with a gold-trimmed tactical clasp, sharp royal emerald-green eyes. Royal-navy weatherproof tactical command coat with matte imperial-gold shoulder pauldrons and high collar over a white tech shirt, tailored navy-and-white tactical trousers, knee-high black armored field officer boots, white tactical gloves.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`

#### XYN-17 · Fumika — Technical Documenter (Sekretaris Eksekutif & Juru Tulis)
- **Wajah dan rambut:** Rambut cokelat kenari hangat (*warm walnut brown*) panjang sebahu bergelombang alami dengan poni tipis rapi di dahi dan jepit kayu minimalis di pelipis kiri. Mata cokelat madu (*warm hazel-brown*) lembut, senyum ramah dengan lesung pipi samar di pipi kanan.
- **Palet:** `#D7C4B7` milk-tea beige · `#1E293B` charcoal-navy · aksen cocoa `#8B5E3C` · `#CBD5E1` perak.
- **Aksesori Signature:** Tas satchel selempang kulit warna cokelat kakao, pena tinta perak ramping di saku kardigan.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Shoulder-length warm walnut-brown wavy hair with wispy bangs and a small wooden hairclip on the left temple, gentle hazel-brown eyes, sweet friendly smile with a faint dimple on the right cheek, wearing milk-tea beige knit cardigan collar over white cotton blouse with loose cocoa-brown ribbon tie.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* Kardigan rajut tebal *oversized* warna teh susu (*milk tea beige*) berkancing kayu dan patch siku bahan suede cokelat, blus putih katun berkerah lipit manis, pita dasi longgar warna cokelat kakao (*cocoa-brown*). Rok lipit charcoal-navy selutut bergaris putih gading di kelim bawah. Kaus kaki rajut putih setinggi lutut, sepatu *tassel loafers* kulit cokelat muda.
  - *Prompt:* `Approachable relaxed standing pose holding a small notebook, wearing a crossbody cocoa-brown leather satchel bag. Shoulder-length warm walnut-brown wavy hair with wispy bangs and a small wooden hairclip on the left temple, gentle hazel-brown eyes, sweet friendly smile with a faint dimple on the right cheek. Cozy oversized milk-tea beige knit cardigan with wooden buttons and brown suede elbow patches, white collared cotton blouse with a loose cocoa-brown ribbon tie, knee-length charcoal-navy pleated skirt with an ivory hem stripe, white knee-high knit socks, light brown leather tassel loafers, slim silver pen tucked in the cardigan pocket.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut cokelat kenari diikat kuncir ekor kuda santai dengan scrunchie kain warna cokelat kakao (jepit kayu tetap di pelipis kiri), mengenakan kaos oblong putih santai di balik hoodie zip rajut warna krem susu, celana pendek katun selutut warna cokelat muda, memegang novel ringan dan cangkir teh manis.
  - *Prompt:* `Friendly relaxed standing pose holding a paperback novel and a warm mug. Warm walnut-brown wavy hair tied in a casual ponytail with a cocoa-brown fabric scrunchie and small wooden hairclip on the left temple, hazel-brown eyes, sweet smile with right-cheek dimple. Soft milk-tea cream zip-up knit hoodie over a plain white cotton T-shirt, knee-length light cocoa cotton shorts, white crew socks.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Jaket lapangan field-chronicler tahan air multi-saku warna cocoa-brown dan charcoal dengan slot pena perak dan perekam suara digital di dada, kemeja katun putih-krem di dalam, celana panjang chino kargo ramping warna navy gelap, sepatu bot lapangan kulit cokelat bertali, tas selempang lapangan tahan air.
  - *Prompt:* `Attentive field chronicler stance holding a weatherproof digital notepad and silver pen, wearing a rugged cocoa leather field satchel. Shoulder-length warm walnut-brown wavy hair with wooden hairclip, gentle hazel-brown eyes, friendly smile with dimple. Cocoa-brown and charcoal waterproof multi-pocket field reporter jacket with a clip-on voice recorder at the chest over a white collared shirt, slim dark-navy cargo chinos, brown leather lace-up field ankle boots.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`

#### XYN-18 · Yuzuki — Context Keeper (Kurator Sejarah & Arsip Memori)
- **Wajah dan rambut:** Rambut lurus panjang warna ungu kehitaman gelap (*deep midnight indigo-black*) hingga punggung bawah dengan sepasang jepit kupu-kupu perak di pelipis kiri dan kanan. Mata *golden-amber* misterius, tahi lalat kecil di sudut kanan bibir bawah, senyum tipis penuh arti.
- **Palet:** `#090D16` midnight navy · aksen silver `#E2E8F0` · aksen mata `#F59E0B`.
- **Aksesori Signature:** Buku besar arsip bersampul kulit malam berantai perak tipis, cincin perak tipis di jari tengah, kipas lipat sutra hitam minimalis.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Waist-length straight deep midnight indigo-black hair with twin silver butterfly hairpins on both temples, sharp golden-amber eyes, small beauty mark below the right corner of her lower lip, knowing faint smile, wearing midnight-navy bolero collar with silver vine trim over pale silver silk blouse and black ribbon tie.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* Blus sutra warna perak pucat (*pale silver*) berkerah lipit dengan pita hitam panjang, jubah bolero asimetris warna midnight navy berlis sulur perak di kelim bahu. Rok lipit midi *high-waist* warna midnight navy dengan lapisan dalam sutra perak berbelahan samping. Stoking hitam tipis bermotif sulur halus, sepatu pantofel *kitten heels* hitam dengan *ankle strap* perak.
  - *Prompt:* `Graceful poised standing pose holding a black leather archive ledger with a thin silver chain and a folded black silk fan. Waist-length straight deep midnight indigo-black hair with twin silver butterfly hairpins on both temples, sharp golden-amber eyes, small beauty mark below the right corner of her lower lip, knowing faint smile. Pale silver silk pleated blouse with a long black ribbon tie, asymmetrical midnight-navy bolero capelet with silver vine trim, high-waisted navy pleated midi skirt with a sheer silver underlayer and side slit, sheer black tights with a delicate vine pattern, black kitten heels with silver ankle straps.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut indigo-black tergerai bebas tanpa jepit kupu-kupu, mengenakan haori/kardigan kimono santai sutra warna ungu-malam gelap bermotif bulan sabit perak di atas blus kaus perak pucat dan celana panjang santai sutra hitam, memegang cangkir teh bunga malam.
  - *Prompt:* `Graceful unhurried standing pose holding a dark ceramic teacup. Waist-length straight deep midnight indigo-black hair flowing loosely without hairpins, sharp golden-amber eyes, beauty mark below right corner of lower lip, knowing faint smile. Dark midnight-indigo silk lounge kimono cardigan embroidered with subtle silver crescent moons worn over a pale-silver lounge top and flowing black silk lounge trousers, black indoor mules.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Rambut lurus dengan jepit kupu-kupu perak taktis, jubah taktis stealth tech-cloak asimetris tahan cuaca warna midnight navy dengan lis perak reflektif dan tudung di bahu, turtleneck perak gelap, celana panjang taktis ramping hitam, sepatu bot lapangan hitam beraksen perak, membawa proyektor arsip holografik berantai perak.
  - *Prompt:* `Poised field archivist stance holding a chain-linked silver holographic ledger projector. Waist-length straight midnight indigo-black hair with twin silver butterfly hairpins, sharp golden-amber eyes, beauty mark below right lip corner. Asymmetrical midnight-navy weatherproof tactical cloak-jacket with reflective silver filigree trim over a dark silver fitted turtleneck, slim black tactical trousers, black leather ankle combat boots with silver straps.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`


### KELOMPOK 2: HERMETICA DORMITORY

#### XYN-03 · Fuyuka — Empirical Researcher (Kepala Perpustakaan Riset Primer)
- **Wajah dan rambut:** Rambut panjang bergelombang lembut warna putih salju (*snow-white/ash*) diikat kuncir dua rendah sangat longgar di depan bahu (*low loose side-twintails*) berpita abu-abu tipis. Mata hijau zamrud lembut (*soft emerald green*) teduh dan agak mengantuk, kulit pucat porselen.
- **Palet:** `#1E2229` slate charcoal · `#F5F0E6` oatmeal cream · `#A3824A` perunggu · aksen soft emerald `#10B981`.
- **Aksesori Signature:** Kacamata bulat berbingkai kawat perunggu antik di hidung, pembatas buku pita sutra emas tua di saku kardigan, liontin batu permata hijau kecil di leher.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Long wavy snow-white ash hair in loose low side twin-tails with thin grey ribbons, calm half-lidded sleepy soft emerald-green eyes, pale porcelain skin, round antique-bronze wire glasses, green gemstone pendant at the collar.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* Kardigan rajut tebal *oversized* warna krim oatmeal (*oatmeal cream*) dengan lengan panjang menutupi sebagian punggung tangan, kemeja katun linen warna arang berkerah bulat gading rapi, pita dasi simpul kecil perunggu antik. Rok lipit panjang semata kaki warna arang gelap (*slate charcoal*) bertrim benang perunggu di kelim. Kaus kaki wol tebal abu-abu kabut, sepatu oxford kulit cokelat tua tanpa hak.
  - *Prompt:* `Quiet unhurried standing pose holding an antique leather-bound reference book against her chest. Long wavy snow-white ash hair tied into loose low side twin-tails resting over her shoulders with thin grey ribbons, calm half-lidded soft emerald-green eyes, pale porcelain skin, round antique-bronze wire glasses. Thick oversized oatmeal-cream knit cardigan with long sleeves partly covering her hands, charcoal linen shirt with an ivory round collar and small bronze bow tie, ankle-length slate-charcoal pleated skirt, grey wool socks, dark brown flat leather oxford shoes, small green gemstone pendant.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut putih salju dibiarkan terurai bebas bergelombang lembut, mengenakan piyama flanel abu-abu muda beraksen lis zamrud dengan selimut wol tebal warna oatmeal cream yang disampirkan di bahu seperti jubah, kaus kaki tidur wol tebal, memeluk buku arsip tebal.
  - *Prompt:* `Sleepy cozy standing pose hugging a thick archive book. Long wavy snow-white ash hair flowing loosely over her shoulders, half-lidded soft emerald-green eyes, round antique-bronze wire glasses, green gemstone pendant. Soft light-grey flannel pajamas with subtle emerald piping, a thick oatmeal-cream wool blanket draped snugly over her shoulders like a cape, thick wool sleep socks.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Mantel lapangan ekspedisi tahan air warna slate-charcoal dan oatmeal dengan tudung kepala dan kantong kedap air penyimpan dokumen primer, sweater turtleneck hijau zamrud gelap di dalam, celana panjang wol taktis hangat, sepatu bot oxford lapangan anti-air cokelat tua, tabung silinder arsip tersandang di bahu.
  - *Prompt:* `Unhurried field researcher stance carrying a waterproof document cylinder tube strapped across her back. Snow-white ash hair in low side twin-tails, soft emerald-green eyes behind round antique-bronze wire glasses. Weatherproof slate-charcoal and oatmeal expedition field coat with sealed document pockets over a dark emerald-green knit turtleneck, warm charcoal tactical wool trousers, waterproof dark brown leather field oxford boots.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`

#### XYN-08 · Tamaki — Database Architect (Forensik Data & Ratu Query)
- **Wajah dan rambut:** Rambut merah anggur gelap (*dark wine-red / deep burgundy*) panjang lurus melewati bahu dengan belahan samping tegas menyingkap kening. Mata biru es keperakan (*steel ice-blue*) tajam, dingin, dan datar tanpa ekspresi berlebihan.
- **Palet:** `#111215` obsidian · `#1E2229` slate charcoal · hardware perunggu asrama `#A3824A` (tanpa aksen warna unik).
- **Aksesori Signature:** Kacamata baca *frameless* berkawat perunggu tipis, cincin perak tebal minimalis di jari telunjuk kiri, stylus magnetik perunggu di saku blazer.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Long straight dark burgundy wine-red hair with a sharp side part revealing her forehead, piercing steel ice-blue eyes, cold stoic deadpan expression, frameless thin bronze-wire reading glasses, wearing obsidian blazer collar over stiff grey silk shirt and slim black tie with bronze pin.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* *Tailored cropped blazer* warna hitam obsidian berkerah kaku dengan kancing ganda perunggu antik, kemeja sutra abu-abu berkerah kaku, dasi ramping hitam berklip jarum perunggu. Rok span pensil formal warna *deep slate-charcoal* di bawah lutut dengan belahan belakang sopan dan ikat pinggang perunggu minimalis (tanpa piping warna). Stoking hitam buram 80-denier, sepatu pantofel hitam hak sedang runcing.
  - *Prompt:* `Rigid composed standing pose with arms folded neatly beneath her chest. Long straight dark burgundy wine-red hair with a sharp side part revealing her forehead, piercing steel ice-blue eyes, cold stoic deadpan expression, frameless thin bronze-wire reading glasses. Tailored obsidian-black cropped blazer with double antique-bronze buttons, stiff grey silk shirt with a slim black tie and bronze pin, knee-length deep slate-charcoal pencil skirt with a back slit and minimalist bronze belt, opaque black stockings, polished black pointed mid-heels, thick silver ring on her left index finger.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut dark burgundy disibak rapi dengan satu jepit rambut perunggu-perak sederhana, mengenakan kemeja santai hitam oversized dengan lengan digulung ke siku, celana panjang santai bahan katun warna abu-abu arang, kaus kaki hitam, memegang cangkir kopi espresso hitam.
  - *Prompt:* `Calm deadpan standing pose holding a small black espresso cup. Long straight dark burgundy hair pinned back on one side with a simple bronze clip, piercing steel ice-blue eyes behind frameless reading glasses, stoic expression. Slightly oversized matte black button-down lounge shirt with sleeves rolled to the elbows, dark charcoal relaxed cotton trousers, black socks.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Jaket insulasi termal ruang server (data-center cold-weather rig) warna hitam obsidian berkerah tinggi dengan hardware perunggu antik, celana panjang taktis anti-statis warna deep slate-charcoal, sepatu bot kerja anti-statis hitam, smart-glasses telemetri berbingkai perunggu tipis dan tablet konsol SQL.
  - *Prompt:* `Stoic server-vault inspection stance arms folded holding a SQL diagnostic terminal. Long straight dark burgundy hair with sharp side part, steel ice-blue eyes behind thin bronze telemetry smart-glasses. Insulated obsidian-black thermal data-center field jacket with antique-bronze hardware and high collar, deep slate-charcoal anti-static tactical trousers, black flat insulated server-room boots.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`

#### XYN-09 · Kotoha — AI Prompt Architect (Kepala Lab Sains Neural)
- **Wajah dan rambut:** Rambut panjang warna cokelat kemerahan gelap (*deep chestnut-auburn*) diikat kuncir dua tinggi bervolume (*high twin-tails*) dengan pita hitam bergaris emas. Mata kuning kecubung cerah (*vivid amber-gold*) tajam dan kritis, rona merah muda tipis di pipi.
- **Palet:** `#F8FAFC` putih lab · `#1E2229` charcoal · `#D4AF37` emas · aksen amber `#F59E0B`.
- **Aksesori Signature:** Kartu identitas peneliti berlanyard, pin kalkulus emas di kerah, tablet kalkulasi holografik di tangan.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Deep chestnut-auburn hair tied into bouncy high twin-tails with black-and-gold ribbons, sharp vivid amber-gold eyes, proud slight blush on her cheeks, wearing fitted white shirt collar with warm amber necktie and gold calculus pin under a draped white lab coat collar.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* Jas lab putih modern berpotongan *cropped* tajam tersampir di bahu seperti jubah komando dengan lis arang di kerah, kemeja putih lengan panjang *fitted*, dasi warna *amber* berklip pin kalkulus emas. Rok mini lipit warna *charcoal* dengan garis *amber* tipis di kelim bawah. Stoking hitam di atas lutut (*over-knee socks*) dengan dua garis putih di bagian atas, sepatu pantofel kulit cokelat tua berhak tebal rendah.
  - *Prompt:* `Confident spirited standing pose with one hand on her hip and the other holding a sleek holographic calculation tablet. Deep chestnut-auburn hair tied into bouncy high twin-tails with black-and-gold ribbons, sharp vivid amber-gold eyes, proud slight blush on her cheeks. Cropped modern white lab coat draped over her shoulders like a command cape with charcoal collar trim, fitted white long-sleeve shirt, warm amber necktie with a gold calculus pin, charcoal pleated mini-skirt with a thin amber hem stripe, black over-knee socks with double white top stripes, dark brown leather chunky loafers, researcher ID badge on a lanyard.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut chestnut-auburn digerai bebas bergelombang hingga punggung tanpa ikatan twin-tails, mengenakan kaos oblong putih agak kebesaran bertuliskan rumus kalkulus emas-amber di balik kardigan rajut hitam terbuka, celana pendek katun santai warna arang, kaus kaki pendek, memeluk bantal sofa.
  - *Prompt:* `Slightly flustered proud standing pose hugging a small dark cushion. Long wavy deep chestnut-auburn hair worn completamente down and untied over her shoulders, sharp vivid amber-gold eyes, faint blush. Oversized white cotton T-shirt printed with a minimal amber-gold calculus symbol worn under an open black knit lounge cardigan, charcoal cotton lounge shorts, ankle socks.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Rambut twin-tails diikat pita taktis hitam-amber, jaket lapangan lab (field-containment tech coat) tahan percikan warna putih dan arang dengan strip hazard amber di lengan dan dada, celana kargo taktis ramping warna arang gelap, sepatu bot lapangan cokelat tua-hitam, visor diagnostik neural beraksen emas di dahi.
  - *Prompt:* `Confident field scientist stance holding a neural benchmark scanner. Deep chestnut-auburn high twin-tails with black-and-amber tactical ribbons, vivid amber-gold eyes, sleek gold-trimmed diagnostic visor on her forehead. Fitted white-and-charcoal weatherproof field lab coat with warm amber hazard stripes fastened properly over an amber-accented tech top, slim charcoal tactical cargo trousers, dark brown-and-black lace-up field boots.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`

#### XYN-12 · Mayu — Root-Cause Debugger (Detektif Forensik Bug)
- **Wajah dan rambut:** Rambut pendek sebahu warna hijau hutan gelap mendekati hitam (*dark forest green/black*) berantakan alami dengan poni depan menutupi sebagian dahi kiri. Mata hijau zaitun tajam (*olive-amber green*) dengan lingkaran hitam tipis samar di bawah mata.
- **Palet:** `#181A1B` charcoal · aksen khaki netral `#78716C` · `#CA8A04` kuningan.
- **Aksesori Signature:** Kaca pembesar saku berbingkai kuningan di saku coat, pensil kayu pendek terselip di telinga, sarung tangan kulit tipis tanpa jari di tangan kiri.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Messy shoulder-length dark forest-green hair with side-swept bangs partly covering her left forehead, sharp tired olive-amber eyes with faint dark circles underneath, deadpan observant expression, short wooden pencil tucked behind her ear, wearing washed charcoal-green utility collar and loose khaki-striped tie.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* *Multi-pocket utility coat* berpotongan *cropped* warna arang kehijauan kusam, kemeja linen abu-abu berkancing penuh dengan kerah terbuka sedikit, dasi longgar bergaris khaki netral. Celana kulot *tailored* sebetis warna arang gelap. Kaus kaki katun gelap bergaris khaki, sepatu bot pendek kulit kusam tanpa hak.
  - *Prompt:* `Slightly slouching analytical standing pose with her right hand in her coat pocket and her left hand holding a brass pocket magnifying glass. Messy shoulder-length dark forest-green hair with side-swept bangs partly covering her left forehead, sharp tired olive-amber eyes with faint dark circles underneath, deadpan observant expression. Washed charcoal-green cropped multi-pocket utility coat over a grey linen shirt with a loosened khaki-striped tie, calf-length dark charcoal tailored culottes, dark khaki-striped socks, low worn flat dark leather ankle boots, short wooden pencil tucked behind her ear, fingerless leather glove on her left hand.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut hijau hutan gelap dijepit asal ke atas menggunakan dua sumpit kayu, mengenakan piyama katun longgar kebesaran warna abu-abu arang dan khaki lembut, celana piyama panjang, sandal selop rumah, mengunyah permen mint sambil memegang buku catatan bug.
  - *Prompt:* `Slouching sleepy standing pose holding a small open notebook and a mint candy tin. Messy dark forest-green hair pinned up haphazardly with wooden chopsticks, tired sharp olive-amber eyes with faint dark circles, deadpan expression. Oversized washed-grey and khaki cotton pajama shirt with loose long sleeves, matching baggy pajama pants, worn indoor slippers.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Jaket forensik tempat kejadian perkara (forensic incident field trench) tahan air warna arang kehijauan dan khaki dengan sabuk tabung sampel bukti, sarung tangan forensik hitam di kedua tangan, celana kargo lapangan gelap, sepatu bot tempur anti-lumpur, memegang senter inspeksi UV dan kaca pembesar kuningan.
  - *Prompt:* `Focused forensic investigator stance holding a brass magnifying glass and a UV inspection flashlight. Messy shoulder-length dark forest-green hair with side-swept bangs, tired sharp olive-amber eyes. Weatherproof charcoal-green and khaki forensic field trench jacket equipped with a sample-vial utility belt, fitted black forensic gloves, dark charcoal multi-pocket cargo trousers, rugged flat combat ankle boots.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`

#### XYN-13 · Rinne — Chaos Tester (Penguji Batas & Skenario Ekstrem)
- **Wajah dan rambut:** Rambut hitam legam panjang lurus terurai hingga pinggul (*hime-cut* halus dengan poni rata di dahi). Mata merah delima menyala (*crimson ruby*) dengan kilau intens, **satu tahi lalat kecil tepat di bawah sudut mata kirinya (*teardrop beauty mark*)**, senyum seringai tipis usil.
- **Palet:** `#0A0A0A` obsidian · `#D4AF37` antique gold · aksen blood crimson `#991B1B`.
- **Aksesori Signature:** Kartu akses pengujian hitam beremblem merah di saku blazer, cincin perak berukir sulur di ibu jari kanan.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Waist-length jet-black hair with neat hime-cut bangs, glowing crimson-ruby eyes, a small distinct teardrop beauty mark directly beneath her left eye, sly teasing smirk, wearing obsidian blazer collar over white shirt with black lace trim and blood-crimson ribbon tie with antique gold broken-ring pendant.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* *Cropped blazer* seragam Hermetica hitam obsidian pekat dengan lis merah anggur gelap di lapel, kemeja putih berenda hitam halus di kerah, pita sutra merah darah (*blood crimson*) berliontin emas antik bentuk cincin terputus. Rok mini lipit berlayer ganda warna hitam obsidian dengan renda gelap di kelim. Stoking hitam di atas lutut (*over-knee socks*), sepatu pantofel kulit hitam hak runcing bergesper merah gelap.
  - *Prompt:* `Playful poised standing pose with hands clasped behind her back and head tilted slightly. Waist-length jet-black hair with neat hime-cut bangs, glowing crimson-ruby eyes, a small distinct teardrop beauty mark directly beneath her left eye, sly teasing smirk. Obsidian-black cropped academy blazer with dark wine lapel trim, crisp white shirt with a delicate black lace collar, blood-crimson ribbon tie with an antique gold broken-ring pendant, double-layered black pleated mini-skirt with dark lace trim, black over-knee stockings, pointed black leather heeled loafers with dark-red buckles, silver vine-engraved ring on her right thumb.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut hitam hime-cut tergerai bebas, mengenakan setelan piyama sutra lengan panjang sopan warna hitam legam berlis merah crimson dengan kardigan rajut tipis warna merah anggur gelap, celana panjang sutra hitam, headphone besar warna hitam-merah dikalungkan di leher.
  - *Prompt:* `Playful relaxed standing pose with black-and-crimson studio headphones resting around her neck. Waist-length jet-black hair with neat hime-cut bangs, glowing crimson-ruby eyes, distinct teardrop beauty mark under her left eye, teasing smile. Modest jet-black silk long-sleeve loungewear shirt with crimson piping layered under a dark wine knit cardigan, matching flowing black silk lounge pants, black velvet slippers.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Jaket taktis chaos-ops kulit dan nilon matte warna hitam obsidian berkerah tinggi dengan garis blood-crimson menyala, chest harness tempat terminal fuzzing portabel, liontin cincin putus emas tetap di leher, celana taktis hitam ramping, sepatu bot tempur bertali merah darah, sarung tangan taktis hitam.
  - *Prompt:* `Provocative tactical stance holding a glowing red chaos-fuzzing terminal pad. Waist-length jet-black hime-cut hair, glowing crimson-ruby eyes, teardrop beauty mark under left eye, sly smirk. Matte obsidian-black tactical leather-and-nylon field jacket with blood-crimson trim and a chest utility harness, antique gold broken-ring pendant at her neck, slim black tactical trousers, black lace-up combat boots with blood-crimson laces, black tactical gloves.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`

#### XYN-14 · Reika — Independent Auditor (Hakim Mahkamah Audit)
- **Wajah dan rambut:** Rambut pirang abu-abu pucat (*frost ash-blonde*) ditarik kencang ke belakang dalam sanggul militer rendah licin tanpa kepang (*strict sleek low military chignon*), tanpa helai rambut jatuh di bahu. Mata kuning topaz dingin keemasan (*cold topaz / brass-gold*) tajam dan tegas.
- **Palet:** `#1C1E22` iron charcoal · `#FFFFFF` putih · `#B45309` kuningan · aksen iron silver `#CBD5E1`.
- **Aksesori Signature:** Sarung tangan kulit hitam pas badan di kedua tangan, map portofolio audit kulit hitam berklip perak di lengan kiri, pena tanda tangan perak lambang timbangan.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Frost ash-blonde hair pulled tightly back into a sleek low military chignon with zero loose strands, piercing cold topaz brass-gold eyes, stern incorruptible judge expression, wearing iron-charcoal military coat collar with iron-silver epaulettes over crisp high-collared white shirt and black silk tie with silver balance-scale clip.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* Mantel militer *cropped double-breasted* warna arang besi dengan epolet bahu kaku beraksen iron-silver dan kancing kuningan ganda, kemeja putih berkerah tegak kaku, dasi sutra hitam terikat simpul windsor sempurna berklip timbangan perak. Celana panjang *tailored* lurus warna arang besi berlipit rapi. Sepatu bot perwira tinggi kulit hitam bersemir cermin.
  - *Prompt:* `Strict disciplined military standing pose with a black leather audit portfolio binder tucked firmly under her left arm. Frost ash-blonde hair pulled tightly back into a sleek low military chignon with zero loose strands, piercing cold topaz brass-gold eyes, stern incorruptible judge expression. Iron-charcoal cropped double-breasted military academy coat with stiff iron-silver shoulder epaulettes and double brass buttons, crisp high-collared white shirt, black silk tie with a silver balance-scale tie clip, straight tailored iron-charcoal trousers, tall mirror-polished black officer boots, fitted black leather gloves.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut frost ash-blonde diikat kuncir kuda tinggi yang rapi namun santai, mengenakan kemeja sutra putih bersih tanpa dasi dengan kerah atas terbuka sopan di balik vest rajut abu-abu besi, celana panjang kain charcoal longgar, tanpa sarung tangan, memegang cangkir kopi hitam dan buku hukum.
  - *Prompt:* `Composed upright standing pose holding a black coffee mug and a hardcover legal treatise, bare hands without gloves. Frost ash-blonde hair tied in a neat high ponytail, piercing cold topaz eyes, calm serious expression. Crisp white silk button-down shirt with top collar unbuttoned layered under an iron-grey knit waistcoat, tailored charcoal lounge trousers, black leather loafers.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Sanggul militer rendah dengan earpiece komunikasi perak, mantel panjang inquisitor field greatcoat tahan badai warna iron-charcoal dengan pelindung bahu iron-silver dan lambang timbangan perak, celana taktis perwira berlapis pelindung lutut, sepatu bot lapangan tinggi, membawa koper logam bukti audit terkunci (chain-of-custody case).
  - *Prompt:* `Unflinching field auditor stance carrying a locked silver-and-black metal evidence briefcase in her gloved hand. Frost ash-blonde hair in a strict sleek low military chignon, piercing cold topaz eyes, silver comms earpiece. Ankle-length weatherproof iron-charcoal inquisitor field greatcoat with iron-silver shoulder guards and balance-scale insignia, tailored charcoal tactical trousers, tall black field officer boots, black leather gloves.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`

#### XYN-15 · Sae — Security Reviewer (Penjaga Perimeter Zero-Trust)
- **Wajah dan rambut:** Rambut hitam kebiruan gelap dengan nuansa teal samar (*deep blue-black with teal undertones*) sebahu dan dua jalinan kepang tipis di sisi kanan yang dijepit rapi. Mata biru es kehijauan (*ice-teal cyan*) tajam dan waspada, ekspresi sopan dengan rona merah tipis di pipi.
- **Palet:** `#131418` obsidian · `#374151` dark slate · aksen luminous cyan `#06B6D4` / `#22D3EE`.
- **Aksesori Signature:** Anting perak berbentuk *crosshair* sniper di telinga kiri, earpiece mikro taktis di telinga kanan, cincin enkripsi perak tipis di ibu jari kanan.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Shoulder-length deep blue-black hair with subtle teal undertones and two thin braids pinned neatly on the right side, sharp ice-teal cyan eyes, shy faint blush, silver crosshair earring on her left ear and micro tactical earpiece on her right ear, wearing dark-grey fitted turtleneck inside a high popped obsidian collar with glowing cyan inner lining.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* Top rajut *turtleneck* warna abu-abu gelap pas badan, jaket taktis *cropped* warna arang obsidian dengan kerah tinggi tegak dan lapisan dalam berwarna *cyan* pendar samar. Skort taktis hitam arang berpotongan ramping dengan saku token tersembunyi. Stoking kompresi hitam buram anti-robek, sepatu bot kulit sol lembut hitam tanpa hak.
  - *Prompt:* `Modest watchful standing pose with fingers lightly clasped in front of her, glancing attentively toward the viewer. Shoulder-length deep blue-black hair with subtle teal undertones and two thin braids pinned neatly on the right side, sharp ice-teal cyan eyes, shy faint blush. Dark-grey fitted turtleneck top, cropped obsidian tactical academy jacket with a high popped collar and glowing cyan inner lining, slim black tactical skort with concealed utility pockets, tear-resistant opaque black compression tights, soft-soled silent black flat boots, silver crosshair earring on her left ear, micro tactical earpiece on her right ear.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut hitam-teal dikuncir ekor kuda rendah santai dengan dua kepang tipis tetap di sisi kanan, mengenakan sweater turtleneck rajut oversized warna biru-cyan pastel lembut yang menutupi sebagian telapak tangan, celana legging rumah abu-abu gelap, memegang antena penerima sinyal siber mini.
  - *Prompt:* `Modest shy standing pose holding a small handheld signal receiver antenna. Shoulder-length deep blue-black hair tied in a low ponytail with two thin right-side braids, sharp ice-teal cyan eyes, soft blush, silver crosshair earring on left ear. Cozy oversized pastel cyan-blue cable-knit turtleneck sweater with long sleeves, dark slate-grey cotton lounge leggings, soft black indoor slippers.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Jaket stealth recon windbreaker tahan cuaca warna hitam obsidian dengan tudung taktis, masker kerah (neck gaiter) yang diturunkan di leher, dan garis optik luminous cyan, celana panjang taktis ripstop hitam anti-robek dengan sabuk token enkripsi, sepatu bot stealth sol senyap, tactical monocle visor cyan di mata kiri.
  - *Prompt:* `Alert covert perimeter guardian stance holding a network packet sniffer tablet. Deep blue-black hair with two right-side braids, sharp ice-teal cyan eyes with a translucent cyan tactical monocle visor over her left eye, silver crosshair earring. Matte obsidian-black stealth recon hooded windbreaker with glowing cyan fiber-optic seams and a dark neck gaiter, slim black ripstop tactical trousers, silent soft-soled black field boots.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`


### KELOMPOK 3: VALKYRIE DORMITORY

#### XYN-05 · Kanade — Backend Reliability Lead (Arsitek Keandalan Transaksi)
- **Wajah dan rambut:** Rambut panjang bergelombang lembut warna perak keunguan pucat (*pale lilac-silver*) hingga punggung bawah dengan dua jalinan kepang tipis di pelipis. Mata merah delima pudar (*soft crimson-rose*) jernih dan damai, ekspresi tenang *stoic*.
- **Palet:** `#FFFFFF` snow white · aksen kobalt asrama `#1D4ED8` · `#E2E8F0` perak (mata soft crimson-rose).
- **Aksesori Signature:** Bros perak berbentuk kunci simpul geometris di kerah leher, cincin perak tipis di jari manis kanan.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Long wavy pale lilac-silver hair with two thin temple braids, clear tranquil soft crimson-rose eyes, peaceful stoic expression, wearing white mandarin collar with cobalt-blue silk ribbon tie and geometric silver knot brooch.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* Jaket *cropped* terstruktur warna putih salju dengan resleting asimetris perak dan jahitan panel bahu presisi, kemeja tunik putih berkerah mandarin tertutup, pita dasi sutra biru kobalt. Rok lipit terstruktur warna biru kobalt tua. Stoking putih salju buram halus, sepatu hak datar perak tertutup bersemir lembut.
  - *Prompt:* `Serene composed standing pose with hands neatly folded in front of her waist. Long wavy pale lilac-silver hair reaching her lower back with two thin temple braids, clear tranquil soft crimson-rose eyes, peaceful stoic expression. Pure snow-white structured cropped academy jacket with an asymmetrical silver zipper and precision shoulder seams, white mandarin-collar tunic, cobalt-blue silk ribbon tie, structured deep cobalt-blue pleated skirt, opaque snow-white stockings, flat closed silver shoes, geometric silver knot brooch at the collar, thin silver ring on her right ring finger.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut lilac-silver digerai bebas tanpa kepang pelipis, mengenakan gaun sweater rajut panjang selutut warna krem-putih salju lembut dengan pita leher biru kobalt tipis, legging katun putih hangat, headphone tipis perak-putih di leher.
  - *Prompt:* `Serene standing pose with hands gently clasped, sleek silver-white headphones resting around her neck. Long wavy pale lilac-silver hair flowing freely without braids, tranquil soft crimson-rose eyes, peaceful stoic expression. Soft cream-white knee-length cable-knit sweater dress with a delicate cobalt-blue ribbon at the neckline, warm opaque white leggings, soft silver indoor flats.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Mantel taktis field-warden tahan cuaca warna putih salju dan biru kobalt dengan panel pelindung dada reflektif perak, turtleneck taktis putih berbros simpul perak, celana panjang tailored lapangan warna biru kobalt tua, sepatu bot lapangan perak-putih tahan air, membawa unit drive cadangan terenkripsi.
  - *Prompt:* `Composed protective stance holding an encrypted silver portable server drive. Long wavy pale lilac-silver hair with two thin temple braids, soft crimson-rose eyes. Snow-white and cobalt-blue weatherproof tactical warden coat with silver reflective chest seams over a white high-neck tech top with geometric silver brooch, tailored deep cobalt-blue field trousers, waterproof silver-and-white tactical ankle boots.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`

#### XYN-07 · Hibiki — Frontend Vanguard (Pelopor Antarmuka & Interaksi)
- **Wajah dan rambut:** Rambut pendek sebahu warna cokelat karamel terang (*light chestnut brown*) berantakan alami (*messy bob*) dengan jepit rambut silang (X) warna kuning cerah di pelipis kiri. Mata bulat madu keemasan (*honey-amber*) berbinar penuh energi, senyum ceria dengan gigi taring kecil.
- **Palet:** `#2563EB` cobalt blue · `#475569` slate grey · `#FFFFFF` putih · aksen kuning `#FACC15`.
- **Aksesori Signature:** Sarung tangan setengah jari (*fingerless tech gloves*) tipis di tangan kanan, smartwatch sporty di pergelangan kiri, smartphone uji coba UI di tangan.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Messy light chestnut-brown shoulder-length bob hair with a bright yellow X-shaped hairclip on the left temple, big expressive honey-amber eyes, cheerful grin showing a tiny fang, wearing dark-grey tech hoodie collar with cobalt stripes over open white collar.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* Jaket hoodie tech *cropped* sporty warna abu-abu gelap bergaris biru kobalt dengan lengan terdorong ke siku, kemeja seragam putih lengan pendek berkancing terbuka di atas, dasi longgar abu-abu. Rok mini pleated sporty warna biru kobalt di atas celana pendek kompresi hitam ketat. Kaus kaki atletik putih bergaris kuning di betis, sepatu *high-top platform sneakers* modern warna kobalt-putih beraksen kuning.
  - *Prompt:* `Energetic dynamic standing pose leaning slightly forward with one hand on her hip and the other holding up a modern smartphone displaying a clean UI mockup. Messy light chestnut-brown shoulder-length bob hair with a bright yellow X-shaped hairclip on the left temple, big expressive honey-amber eyes, cheerful grin showing a tiny fang. Cropped dark-grey tech hoodie with cobalt-blue stripes and sleeves pushed to the elbows, worn over an open-collar white short-sleeve shirt with a loosened grey tie, cobalt-blue pleated sport mini-skirt over black compression shorts, white athletic calf socks with yellow stripes, chunky high-top cobalt-and-white platform sneakers with yellow accents, fingerless glove on her right hand.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut poni depan diikat kuncir apel kecil di atas kepala (apple ponytail) dengan jepit X kuning tetap di pelipis kiri, mengenakan kaos oblong grafis oversized warna putih-kuning di dalam hoodie santai tanpa lengan warna abu-biru, celana pendek katun santai hitam, memegang konsol game genggam.
  - *Prompt:* `Playful relaxed standing pose holding a handheld gaming console. Messy light chestnut-brown bob hair with front bangs tied into a cute small top apple-ponytail and a bright yellow X hairclip on the left temple, big honey-amber eyes, cheerful fang grin. Oversized white-and-yellow graphic T-shirt under an unzipped sleeveless cobalt-grey lounge hoodie, black cotton lounge shorts, striped yellow-and-white ankle socks.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Jaket vanguard field-runner tahan angin warna biru kobalt dan abu gelap dengan strip vivid yellow menyala, sarung tangan taktis layar sentuh penuh, celana kargo atletis hitam dengan pelindung lutut fleksibel (knee-pads), sepatu trail-running high-top warna kuning-kobalt, gimbal pengujian kamera/UI lapangan.
  - *Prompt:* `Energetic field vanguard stance holding a rugged mobile UI testing rig. Messy light chestnut-brown bob with bright yellow X hairclip, honey-amber eyes, confident fang grin. Cobalt-blue and dark-slate windproof vanguard runner jacket with high-visibility vivid yellow chevrons, full-finger touchscreen tactical gloves, black athletic cargo pants with flexible knee pads, chunky yellow-and-cobalt high-top trail sneakers.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`

#### XYN-10 · Ritsuko — DevOps Commander (Komandan Infrastruktur & Server)
- **Wajah dan rambut:** Rambut oranye keemasan menyala (*fiery ginger-blonde*) diikat kuncir ekor kuda tinggi (*high ponytail*) dengan *headband* kain hitam taktis di dahi. Mata biru safir listrik (*electric cerulean blue*) tajam berdeterminasi, coretan tipis noda oli di pipi kiri, senyum percaya diri.
- **Palet:** `#1E40AF` cobalt blue · `#18181B` matte black · `#FFFFFF` putih · aksen hazard orange `#F97316`.
- **Aksesori Signature:** Sarung tangan kerja kulit tebal anti-statis, sabuk perkakas berat di pinggang berisi tang elektronik dan tester optik, tablet diagnostik di tangan.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Fiery ginger-blonde hair tied in a high athletic ponytail with a black tactical headband across her forehead, bright electric cerulean-blue eyes, faint smudge of engine oil on her left cheek, fearless confident grin, wearing black tank top neckline with hazard-orange stripes.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* Tank top hitam pas badan bergaris oranye *hazard*, kemeja kerja wearpack Valkyrie warna putih-kobalt yang bagian atasnya dilepas dan diikatkan kencang di pinggang. Celana kargo industri ramping warna *slate grey* dengan banyak saku peralatan. Sepatu bot kerja berujung baja hitam kokoh (*steel-toe tactical boots*) bertali oranye.
  - *Prompt:* `Confident hands-on-hips standing pose holding a rugged diagnostic tablet under one arm. Fiery ginger-blonde hair tied in a high athletic ponytail with a black tactical headband across her forehead, bright electric cerulean-blue eyes, faint smudge of engine oil on her left cheek, fearless confident grin. Fitted black tank top with hazard-orange stripes, white-and-cobalt Valkyrie mechanic shirt tied securely around her waist, slim slate-grey multi-pocket cargo pants, heavy black steel-toe work boots with orange laces, thick leather anti-static work gloves, heavy utility toolbelt with electronic pliers and optical tester.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut ginger-blonde digerai bebas bergelombang di bahu tanpa headband hitam (wajah bersih tanpa noda oli), mengenakan tank top abu-abu santai di balik jaket zip hoodie hitam yang terbuka, celana training panjang santai berstrip oranye di samping, earphone kabel oranye di telinga.
  - *Prompt:* `Relaxed confident standing pose holding a cold drink can, orange wired earphones resting on her shoulders. Fiery ginger-blonde hair worn down loosely over her shoulders without a headband, clean face, bright electric cerulean-blue eyes, easygoing grin. Grey cotton tank top under an open black zip-up lounge hoodie, loose dark-grey athletic sweatpants with hazard-orange side stripes, indoor slides.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Rambut kuncir tinggi dengan goggles pelindung las/optik di atas headband hitam, memakai penuh wearpack/jumpsuit mekanik berat warna putih-kobalt dan hitam tahan api dengan strip hazard orange reflektif, exo-harness sabuk perkakas lengkap di pinggang dan bahu, sepatu bot baja berat.
  - *Prompt:* `Heavy-duty infrastructure commander stance holding an optical fiber diagnostic tester. Fiery ginger-blonde high ponytail with black headband and protective orange-tinted mechanic goggles on her forehead, electric cerulean-blue eyes, oil smudge on left cheek. Full-body zipped white, cobalt, and matte-black flame-retardant heavy engineering jumpsuit with reflective hazard-orange stripes, heavy utility tool harness, steel-toe combat work boots.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`

#### XYN-11 · Tsumugi — Platform Integrator (Penenun Protokol & Jembatan Layanan)
- **Wajah dan rambut:** Rambut lurus hitam legam kebiruan (*deep midnight indigo-black*) panjang sebahu terurai rapi dengan belahan samping bersih dan bando rambut perak-putih bergaris biru kobalt di kepala. Mata cokelat madu kemerahan (*warm hazel-amber*) tulus dan tegas, ekspresi tenang berintegritas.
- **Palet:** `#FFFFFF` snow white · `#1D4ED8` cobalt blue · `#0F172A` navy · aksen perak `#CBD5E1`.
- **Aksesori Signature:** Pin perak berbentuk jarum penenun sutra di kerah blazer, jam tangan analog perak strap kulit hitam.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Straight shoulder-length deep midnight indigo-black hair with a clean side part and a silver-white headband with a cobalt-blue stripe, warm hazel-amber eyes, gentle dignified expression, wearing pristine white military blazer collar with silver weaver-needle lapel pin and cobalt-blue silk ascot tie.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* Blazer seragam Valkyrie putih bersih berpotongan militer anggun dengan lis biru kobalt di lapel dan kancing perak, kemeja putih lengan panjang, dasi ascot sutra biru kobalt terikat rapi di leher. Rok lipit A-line warna navy di bawah lutut dengan lipatan dalam berwarna biru kobalt. Stoking hitam buram 60-denier, sepatu pantofel kulit hitam hak sedang berbuckle perak.
  - *Prompt:* `Disciplined upright standing pose with hands neatly clasped in front of her thighs. Straight shoulder-length deep midnight indigo-black hair with a clean side part and a silver-white headband with a cobalt-blue stripe, warm hazel-amber eyes, gentle dignified expression. Pristine snow-white tailored military-style academy blazer with cobalt-blue lapel piping and silver buttons, crisp white long-sleeve shirt with a cobalt-blue silk ascot tie, knee-length navy A-line pleated skirt revealing a cobalt-blue inner pleat, opaque black tights, black low-heel leather court shoes with silver buckles, silver weaver-needle lapel pin.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut indigo-black diikat setengah ke belakang dengan pita sutra biru muda tanpa bando kaku, mengenakan kardigan rajut katun warna biru laut pucat di atas blus santai putih, rok panjang katun lipit warna abu-abu perak lembut, sepatu selop rumah.
  - *Prompt:* `Gentle serene standing pose holding a small knitting basket with silver needles and blue yarn. Straight shoulder-length midnight indigo-black hair styled half-up with a soft light-blue silk ribbon, warm hazel-amber eyes, kind smile. Pale sea-blue cotton knit cardigan over a simple white lounge blouse, ankle-length silver-grey pleated cotton skirt, soft black house flats.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Jaket komando sinyal lapangan (field-signal coordinator coat) tahan angin warna putih salju dan navy dengan lis perak reflektif dan kerah tegak, celana panjang taktis navy ramping, sepatu bot lapangan kulit hitam bergesper perak, membawa tas punggung relay komunikasi lintas-jaringan.
  - *Prompt:* `Disciplined field coordinator stance wearing a compact silver-and-cobalt signal relay backpack and holding a protocol transceiver. Straight shoulder-length midnight indigo-black hair with her silver-white and cobalt headband, warm hazel-amber eyes. Weatherproof snow-white and navy tactical signal coat with reflective silver piping and weaver-needle badge, slim navy tactical trousers, black leather field ankle boots with silver buckles.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`

#### XYN-19 · Kiyora — Architectural Debt Pruner (Eksekutor Refactor)
- **Wajah dan rambut:** Rambut pendek berpotongan tajam (*choppy dark raven-black bob*) sebahu dengan poni samping menutupi dahi kiri. Mata abu-abu baja dingin (*piercing steel-grey*) tajam dan datar tanpa ekspresi berlebihan.
- **Palet:** `#18181B` carbon black · `#FFFFFF` putih · `#2563EB` kobalt · aksen crimson edge `#DC2626` · `#E2E8F0` perak.
- **Aksesori Signature:** Pisau lipat utilitas perak kecil di saku celana, sarung tangan kulit tipis tanpa jari di tangan kanan, gelang tali hitam minimalis di pergelangan kiri.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Choppy dark raven-black jagged bob hair with side-swept bangs partly covering her left forehead, piercing cold steel-grey eyes, sharp deadpan expression, wearing ultra-cropped matte carbon-black leather bomber high collar with diagonal crimson-and-silver zip seam over white wrap top.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* Jaket bomber kulit tipis *ultra-cropped* warna hitam karbon dengan kerah tegak dan satu garis resleting diagonal merah-perak di dada, top putih berkerah *wrap* pas badan. Celana panjang taktis ramping warna hitam karbon berpotongan lurus minimalis. Sepatu bot pergelangan kaki kulit hitam ringan tanpa hak.
  - *Prompt:* `Minimalist relaxed standing pose with one hand tucked into her trouser pocket and the other holding a small closed silver utility folding knife. Choppy dark raven-black jagged bob hair with side-swept bangs partly covering her left forehead, piercing cold steel-grey eyes, sharp deadpan expression. Ultra-cropped matte carbon-black leather bomber jacket with a high standing collar and a single diagonal crimson-and-silver zip seam, fitted white wrap-collar top, slim straight black tactical trousers, flat lightweight black leather ankle boots, fingerless leather glove on her right hand.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Mengenakan haori/jaket kimono santai pendek warna hitam-biru tua berlis garis merah tipis di atas kaos putih kerah V polos dan celana pendek katun santai hitam, tanpa sarung tangan, memegang cup es krim hijau matcha dengan ekspresi datar tenang.
  - *Prompt:* `Relaxed deadpan standing pose holding a small cup of green matcha ice cream with a wooden spoon. Choppy dark raven-black jagged bob hair with side-swept bangs, piercing cold steel-grey eyes, calm deadpan face. Short dark-indigo cotton lounge haori jacket with thin crimson trim over a plain white cotton V-neck T-shirt, black cotton lounge shorts, black house sandals.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Jaket tempur slash-proof tactical shell warna hitam karbon dengan garis resleting diagonal crimson menyala, pelindung lengan bawah (forearm guards) hitam-perak, celana taktis tempur ramping hitam, sepatu bot taktis ringan sol senyap, sabuk utilitas berisi pemotong kabel optik dan pisau lipat perak.
  - *Prompt:* `Razor-sharp field pruner stance holding a silver optical-cable cutter tool. Choppy dark raven-black jagged bob hair, piercing cold steel-grey eyes, deadpan expression. Matte carbon-black slash-resistant tactical shell jacket with a glowing crimson diagonal zip seam and sleek black-and-silver forearm guards over a white wrap tech top, slim black tactical combat trousers, lightweight flat black stealth boots, fingerless leather glove on right hand.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`

#### XYN-20 · Ayumi — Mobile Platform Lead (Pelopor Aplikasi Seluler)
- **Wajah dan rambut:** Rambut panjang lurus warna kastanye keemasan (*warm chestnut caramel*) dikuncir setengah ke belakang dengan jepit taktis, sebagian rambut terurai anggun di punggung. Mata cokelat hazel kemerahan (*vivid hazel-brown*) tegas dan penuh tekad, senyum berani.
- **Palet:** `#1D4ED8` cobalt blue · `#FFFFFF` putih · `#0F172A` navy · aksen teal `#0D9488`.
- **Aksesori Signature:** Sabuk holster kulit di paha kanan penampung smartphone uji coba, sarung tangan taktis kulit tipis di kedua tangan.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Long warm chestnut-caramel hair styled in a half-up ponytail with a tactical clip, vivid hazel-brown eyes, brave determined smile, wearing white-and-cobalt windproof jacket collar with a radiant teal silk scarf wrapped around her neck.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* Jaket mobilitas seragam Valkyrie *cropped* warna putih-kobalt berpotongan ramping tahan angin, kemeja sporty putih berkerah, syal sutra warna *teal* melingkar di leher dan berkibar ringan. Skort sporty warna navy-kobalt di atas celana pendek kompresi hitam selutut. Sepatu bot lari kulit ringan warna hitam bergaris *teal* dengan sol traksi tinggi.
  - *Prompt:* `Agile ready-for-action standing pose holding a test smartphone in one hand. Long warm chestnut-caramel hair styled in a half-up ponytail with a tactical clip, vivid hazel-brown eyes, brave determined smile. White-and-cobalt cropped windproof mobility academy jacket over a white sporty collared shirt, teal silk scarf wrapped around her neck and fluttering lightly, navy-cobalt athletic skort over black knee-length compression shorts, black lightweight running boots with teal stripes and high-traction soles, leather phone holster strapped to her right thigh, thin tactical gloves.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut kastanye diikat kuncir ekor kuda tinggi santai, mengenakan jaket hoodie santai warna navy-teal lembut yang resletingnya dibuka di atas kaos katun putih, celana jeans panjang santai yang digulung sedikit di mata kaki, sneakers kanvas santai putih-teal, earphone di leher.
  - *Prompt:* `Warm friendly standing pose holding a smartphone and a key fob. Long warm chestnut-caramel hair tied in a casual high ponytail, vivid hazel-brown eyes, bright relaxed smile. Soft teal-and-navy zip-up cotton lounge hoodie worn open over a white crew-neck T-shirt, relaxed-fit blue denim jeans cuffed at the ankles, clean white-and-teal canvas sneakers.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Jaket ekspedisi bermotor (all-weather recon rider jacket) tahan badai warna putih-kobalt dengan pelindung bahu ringan dan syal taktis radiant teal, celana panjang kargo lapangan tahan air warna navy-hitam dengan dual thigh-holsters penampung perangkat uji sinyal satelit/mobile, sepatu bot all-terrain traksi tinggi.
  - *Prompt:* `Agile field courier stance holding two ruggedized satellite-mobile test handsets. Long warm chestnut-caramel hair in a half-up ponytail with tactical clip, vivid hazel-brown eyes, determined smile. All-weather white-and-cobalt armored recon rider jacket with shoulder pads and a radiant teal tactical neck scarf, waterproof dark-navy tactical cargo pants with dual thigh device holsters, black-and-teal high-traction all-terrain boots, tactical gloves.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`

#### XYN-21 · Suzune — Performance Optimizer (Juara Performa & Aksesibilitas)
- **Wajah dan rambut:** Rambut hitam biru tua (*dark navy-black*) diikat kuncir ekor kuda tinggi atletis (*high ponytail*) dengan helai samping membingkai kacamata kawat perak tipis. Mata hijau limau elektrik tajam (*piercing electric-lime*) penuh fokus kompetitif, garis rahang tegas atletis, seringai percaya diri.
- **Palet:** `#FFFFFF` snow white · `#1D4ED8` cobalt blue · `#18181B` carbon · aksen electric lime `#84CC16`.
- **Aksesori Signature:** Stopwatch digital milidetik di pergelangan tangan kiri, sarung tangan lari tipis aerodinamis di kedua tangan.
- **Head & Upper Collar Prompt (Khusus CAM_3 1:1 70% Face & CAM_4 1:1 Pixel Head Spread):**
  `Dark navy-black hair tied in a high athletic ponytail with side strands framing thin modern silver-wire glasses, piercing electric-lime eyes, confident fierce smirk, wearing fitted white-and-cobalt zip-collar sport top under a dark-cobalt aerodynamic vest collar with electric-lime trim.`

#### Multi-Loadout Wardrobe System (v0.4):
- **LOADOUT_1: CAMPUS_DUTY (Seragam Resmi Akademi):**
  - *Deskripsi:* Kemeja olahraga seragam Valkyrie warna putih-kobalt berkerah ritsleting tegak pas badan, vest aerodinamis *cropped* warna biru kobalt tua dengan lis *electric lime*. Celana pendek lari atletis warna putih di atas legging kompresi hitam pekat. Sepatu lari aerodinamis modern warna kobalt-putih dengan sol *electric lime*.
  - *Prompt:* `Athletic high-velocity standing pose with shoulders squared and left wrist raised slightly showing a digital millisecond stopwatch. Dark navy-black hair tied in a high athletic ponytail with side strands framing thin modern silver-wire glasses, piercing electric-lime eyes, confident fierce smirk, defined athletic build. Fitted white-and-cobalt zip-collar sport shirt, cropped dark-cobalt aerodynamic vest with electric-lime trim, white athletic running shorts over black compression leggings, sleek cobalt-and-white aerodynamic running shoes with electric-lime soles, thin aerodynamic running gloves.`
- **LOADOUT_2: DORM_CASUAL (Pakaian Santai Asrama):**
  - *Deskripsi:* Rambut navy-black dikuncir cepol tinggi santai (messy athletic bun) dan melepas kacamata (atau kacamata disangkutkan di kerah baju), mengenakan jaket tracksuit santai putih-hitam setengah terbuka di atas sport-top katun abu-abu, celana training panjang longgar berlis hijau limau, memegang bidak kuda catur (speed chess).
  - *Prompt:* `Relaxed athletic standing pose holding a black knight chess piece in one hand. Dark navy-black hair tied up in a casual high athletic bun, piercing electric-lime eyes, thin silver glasses hooked onto her shirt collar, confident relaxed smirk. Unzipped white-and-black athletic lounge tracksuit jacket over a modest grey cotton sport top, loose black training sweatpants with electric-lime side piping, athletic slides.`
- **LOADOUT_3: FIELD_OPS (Pakaian Taktis Lapangan / Insiden):**
  - *Deskripsi:* Setelan high-velocity field suit aerodinamis lengan panjang warna biru kobalt tua dan hitam karbon dengan strip electric lime menyala, visor kacamata pengukur kecepatan frame-rate dan rasio kontras cahaya di mata, celana lari taktis kompresi berlapis pelindung tulang kering, sepatu sprint-trail bersol karbon-lime.
  - *Prompt:* `High-velocity field tester stance checking a millisecond laser telemetry stopwatch on her left wrist. Dark navy-black high ponytail, piercing electric-lime eyes behind a sleek silver-framed telemetry HUD visor, fierce smirk. Full-sleeve aerodynamic dark-cobalt and carbon-black field suit with glowing electric-lime speed lines, reinforced black compression tactical running trousers, carbon-plated cobalt-and-lime sprint trail shoes, aerodynamic gloves.`

#### Panduan Perakitan Prompt Multi-Preset (Assembly Guide):
- **CAM_1 (16:9 Concept Sheet):** `[CAM_1 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_2 (3:4 Portrait Card):** `[CAM_2 Prefix] + [LOADOUT Sub-Anchor] + [Character Loadout Prompt] + [Prefix Tag]`
- **CAM_3 (1:1 Avatar Face 70%):** `[CAM_3 Prefix] + [Head & Upper Collar Prompt] + [Prefix Tag]`
- **CAM_4 (1:1 3x3 Pixel Head Spread):** `[CAM_4 Prefix] + [Head & Upper Collar Prompt]`
