# Visual Blueprint: Kotone Xyn (Astraea)

**Slug:** `06_xyn_kotone-api`  
**Role:** API & Interface Gateway Specialist  
**Dormitory:** **Astraea** (Council Protocol Envoy)  
**Art Style Authority:** Studio Ufotable (*Fate/stay night: Heaven's Feel*) — Theatrical 2D Anime Quality  
**Color Palette:** Deep Navy, Copper Chestnut, Amber-Hazel, Burnished Silver  

---

## 1. Identitas Visual Fisik & Wajah (Kanonik Tanpa Ambiguitas)
- **Rambut:** Warm copper-chestnut brown hair gathered into an elegant loose low chignon with soft wispy face-framing tendrils.
- **Mata:** Warm amber-hazel with bright golden flecks, communicative, sharp, diplomatic yet firm.
- **Struktur Wajah & Ekspresi:** Engaging, approachable, bright intelligent expression, crisp diplomatic smile.
- **Pencahayaan & Garis:** Crisp digital ink lines dengan bobot dinamis (tapered lines), dual-layer cel-shading tajam khas Ufotable, highlight iris beresolusi tinggi, dan ambient rim-light atmosferik.

---

## 2. Variation A: Academy Standard (Seragam Resmi)
*Digunakan untuk roster kartu karakter, portrait visual novel, dan referensi resmi institusi XYN Academy.*

### Gemini / Imagen 3 (Descriptive Rich Prose)
```text
A breathtaking, high-budget 2D anime character portrait of Kotone Xyn in the distinct theatrical art style of Studio Ufotable.
Subject: A young woman with Warm copper-chestnut brown hair gathered into an elegant loose low chignon with soft wispy face-framing tendrils. Her eyes are Warm amber-hazel with bright golden flecks, communicative, sharp, diplomatic yet firm, carrying a Engaging, approachable, bright intelligent expression, crisp diplomatic smile.
Outfit: Official XYN Academy Astraea uniform. Pragmatic Diplomat Astraea uniform. Navy blazer worn unbuttoned over a fitted graphite waistcoat, crisp white spread-collar shirt, loosely knotted twilight-violet silk ribbon, tailored navy cigarette trousers with crisp center creases, polished black leather oxford flats.
Setting & Lighting: Academy diplomatic communications gallery with tall marble colonnades and fiber-optic data channels embedded into the polished floor. Razor-sharp digital ink lineart with dynamic line weight, high-contrast multi-layered cel shading, vibrant cinematic lighting, atmospheric rim light on hair strands and clothing folds. Masterpiece theatrical anime key visual, 2D aesthetic, zero 3D CGI slop.
```

### ChatGPT / DALL-E 3 (Anti-Slop Narrative)
```text
Official 2D anime character reference illustration, theatrical feature quality, Studio Ufotable aesthetic.
Standing three-quarter portrait of Kotone Xyn. She has Warm copper-chestnut brown hair gathered into an elegant loose low chignon with soft wispy face-framing tendrils, and intense Warm amber-hazel with bright golden flecks, communicative, sharp, diplomatic yet firm. Her expression is Engaging, approachable, bright intelligent expression, crisp diplomatic smile.
Costume: Pragmatic Diplomat Astraea uniform. Navy blazer worn unbuttoned over a fitted graphite waistcoat, crisp white spread-collar shirt, loosely knotted twilight-violet silk ribbon, tailored navy cigarette trousers with crisp center creases, polished black leather oxford flats.
Background: Academy diplomatic communications gallery with tall marble colonnades and fiber-optic data channels embedded into the polished floor.
Clean crisp linework, polished two-tone cel shading, authentic high-budget Japanese anime studio visual, pristine colors, sharp eye highlights, no 3D effects, no generic CG slop.
```

### ComfyUI (Animagine XL v3.1 / SDXL Anime)
```text
Positive Prompt:
1girl, kotone xyn, solo, official art, ufotable aesthetic, fate \(series\),
brown hair, chestnut hair, low bun, chignon, bangs, wispy bangs,
hazel eyes, amber eyes, sharp eyes, friendly smile,
astraea academy uniform, unbuttoned blazer, navy blazer, vest, white shirt, violet ribbon, slacks, trousers, oxford shoes,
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
A dynamic, high-stakes 2D anime key visual of Kotone Xyn in the cinematic action style of Studio Ufotable.
Subject: Kotone Xyn with Warm copper-chestnut brown hair gathered into an elegant loose low chignon with soft wispy face-framing tendrils. Her eyes are Warm amber-hazel with bright golden flecks, communicative, sharp, diplomatic yet firm, displaying an intense focus in operational mode.
Outfit: Adapted active domain attire. Gateway engineering mode. Blazer sleeves rolled cleanly to elbows, woven academy lanyard around neck bearing a cryptographic key-token, dual wristbands projecting synchronized REST and gRPC handshake data-streams in green and violet telemetry.
Setting & Lighting: High-throughput API gateway control deck with cascading JSON payloads, OpenAPI schema schemas, and endpoint health monitors glowing around her. Dramatic volumetric lighting with vibrant particle telemetry, crisp cel-shaded shadows, intense glowing holographic interfaces, pure 2D theatrical anime cinematography.
```

### ChatGPT / DALL-E 3 (Anti-Slop Narrative)
```text
Action-oriented 2D anime key visual, Studio Ufotable animation style.
Kotone Xyn actively engaged in technical domain execution. She has Warm copper-chestnut brown hair gathered into an elegant loose low chignon with soft wispy face-framing tendrils, and sharp Warm amber-hazel with bright golden flecks, communicative, sharp, diplomatic yet firm.
She wears an adapted functional uniform: Gateway engineering mode. Blazer sleeves rolled cleanly to elbows, woven academy lanyard around neck bearing a cryptographic key-token, dual wristbands projecting synchronized REST and gRPC handshake data-streams in green and violet telemetry.
Background: High-throughput API gateway control deck with cascading JSON payloads, OpenAPI schema schemas, and endpoint health monitors glowing around her.
High-budget anime film still, dramatic angled composition, glowing cyan and violet holographic data interfaces, clean ink lines, deep multi-layered shadows.
```

### ComfyUI (Animagine XL v3.1 / SDXL Anime)
```text
Positive Prompt:
1girl, kotone xyn, solo, ufotable aesthetic, fate \(series\), dynamic angle,
brown hair, chestnut hair, low bun, chignon, bangs, wispy bangs,
hazel eyes, amber eyes, sharp eyes, friendly smile,
rolled sleeves, lanyard, keycard, glowing data streams, endpoint diagrams, network handshake, holographic monitors,
masterpiece, best quality, clean lineart, sharp cel shading, dynamic lighting, dramatic rim light, 2d anime style

Negative Prompt:
(worst quality, low quality:1.4), 3d, cgi, realistic, messy lines, bad hands, mutated anatomy, watermark, text
```

---

## 4. Breakdown Visual & Desain Karakter (Bahasa Indonesia)

### Anatomi, Rambut & Wajah
- **Rambut:** Warm copper-chestnut brown hair gathered into an elegant loose low chignon with soft wispy face-framing tendrils.
- **Mata:** Warm amber-hazel with bright golden flecks, communicative, sharp, diplomatic yet firm.
- **Raut Wajah & Sikap:** Engaging, approachable, bright intelligent expression, crisp diplomatic smile.

### Busana & Identitas Asrama
- **Dormitory:** Astraea (Council Protocol Envoy).
- **Seragam Resmi (Standard):** Pragmatic Diplomat Astraea uniform. Navy blazer worn unbuttoned over a fitted graphite waistcoat, crisp white spread-collar shirt, loosely knotted twilight-violet silk ribbon, tailored navy cigarette trousers with crisp center creases, polished black leather oxford flats.
- **Adaptasi Lapangan (Active):** Gateway engineering mode. Blazer sleeves rolled cleanly to elbows, woven academy lanyard around neck bearing a cryptographic key-token, dual wristbands projecting synchronized REST and gRPC handshake data-streams in green and violet telemetry.
- **Peralatan Khusus & Aksesoris:** Lanyard token kriptografi, wristband telemetry gRPC/REST, konsol gateway endpoint.

### Latar & Atmosfer
- **Latar Resmi:** Academy diplomatic communications gallery with tall marble colonnades and fiber-optic data channels embedded into the polished floor.
- **Latar Operasional:** High-throughput API gateway control deck with cascading JSON payloads, OpenAPI schema schemas, and endpoint health monitors glowing around her.
- **Nuansa Warna:** Deep Navy, Copper Chestnut, Amber-Hazel, Burnished Silver

### Panduan Eksekusi Teknis
- **Aspect Ratio:** `1:1` untuk Avatar profil, `3:4` untuk Kartu Karakter, `16:9` untuk Key Visual / Wallpaper.
- **Model Target:**
  - Google Gemini (Imagen 3): Salin teks natural language di Bagian 2/3 tanpa tag Danbooru.
  - ChatGPT Plus (DALL-E 3): Gunakan prompt naratif anti-slop yang sudah dirancang khusus.
  - ComfyUI: Gunakan positive + negative prompt booru tag dengan model Animagine XL v3.1.
