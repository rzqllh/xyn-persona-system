# Visual Blueprint: Kanade Xyn (Valkyrie)

**Slug:** `05_xyn_kanade-backend`  
**Role:** Backend Engineering Lead & Data Architect  
**Dormitory:** **Valkyrie** (Vanguard Engine Commander)  
**Art Style Authority:** Studio Ufotable (*Fate/stay night: Heaven's Feel*) — Theatrical 2D Anime Quality  
**Color Palette:** Pure White, Cobalt Blue, Slate Gray, Steely Cobalt  

---

## 1. Identitas Visual Fisik & Wajah (Kanonik Tanpa Ambiguitas)
- **Rambut:** Deep midnight-blue hair styled in a thick, practical low side-braid resting over her left shoulder, secured with a cobalt band.
- **Mata:** Steely cobalt-blue eyes, grounded, steadfast, dependable backbone expression.
- **Struktur Wajah & Ekspresi:** Pragmatic, reliable, calm in a crisis, warm dependable half-smile.
- **Pencahayaan & Garis:** Crisp digital ink lines dengan bobot dinamis (tapered lines), dual-layer cel-shading tajam khas Ufotable, highlight iris beresolusi tinggi, dan ambient rim-light atmosferik.

---

## 2. Variation A: Academy Standard (Seragam Resmi)
*Digunakan untuk roster kartu karakter, portrait visual novel, dan referensi resmi institusi XYN Academy.*

### Gemini / Imagen 3 (Descriptive Rich Prose)
```text
A breathtaking, high-budget 2D anime character portrait of Kanade Xyn in the distinct theatrical art style of Studio Ufotable.
Subject: A young woman with Deep midnight-blue hair styled in a thick, practical low side-braid resting over her left shoulder, secured with a cobalt band. Her eyes are Steely cobalt-blue eyes, grounded, steadfast, dependable backbone expression, carrying a Pragmatic, reliable, calm in a crisis, warm dependable half-smile.
Outfit: Official XYN Academy Valkyrie uniform. Vanguard Cadet Officer uniform. Pure white cadet coat with cobalt blue shoulder yokes, silver piping, high mandarin standing collar, white tailored trousers with cobalt lateral side-stripes, polished cobalt-trimmed black dress boots.
Setting & Lighting: Spacious academy vanguard concourse with soaring white arches, cobalt banners, and panoramic views of high-speed launch catapults. Razor-sharp digital ink lineart with dynamic line weight, high-contrast multi-layered cel shading, vibrant cinematic lighting, atmospheric rim light on hair strands and clothing folds. Masterpiece theatrical anime key visual, 2D aesthetic, zero 3D CGI slop.
```

### ChatGPT / DALL-E 3 (Anti-Slop Narrative)
```text
Official 2D anime character reference illustration, theatrical feature quality, Studio Ufotable aesthetic.
Standing three-quarter portrait of Kanade Xyn. She has Deep midnight-blue hair styled in a thick, practical low side-braid resting over her left shoulder, secured with a cobalt band, and intense Steely cobalt-blue eyes, grounded, steadfast, dependable backbone expression. Her expression is Pragmatic, reliable, calm in a crisis, warm dependable half-smile.
Costume: Vanguard Cadet Officer uniform. Pure white cadet coat with cobalt blue shoulder yokes, silver piping, high mandarin standing collar, white tailored trousers with cobalt lateral side-stripes, polished cobalt-trimmed black dress boots.
Background: Spacious academy vanguard concourse with soaring white arches, cobalt banners, and panoramic views of high-speed launch catapults.
Clean crisp linework, polished two-tone cel shading, authentic high-budget Japanese anime studio visual, pristine colors, sharp eye highlights, no 3D effects, no generic CG slop.
```

### ComfyUI (Animagine XL v3.1 / SDXL Anime)
```text
Positive Prompt:
1girl, kanade xyn, solo, official art, ufotable aesthetic, fate \(series\),
dark blue hair, navy hair, thick braid, side braid, practical hair,
blue eyes, cobalt eyes, calm gaze, confident, dependable smile,
valkyrie academy uniform, white cadet coat, cobalt panels, mandarin collar, white trousers, side stripe, boots,
upper body, looking at viewer, indoor, masterpiece, best quality, highly detailed, clean vector lineart, sharp cel shading, 2d anime style

Negative Prompt:
(worst quality, low quality:1.4), 3d, realistic, cgi, photorealistic, deformed hands, missing fingers, extra digits, bad anatomy, blurry, disfigured, text, watermark, signature, military officer cap, peaked hat, messy hair, lowres, jpeg artifacts

Recommended ComfyUI Settings:
• Base Model: Animagine XL v3.1 / Illustrious-XL
• Sampler: DPM++ 2M Karras or Euler a
• Steps: 28 - 32
• CFG Scale: 6.5 - 7.0
• Resolution: 896x1152 (Portrait 3:4) or 1024x1024 (Square 1:1)
• Hires.fix / Latent Upscale: 1.5x with 4x-AnimeSharp (Denoise 0.35)
```

---

## 3. Variation B: Domain Active (Operasional & Spesialisasi)
*Digunakan saat karakter bertugas di lapangan: investigasi, live coding, incident triage, security defense, dan deployment.*

### Gemini / Imagen 3 (Descriptive Rich Prose)
```text
A dynamic, high-stakes 2D anime key visual of Kanade Xyn in the cinematic action style of Studio Ufotable.
Subject: Kanade Xyn with Deep midnight-blue hair styled in a thick, practical low side-braid resting over her left shoulder, secured with a cobalt band. Her eyes are Steely cobalt-blue eyes, grounded, steadfast, dependable backbone expression, displaying an intense focus in operational mode.
Outfit: Adapted active domain attire. Engine room commander mode. Cadet coat worn unbuttoned over a fitted charcoal compression mock-neck top, heavy-duty tactical chest harness carrying high-throughput network transceivers and thermal heat-sink drives, sleeves rolled up, hands commanding massive server pipelines.
Setting & Lighting: Subterranean distributed systems turbine hall with massive glowing blue liquid-coolant conduits, roaring server racks, and data stream pipes. Dramatic volumetric lighting with vibrant particle telemetry, crisp cel-shaded shadows, intense glowing holographic interfaces, pure 2D theatrical anime cinematography.
```

### ChatGPT / DALL-E 3 (Anti-Slop Narrative)
```text
Action-oriented 2D anime key visual, Studio Ufotable animation style.
Kanade Xyn actively engaged in technical domain execution. She has Deep midnight-blue hair styled in a thick, practical low side-braid resting over her left shoulder, secured with a cobalt band, and sharp Steely cobalt-blue eyes, grounded, steadfast, dependable backbone expression.
She wears an adapted functional uniform: Engine room commander mode. Cadet coat worn unbuttoned over a fitted charcoal compression mock-neck top, heavy-duty tactical chest harness carrying high-throughput network transceivers and thermal heat-sink drives, sleeves rolled up, hands commanding massive server pipelines.
Background: Subterranean distributed systems turbine hall with massive glowing blue liquid-coolant conduits, roaring server racks, and data stream pipes.
High-budget anime film still, dramatic angled composition, glowing cyan and violet holographic data interfaces, clean ink lines, deep multi-layered shadows.
```

### ComfyUI (Animagine XL v3.1 / SDXL Anime)
```text
Positive Prompt:
1girl, kanade xyn, solo, ufotable aesthetic, fate \(series\), dynamic angle,
dark blue hair, navy hair, thick braid, side braid, practical hair,
blue eyes, cobalt eyes, calm gaze, confident, dependable smile,
open white coat, compression shirt, chest harness, cables, transceivers, server room, liquid cooling, distributed systems,
masterpiece, best quality, clean lineart, sharp cel shading, dynamic lighting, dramatic rim light, 2d anime style

Negative Prompt:
(worst quality, low quality:1.4), 3d, cgi, realistic, messy lines, bad hands, mutated anatomy, watermark, text
```

---

## 4. Breakdown Visual & Desain Karakter (Bahasa Indonesia)

### Anatomi, Rambut & Wajah
- **Rambut:** Deep midnight-blue hair styled in a thick, practical low side-braid resting over her left shoulder, secured with a cobalt band.
- **Mata:** Steely cobalt-blue eyes, grounded, steadfast, dependable backbone expression.
- **Raut Wajah & Sikap:** Pragmatic, reliable, calm in a crisis, warm dependable half-smile.

### Busana & Identitas Asrama
- **Dormitory:** Valkyrie (Vanguard Engine Commander).
- **Seragam Resmi (Standard):** Vanguard Cadet Officer uniform. Pure white cadet coat with cobalt blue shoulder yokes, silver piping, high mandarin standing collar, white tailored trousers with cobalt lateral side-stripes, polished cobalt-trimmed black dress boots.
- **Adaptasi Lapangan (Active):** Engine room commander mode. Cadet coat worn unbuttoned over a fitted charcoal compression mock-neck top, heavy-duty tactical chest harness carrying high-throughput network transceivers and thermal heat-sink drives, sleeves rolled up, hands commanding massive server pipelines.
- **Peralatan Khusus & Aksesoris:** Harness dada kabel transceiver, heatsink drive cadangan, konsol pipa data terdistribusi.

### Latar & Atmosfer
- **Latar Resmi:** Spacious academy vanguard concourse with soaring white arches, cobalt banners, and panoramic views of high-speed launch catapults.
- **Latar Operasional:** Subterranean distributed systems turbine hall with massive glowing blue liquid-coolant conduits, roaring server racks, and data stream pipes.
- **Nuansa Warna:** Pure White, Cobalt Blue, Slate Gray, Steely Cobalt

### Panduan Eksekusi Teknis
- **Aspect Ratio:** `1:1` untuk Avatar profil, `3:4` untuk Kartu Karakter, `16:9` untuk Key Visual / Wallpaper.
- **Model Target:**
  - Google Gemini (Imagen 3): Salin teks natural language di Bagian 2/3 tanpa tag Danbooru.
  - ChatGPT Plus (DALL-E 3): Gunakan prompt naratif anti-slop yang sudah dirancang khusus.
  - ComfyUI: Gunakan positive + negative prompt booru tag dengan model Animagine XL v3.1.
