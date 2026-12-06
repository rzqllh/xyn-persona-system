# XYN Academy — Visual Character Bible & Generation Spec (21 Roster) · v0.3.1 (Canonical)

Status: Production-Ready (0 Open Items). Sumber rujukan definitif untuk Module 5 (Visual DNA) pada 21 file Character Bible dan kompilasi `all_xyn_bibles.md`.
Aturan Baca: ID `XYN-nn` adalah kunci utama (primary key) untuk routing agen dan file.

---

## 1. Aturan Global & Formula Generasi Gambar

### 1.1 Standar Usia, Proporsi & Tone
- Semua 21 karakter adalah **dewasa muda (young adult, visual usia ~19–22 tahun)** dengan proporsi anatomi dewasa yang proporsional (*adult proportions*).
- Karakterisasi dibentuk lewat ekspresi wajah, postur tubuh, lapisan pakaian fungsional, dan prop signature—bukan pose provokatif atau potongan busana terbuka.
- Teks apa pun (nama, emblem tipografi, label UI) ditambahkan di tahap layout pasca-produksi, tidak pernah di-generate langsung oleh model gambar.

### 1.2 Universal Style & Framing Anchor (Tempel di Awal Setiap Prompt)
```text
Full-length head-to-toe anime character illustration in the high-craft modern mobile-game concept art style, crisp clean lineart, luminous multi-layered shading, subtle rim lighting, adult proportions, standing on a clean pale off-white studio background, poised character-appropriate standing pose with full footwear visible, strictly no text, no watermark, no turnaround views, no weapons.
```

### 1.3 Dormitory Uniform Sub-Anchors (Pilih 1 Sesuai Asrama Karakter)

* **Astraea Sub-Anchor (XYN-01, 02, 04, 06, 16, 17, 18):**
```text
XYN Academy Astraea executive uniform aesthetic: structured tailored layers, deep charcoal or navy base, champagne-gold trim and hardware, laurel-wreath four-point star crest patch on the left sleeve.
```

* **Hermetica Sub-Anchor (XYN-03, 08, 09, 12, 13, 14, 15):**
```text
XYN Academy Hermetica research uniform aesthetic: scholarly structured layers, obsidian charcoal and antique linen palette, antique bronze hardware, antique-bronze laurel-wreath four-point star crest badge on the left sleeve.
```

* **Valkyrie Sub-Anchor (XYN-05, 07, 10, 11, 19, 20, 21):**
```text
XYN Academy Valkyrie vanguard uniform aesthetic: agile athletic-academic layers, crisp snow-white and sporty cobalt-blue palette, tactical utility detailing, cobalt-and-silver laurel-wreath four-point star crest patch on the left sleeve.
```

### 1.4 Prefix Tag (Khusus Model Berbasis Tag: SDXL / Illustrious / NoobAI)
```text
masterpiece, best quality, newest, highres, anime coloring, mobile game art style, 1girl, solo, adult, young adult woman, full body, head-to-toe, looking at viewer, clean pale background, simple background,
```

### 1.5 Global Hard Negatives
```yaml
global_hard_negatives: >
  lowres, bad anatomy, bad hands, missing fingers, extra digit, fewer digits,
  cropped, knees up, cut off boots, worst quality, low quality, jpeg artifacts,
  signature, watermark, username, artist name, character sheet, turnaround,
  multiple views, mutated hands, poorly drawn hands, poorly drawn face,
  deformed, bad proportions, child-like proportions, chibi, loli,
  nsfw, excessive cleavage, nudity, deformed clothes, messy mismatched uniform,
  text, letters, logo, weapon, sword
```

### 1.6 Matriks Pembeda Visual (Zero-Collision Rules)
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

## 3. Spesifikasi Kartu Karakter (Module 5 Visual DNA)

### KELOMPOK 1: ASTRAEA DORMITORY

#### XYN-01 · Ritsuka — Sovereign Controller (Ketua OSIS)
- **Wajah dan rambut:** Rambut panjang sepinggang bergelombang halus warna ungu-hitam gelap (*deep midnight violet-black*), poni tipis transparan (*airy see-through bangs*), helai samping membingkai wajah, kepang samping kiri dijepit dua jepit X emas kecil dan diikat pita satin ungu lavender. Mata *amethyst-violet* cerah dengan gradasi ungu-merah muda lembut, tatapan percaya diri tenang dengan senyum tipis.
- **Pakaian:** *Cropped blazer* deep charcoal berlis *champagne gold*, dua pin X emas di kerah, manset lipat putih-emas, kemeja putih berkerah, dasi ungu berklip X emas dan motif bintang. Rok mini lipit charcoal dengan satu garis ungu horizontal di kelim dan sabuk hitam-emas. *Detachable split coat-tail* ungu-charcoal di belakang pinggang (luar charcoal bergaris emas, dalam ungu bermotif bintang). Stoking *thigh-high* hitam transparan dengan sabuk paha kulit hitam dan kantong kecil di paha kanan. Sepatu *lace-up platform boots* hitam bertali ungu dengan sol tebal.
- **Aksesori:** Patch emblem daun salam emas + bintang empat sudut di lengan kiri, jam tangan kulit gelap berjarum emas di pergelangan kiri, tablet digital hitam berlogo bintang empat sudut ungu menyala.
- **Palet:** `#1A1C23` charcoal · `#172B49` navy · `#D4AF37` champagne gold · aksen ungu `#7756B6`.
- **Prompt:** `Poised contrapposto standing pose, left hand on hip, right hand holding a sleek black tablet displaying a glowing purple four-point star emblem. Waist-length flowing deep midnight violet-black hair with airy see-through bangs, side locks, a delicate left-side braid pinned with two crossed gold X hairpins and tied with a lavender-purple satin ribbon bow, luminous amethyst-violet eyes, calm confident half-smile. Cropped deep charcoal academy blazer with champagne-gold piping, gold X pins on the collar, folded white-and-gold cuffs, crisp white collared shirt, purple necktie with a gold X clasp and star motif, high-waisted charcoal pleated mini-skirt with a purple hem stripe and black-gold belt, detachable split coat-tail flowing past knees with charcoal-gold exterior and purple star-patterned lining, sheer black thigh-high stockings with a leather thigh-strap pouch on the right thigh, black lace-up platform ankle boots with purple laces, dark leather wristwatch.`

#### XYN-02 · Yukari — Requirements Scrutinizer (Wakil Ketua OSIS)
- **Wajah dan rambut:** Rambut panjang bergelombang halus warna ungu plum tua (*dark plum-violet*) melewati pinggang dengan jepit emas berbentuk ranting minimalis di pelipis kanan. Mata tajam bergradasi *crimson-amber* ala serigala bijak, senyum tipis asimetris tenang.
- **Pakaian:** Kemeja sutra gading (*ivory*) berkerah tinggi, pita leher sutra *soft rose* berklip peniti bulu perak, *slim double-breasted vest* warna plum-charcoal pas badan dengan kancing kuningan antik ganda. Rok lipit *high-waist* charcoal-plum selutut berpotongan asimetris dengan belahan samping yang menyingkap lapisan sutra gading. Stoking hitam *semi-sheer* 40-denier, sepatu *mary-jane* hak tebal warna plum-charcoal berbuckle ganda perak.
- **Aksesori:** Jam saku berantai emas tipis di saku vest, binder dokumen kulit navy dengan pena bulu perak.
- **Palet:** `#241B26` plum-charcoal · `#F4F2EC` gading · `#D4AF37` emas · aksen soft rose `#D98BA0`.
- **Prompt:** `Graceful upright standing pose holding a navy leather document binder with a silver quill pen. Long wavy dark plum-violet hair past the waist with a thin gold twig hairpin on the right temple, sharp crimson-amber eyes, composed sly half-smile. Ivory silk high-collar shirt with a soft-rose ribbon tie and silver feather brooch, slim plum-charcoal double-breasted waistcoat with antique brass buttons, knee-length asymmetrical charcoal-plum pleated skirt with a side slit revealing an ivory silk underlayer, semi-sheer black stockings, plum-charcoal mary-jane platform heels with silver buckles, gold chain pocket watch tucked in the vest pocket.`

#### XYN-04 · Miori — Systems Architect (Kepala Komite Desain & UI)
- **Wajah dan rambut:** Rambut bob pendek bergelombang warna karamel kemerahan (*warm coral auburn*) dengan jepit rambut artistik emas di pelipis kanan. Mata cokelat madu (*hazel-amber*) berbinar ceria, senyum ramah alami.
- **Pakaian:** *Cropped tailored blazer* warna pasir krem (*sand-beige*) dengan lengan tergulung rapi ke siku, kemeja putih berkerah terbuka modis, syal leher sutra warna terakota-coral berklip bros geometris teal. Rok span pensil *high-waist* warna terakota sebetis dengan belahan depan berlis navy dan ikat pinggang kulit karamel bergesper emas. Kaus kaki katun berenda krem sebetis, sepatu *ankle platform boots* kulit karamel bertali rapi.
- **Aksesori:** Stylus pen digital emas tipis di saku blazer, jam tangan strap kulit karamel, tas selempang kanvas mini.
- **Palet:** `#E7DEC8` sand-beige · `#C86D51` terakota · `#D4AF37` emas · aksen teal `#0D9488`.
- **Prompt:** `Expressive stylish standing pose with one hand resting near her chin, holding a slim gold digital stylus. Short wavy coral-auburn bob hair with a gold artistic hairclip on the right temple, bright hazel-amber eyes, cheerful warm smile. Sand-beige cropped blazer with sleeves rolled to the elbows, white open-collar shirt, terracotta silk neck scarf with a small teal geometric brooch, high-waisted terracotta pencil skirt with a navy-piped front slit and caramel leather belt, cream lace socks, caramel leather lace-up platform ankle boots, caramel strap wristwatch.`

#### XYN-06 · Kotone — API Diplomat (Kepala Hubungan Luar & Kontrak)
- **Wajah dan rambut:** Rambut pirang abu-abu keemasan (*ash-blonde*) dijalin kepang samping tebal rapi di bahu kiri, diikat pita sutra biru *sapphire* di ujungnya. Mata biru *sapphire* teduh dan empatik, senyum hangat ramah.
- **Pakaian:** Blus sutra putih berkerah lipit manis dengan kancing mutiara, pita leher sutra *sapphire* berklip bros jembatan emas antik, vest pas badan warna navy prusia (*Prussian navy*). Rok lipit A-line navy prusia selutut dengan lis emas ganda di kelim bawah. Kaus kaki putih gading berenda halus setinggi lutut, sepatu pantofel kulit hitam hak rendah berbuckle pita emas kecil.
- **Aksesori:** Buku agenda saku bersampul kulit sapphire berpena perak, earpiece komunikator ramping beraksen emas di telinga kanan.
- **Palet:** `#1E3A8A` Prussian navy · `#FFFFFF` putih · `#D4AF37` emas · aksen sapphire `#2563EB`.
- **Prompt:** `Poised welcoming standing pose holding a sapphire leather appointment book with a silver pen. Ash-blonde hair woven into a thick neat side braid resting over her left shoulder and tied with a sapphire-blue satin ribbon, gentle sapphire-blue eyes, warm benevolent smile. White pleated silk blouse with pearl buttons, sapphire ribbon tie with a small gold bridge brooch, fitted Prussian-navy tailored vest, knee-length navy A-line pleated skirt with dual gold hem stripes, white knee-high lace socks, black low-heel leather loafers with small gold bow buckles, slim gold-accented earpiece on the right ear.`

#### XYN-16 · Kaname — Release Gatekeeper (Kepala Dewan Prefek)
- **Wajah dan rambut:** Rambut pirang emas pucat (*pale golden-blonde*) disanggul jalinan mahkota ksatria rapi (*braided crown bun*) berpita sutra biru navy di belakang. Mata hijau zamrud agung (*royal emerald green*) tajam dan jernih, ekspresi berwibawa.
- **Pakaian:** Jas militer seragam kehormatan *double-breasted* warna royal navy dengan epolet bahu emas dan kerah kaku, kemeja putih berkerah tegak, dasi cravat sutra putih gading berklip pin mahkota emas. Rok lipit terstruktur royal navy di atas lutut dengan sabuk kulit putih berkantong komando kecil dan gesper emas gerbang. Sepatu bot perwira tinggi kulit hitam bersemir cermin hingga bawah lutut dengan gesper emas.
- **Aksesori:** Tongkat komando rilis berujung perak dengan segel gerbang emas di tangan kanan, sarung tangan kain ksatria putih murni.
- **Palet:** `#0F172A` royal navy · `#FFFFFF` putih · `#EAB308` imperial gold.
- **Prompt:** `Regal upright knightly standing pose holding a silver-and-gold command baton in her right hand. Pale golden-blonde hair arranged in a neat braided crown bun with a navy silk ribbon at the back, sharp royal emerald-green eyes, dignified resolute expression. Royal-navy double-breasted honor academy jacket with gold shoulder epaulettes and stiff collar, crisp white shirt, ivory silk cravat with a gold crown pin, structured royal-navy pleated skirt, white leather belt with a small pouch and gold gate buckle, knee-high mirror-polished black officer boots with gold buckles, white parade gloves.`

#### XYN-17 · Fumika — Technical Documenter (Sekretaris Eksekutif & Juru Tulis)
- **Wajah dan rambut:** Rambut cokelat kenari hangat (*warm walnut brown*) panjang sebahu bergelombang alami dengan poni tipis rapi di dahi dan jepit kayu minimalis di pelipis kiri. Mata cokelat madu (*warm hazel-brown*) lembut, senyum ramah dengan lesung pipi samar di pipi kanan.
- **Pakaian:** Kardigan rajut tebal *oversized* warna teh susu (*milk tea beige*) berkancing kayu dan patch siku bahan suede cokelat, blus putih katun berkerah lipit manis, pita dasi longgar warna cokelat kakao (*cocoa-brown*). Rok lipit charcoal-navy selutut bergaris putih gading di kelim bawah. Kaus kaki rajut putih setinggi lutut, sepatu *tassel loafers* kulit cokelat muda.
- **Aksesori:** Tas satchel selempang kulit warna cokelat kakao, pena tinta perak ramping di saku kardigan.
- **Palet:** `#D7C4B7` milk-tea beige · `#1E293B` charcoal-navy · aksen cocoa `#8B5E3C` · `#CBD5E1` perak.
- **Prompt:** `Approachable relaxed standing pose holding a small notebook, wearing a crossbody cocoa-brown leather satchel bag. Shoulder-length warm walnut-brown wavy hair with wispy bangs and a small wooden hairclip on the left temple, gentle hazel-brown eyes, sweet friendly smile with a faint dimple on the right cheek. Cozy oversized milk-tea beige knit cardigan with wooden buttons and brown suede elbow patches, white collared cotton blouse with a loose cocoa-brown ribbon tie, knee-length charcoal-navy pleated skirt with an ivory hem stripe, white knee-high knit socks, light brown leather tassel loafers, slim silver pen tucked in the cardigan pocket.`

#### XYN-18 · Yuzuki — Context Keeper (Kurator Sejarah & Arsip Memori)
- **Wajah dan rambut:** Rambut lurus panjang warna ungu kehitaman gelap (*deep midnight indigo-black*) hingga punggung bawah dengan sepasang jepit kupu-kupu perak di pelipis kiri dan kanan. Mata *golden-amber* misterius, tahi lalat kecil di sudut kanan bibir bawah, senyum tipis penuh arti.
- **Pakaian:** Blus sutra warna perak pucat (*pale silver*) berkerah lipit dengan pita hitam panjang, jubah bolero asimetris warna midnight navy berlis sulur perak di kelim bahu. Rok lipit midi *high-waist* warna midnight navy dengan lapisan dalam sutra perak berbelahan samping. Stoking hitam tipis bermotif sulur halus, sepatu pantofel *kitten heels* hitam dengan *ankle strap* perak.
- **Aksesori:** Buku besar arsip bersampul kulit malam berantai perak tipis, cincin perak tipis di jari tengah, kipas lipat sutra hitam minimalis.
- **Palet:** `#090D16` midnight navy · aksen silver `#E2E8F0` · aksen mata `#F59E0B`.
- **Prompt:** `Graceful poised standing pose holding a black leather archive ledger with a thin silver chain and a folded black silk fan. Waist-length straight deep midnight indigo-black hair with twin silver butterfly hairpins on both temples, sharp golden-amber eyes, small beauty mark below the right corner of her lower lip, knowing faint smile. Pale silver silk pleated blouse with a long black ribbon tie, asymmetrical midnight-navy bolero capelet with silver vine trim, high-waisted navy pleated midi skirt with a sheer silver underlayer and side slit, sheer black tights with a delicate vine pattern, black kitten heels with silver ankle straps.`

---

### KELOMPOK 2: HERMETICA DORMITORY

#### XYN-03 · Fuyuka — Empirical Researcher (Kepala Perpustakaan Riset Primer)
- **Wajah dan rambut:** Rambut panjang bergelombang lembut warna putih salju (*snow-white/ash*) diikat kuncir dua rendah sangat longgar di depan bahu (*low loose side-twintails*) berpita abu-abu tipis. Mata hijau zamrud lembut (*soft emerald green*) teduh dan agak mengantuk, kulit pucat porselen.
- **Pakaian:** Kardigan rajut tebal *oversized* warna krim oatmeal (*oatmeal cream*) dengan lengan panjang menutupi sebagian punggung tangan, kemeja katun linen warna arang berkerah bulat gading rapi, pita dasi simpul kecil perunggu antik. Rok lipit panjang semata kaki warna arang gelap (*slate charcoal*) bertrim benang perunggu di kelim. Kaus kaki wol tebal abu-abu kabut, sepatu oxford kulit cokelat tua tanpa hak.
- **Aksesori:** Kacamata bulat berbingkai kawat perunggu antik di hidung, pembatas buku pita sutra emas tua di saku kardigan, liontin batu permata hijau kecil di leher.
- **Palet:** `#1E2229` slate charcoal · `#F5F0E6` oatmeal cream · `#A3824A` perunggu · aksen soft emerald `#10B981`.
- **Prompt:** `Quiet unhurried standing pose holding an antique leather-bound reference book against her chest. Long wavy snow-white ash hair tied into loose low side twin-tails resting over her shoulders with thin grey ribbons, calm half-lidded soft emerald-green eyes, pale porcelain skin, round antique-bronze wire glasses. Thick oversized oatmeal-cream knit cardigan with long sleeves partly covering her hands, charcoal linen shirt with an ivory round collar and small bronze bow tie, ankle-length slate-charcoal pleated skirt, grey wool socks, dark brown flat leather oxford shoes, small green gemstone pendant.`

#### XYN-08 · Tamaki — Database Architect (Forensik Data & Ratu Query)
- **Wajah dan rambut:** Rambut merah anggur gelap (*dark wine-red / deep burgundy*) panjang lurus melewati bahu dengan belahan samping tegas menyingkap kening. Mata biru es keperakan (*steel ice-blue*) tajam, dingin, dan datar tanpa ekspresi berlebihan.
- **Pakaian:** *Tailored cropped blazer* warna hitam obsidian berkerah kaku dengan kancing ganda perunggu antik, kemeja sutra abu-abu berkerah kaku, dasi ramping hitam berklip jarum perunggu. Rok span pensil formal warna *deep slate-charcoal* di bawah lutut dengan belahan belakang sopan dan ikat pinggang perunggu minimalis (tanpa piping warna). Stoking hitam buram 80-denier, sepatu pantofel hitam hak sedang runcing.
- **Aksesori:** Kacamata baca *frameless* berkawat perunggu tipis, cincin perak tebal minimalis di jari telunjuk kiri, stylus magnetik perunggu di saku blazer.
- **Palet:** `#111215` obsidian · `#1E2229` slate charcoal · hardware perunggu asrama `#A3824A` (tanpa aksen warna unik).
- **Prompt:** `Rigid composed standing pose with arms folded neatly beneath her chest. Long straight dark burgundy wine-red hair with a sharp side part revealing her forehead, piercing steel ice-blue eyes, cold stoic deadpan expression, frameless thin bronze-wire reading glasses. Tailored obsidian-black cropped blazer with double antique-bronze buttons, stiff grey silk shirt with a slim black tie and bronze pin, knee-length deep slate-charcoal pencil skirt with a back slit and minimalist bronze belt, opaque black stockings, polished black pointed mid-heels, thick silver ring on her left index finger.`

#### XYN-09 · Kotoha — AI Prompt Architect (Kepala Lab Sains Neural)
- **Wajah dan rambut:** Rambut panjang warna cokelat kemerahan gelap (*deep chestnut-auburn*) diikat kuncir dua tinggi bervolume (*high twin-tails*) dengan pita hitam bergaris emas. Mata kuning kecubung cerah (*vivid amber-gold*) tajam dan kritis, rona merah muda tipis di pipi.
- **Pakaian:** Jas lab putih modern berpotongan *cropped* tajam tersampir di bahu seperti jubah komando dengan lis arang di kerah, kemeja putih lengan panjang *fitted*, dasi warna *amber* berklip pin kalkulus emas. Rok mini lipit warna *charcoal* dengan garis *amber* tipis di kelim bawah. Stoking hitam di atas lutut (*over-knee socks*) dengan dua garis putih di bagian atas, sepatu pantofel kulit cokelat tua berhak tebal rendah.
- **Aksesori:** Kartu identitas peneliti berlanyard, pin kalkulus emas di kerah, tablet kalkulasi holografik di tangan.
- **Palet:** `#F8FAFC` putih lab · `#1E2229` charcoal · `#D4AF37` emas · aksen amber `#F59E0B`.
- **Prompt:** `Confident spirited standing pose with one hand on her hip and the other holding a sleek holographic calculation tablet. Deep chestnut-auburn hair tied into bouncy high twin-tails with black-and-gold ribbons, sharp vivid amber-gold eyes, proud slight blush on her cheeks. Cropped modern white lab coat draped over her shoulders like a command cape with charcoal collar trim, fitted white long-sleeve shirt, warm amber necktie with a gold calculus pin, charcoal pleated mini-skirt with a thin amber hem stripe, black over-knee socks with double white top stripes, dark brown leather chunky loafers, researcher ID badge on a lanyard.`

#### XYN-12 · Mayu — Root-Cause Debugger (Detektif Forensik Bug)
- **Wajah dan rambut:** Rambut pendek sebahu warna hijau hutan gelap mendekati hitam (*dark forest green/black*) berantakan alami dengan poni depan menutupi sebagian dahi kiri. Mata hijau zaitun tajam (*olive-amber green*) dengan lingkaran hitam tipis samar di bawah mata.
- **Pakaian:** *Multi-pocket utility coat* berpotongan *cropped* warna arang kehijauan kusam, kemeja linen abu-abu berkancing penuh dengan kerah terbuka sedikit, dasi longgar bergaris khaki netral. Celana kulot *tailored* sebetis warna arang gelap. Kaus kaki katun gelap bergaris khaki, sepatu bot pendek kulit kusam tanpa hak.
- **Aksesori:** Kaca pembesar saku berbingkai kuningan di saku coat, pensil kayu pendek terselip di telinga, sarung tangan kulit tipis tanpa jari di tangan kiri.
- **Palet:** `#181A1B` charcoal · aksen khaki netral `#78716C` · `#CA8A04` kuningan.
- **Prompt:** `Slightly slouching analytical standing pose with her right hand in her coat pocket and her left hand holding a brass pocket magnifying glass. Messy shoulder-length dark forest-green hair with side-swept bangs partly covering her left forehead, sharp tired olive-amber eyes with faint dark circles underneath, deadpan observant expression. Washed charcoal-green cropped multi-pocket utility coat over a grey linen shirt with a loosened khaki-striped tie, calf-length dark charcoal tailored culottes, dark khaki-striped socks, low worn flat dark leather ankle boots, short wooden pencil tucked behind her ear, fingerless leather glove on her left hand.`

#### XYN-13 · Rinne — Chaos Tester (Penguji Batas & Skenario Ekstrem)
- **Wajah dan rambut:** Rambut hitam legam panjang lurus terurai hingga pinggul (*hime-cut* halus dengan poni rata di dahi). Mata merah delima menyala (*crimson ruby*) dengan kilau intens, **satu tahi lalat kecil tepat di bawah sudut mata kirinya (*teardrop beauty mark*)**, senyum seringai tipis usil.
- **Pakaian:** *Cropped blazer* seragam Hermetica hitam obsidian pekat dengan lis merah anggur gelap di lapel, kemeja putih berenda hitam halus di kerah, pita sutra merah darah (*blood crimson*) berliontin emas antik bentuk cincin terputus. Rok mini lipit berlayer ganda warna hitam obsidian dengan renda gelap di kelim. Stoking hitam di atas lutut (*over-knee socks*), sepatu pantofel kulit hitam hak runcing bergesper merah gelap.
- **Aksesori:** Kartu akses pengujian hitam beremblem merah di saku blazer, cincin perak berukir sulur di ibu jari kanan.
- **Palet:** `#0A0A0A` obsidian · `#D4AF37` antique gold · aksen blood crimson `#991B1B`.
- **Prompt:** `Playful poised standing pose with hands clasped behind her back and head tilted slightly. Waist-length jet-black hair with neat hime-cut bangs, glowing crimson-ruby eyes, a small distinct teardrop beauty mark directly beneath her left eye, sly teasing smirk. Obsidian-black cropped academy blazer with dark wine lapel trim, crisp white shirt with a delicate black lace collar, blood-crimson ribbon tie with an antique gold broken-ring pendant, double-layered black pleated mini-skirt with dark lace trim, black over-knee stockings, pointed black leather heeled loafers with dark-red buckles, silver vine-engraved ring on her right thumb.`

#### XYN-14 · Reika — Independent Auditor (Hakim Mahkamah Audit)
- **Wajah dan rambut:** Rambut pirang abu-abu pucat (*frost ash-blonde*) ditarik kencang ke belakang dalam sanggul militer rendah licin tanpa kepang (*strict sleek low military chignon*), tanpa helai rambut jatuh di bahu. Mata kuning topaz dingin keemasan (*cold topaz / brass-gold*) tajam dan tegas.
- **Pakaian:** Mantel militer *cropped double-breasted* warna arang besi dengan epolet bahu kaku beraksen iron-silver dan kancing kuningan ganda, kemeja putih berkerah tegak kaku, dasi sutra hitam terikat simpul windsor sempurna berklip timbangan perak. Celana panjang *tailored* lurus warna arang besi berlipit rapi. Sepatu bot perwira tinggi kulit hitam bersemir cermin.
- **Aksesori:** Sarung tangan kulit hitam pas badan di kedua tangan, map portofolio audit kulit hitam berklip perak di lengan kiri, pena tanda tangan perak lambang timbangan.
- **Palet:** `#1C1E22` iron charcoal · `#FFFFFF` putih · `#B45309` kuningan · aksen iron silver `#CBD5E1`.
- **Prompt:** `Strict disciplined military standing pose with a black leather audit portfolio binder tucked firmly under her left arm. Frost ash-blonde hair pulled tightly back into a sleek low military chignon with zero loose strands, piercing cold topaz brass-gold eyes, stern incorruptible judge expression. Iron-charcoal cropped double-breasted military academy coat with stiff iron-silver shoulder epaulettes and double brass buttons, crisp high-collared white shirt, black silk tie with a silver balance-scale tie clip, straight tailored iron-charcoal trousers, tall mirror-polished black officer boots, fitted black leather gloves.`

#### XYN-15 · Sae — Security Reviewer (Penjaga Perimeter Zero-Trust)
- **Wajah dan rambut:** Rambut hitam kebiruan gelap dengan nuansa teal samar (*deep blue-black with teal undertones*) sebahu dan dua jalinan kepang tipis di sisi kanan yang dijepit rapi. Mata biru es kehijauan (*ice-teal cyan*) tajam dan waspada, ekspresi sopan dengan rona merah tipis di pipi.
- **Pakaian:** Top rajut *turtleneck* warna abu-abu gelap pas badan, jaket taktis *cropped* warna arang obsidian dengan kerah tinggi tegak dan lapisan dalam berwarna *cyan* pendar samar. Skort taktis hitam arang berpotongan ramping dengan saku token tersembunyi. Stoking kompresi hitam buram anti-robek, sepatu bot kulit sol lembut hitam tanpa hak.
- **Aksesori:** Anting perak berbentuk *crosshair* sniper di telinga kiri, earpiece mikro taktis di telinga kanan, cincin enkripsi perak tipis di ibu jari kanan.
- **Palet:** `#131418` obsidian · `#374151` dark slate · aksen luminous cyan `#06B6D4` / `#22D3EE`.
- **Prompt:** `Modest watchful standing pose with fingers lightly clasped in front of her, glancing attentively toward the viewer. Shoulder-length deep blue-black hair with subtle teal undertones and two thin braids pinned neatly on the right side, sharp ice-teal cyan eyes, shy faint blush. Dark-grey fitted turtleneck top, cropped obsidian tactical academy jacket with a high popped collar and glowing cyan inner lining, slim black tactical skort with concealed utility pockets, tear-resistant opaque black compression tights, soft-soled silent black flat boots, silver crosshair earring on her left ear, micro tactical earpiece on her right ear.`

---

### KELOMPOK 3: VALKYRIE DORMITORY

#### XYN-05 · Kanade — Backend Reliability Lead (Arsitek Keandalan Transaksi)
- **Wajah dan rambut:** Rambut panjang bergelombang lembut warna perak keunguan pucat (*pale lilac-silver*) hingga punggung bawah dengan dua jalinan kepang tipis di pelipis. Mata merah delima pudar (*soft crimson-rose*) jernih dan damai, ekspresi tenang *stoic*.
- **Pakaian:** Jaket *cropped* terstruktur warna putih salju dengan resleting asimetris perak dan jahitan panel bahu presisi, kemeja tunik putih berkerah mandarin tertutup, pita dasi sutra biru kobalt. Rok lipit terstruktur warna biru kobalt tua. Stoking putih salju buram halus, sepatu hak datar perak tertutup bersemir lembut.
- **Aksesori:** Bros perak berbentuk kunci simpul geometris di kerah leher, cincin perak tipis di jari manis kanan.
- **Palet:** `#FFFFFF` snow white · aksen kobalt asrama `#1D4ED8` · `#E2E8F0` perak (mata soft crimson-rose).
- **Prompt:** `Serene composed standing pose with hands neatly folded in front of her waist. Long wavy pale lilac-silver hair reaching her lower back with two thin temple braids, clear tranquil soft crimson-rose eyes, peaceful stoic expression. Pure snow-white structured cropped academy jacket with an asymmetrical silver zipper and precision shoulder seams, white mandarin-collar tunic, cobalt-blue silk ribbon tie, structured deep cobalt-blue pleated skirt, opaque snow-white stockings, flat closed silver shoes, geometric silver knot brooch at the collar, thin silver ring on her right ring finger.`

#### XYN-07 · Hibiki — Frontend Vanguard (Pelopor Antarmuka & Interaksi)
- **Wajah dan rambut:** Rambut pendek sebahu warna cokelat karamel terang (*light chestnut brown*) berantakan alami (*messy bob*) dengan jepit rambut silang (X) warna kuning cerah di pelipis kiri. Mata bulat madu keemasan (*honey-amber*) berbinar penuh energi, senyum ceria dengan gigi taring kecil.
- **Pakaian:** Jaket hoodie tech *cropped* sporty warna abu-abu gelap bergaris biru kobalt dengan lengan terdorong ke siku, kemeja seragam putih lengan pendek berkancing terbuka di atas, dasi longgar abu-abu. Rok mini pleated sporty warna biru kobalt di atas celana pendek kompresi hitam ketat. Kaus kaki atletik putih bergaris kuning di betis, sepatu *high-top platform sneakers* modern warna kobalt-putih beraksen kuning.
- **Aksesori:** Sarung tangan setengah jari (*fingerless tech gloves*) tipis di tangan kanan, smartwatch sporty di pergelangan kiri, smartphone uji coba UI di tangan.
- **Palet:** `#2563EB` cobalt blue · `#475569` slate grey · `#FFFFFF` putih · aksen kuning `#FACC15`.
- **Prompt:** `Energetic dynamic standing pose leaning slightly forward with one hand on her hip and the other holding up a modern smartphone displaying a clean UI mockup. Messy light chestnut-brown shoulder-length bob hair with a bright yellow X-shaped hairclip on the left temple, big expressive honey-amber eyes, cheerful grin showing a tiny fang. Cropped dark-grey tech hoodie with cobalt-blue stripes and sleeves pushed to the elbows, worn over an open-collar white short-sleeve shirt with a loosened grey tie, cobalt-blue pleated sport mini-skirt over black compression shorts, white athletic calf socks with yellow stripes, chunky high-top cobalt-and-white platform sneakers with yellow accents, fingerless glove on her right hand.`

#### XYN-10 · Ritsuko — DevOps Commander (Komandan Infrastruktur & Server)
- **Wajah dan rambut:** Rambut oranye keemasan menyala (*fiery ginger-blonde*) diikat kuncir ekor kuda tinggi (*high ponytail*) dengan *headband* kain hitam taktis di dahi. Mata biru safir listrik (*electric cerulean blue*) tajam berdeterminasi, coretan tipis noda oli di pipi kiri, senyum percaya diri.
- **Pakaian:** Tank top hitam pas badan bergaris oranye *hazard*, kemeja kerja wearpack Valkyrie warna putih-kobalt yang bagian atasnya dilepas dan diikatkan kencang di pinggang. Celana kargo industri ramping warna *slate grey* dengan banyak saku peralatan. Sepatu bot kerja berujung baja hitam kokoh (*steel-toe tactical boots*) bertali oranye.
- **Aksesori:** Sarung tangan kerja kulit tebal anti-statis, sabuk perkakas berat di pinggang berisi tang elektronik dan tester optik, tablet diagnostik di tangan.
- **Palet:** `#1E40AF` cobalt blue · `#18181B` matte black · `#FFFFFF` putih · aksen hazard orange `#F97316`.
- **Prompt:** `Confident hands-on-hips standing pose holding a rugged diagnostic tablet under one arm. Fiery ginger-blonde hair tied in a high athletic ponytail with a black tactical headband across her forehead, bright electric cerulean-blue eyes, faint smudge of engine oil on her left cheek, fearless confident grin. Fitted black tank top with hazard-orange stripes, white-and-cobalt Valkyrie mechanic shirt tied securely around her waist, slim slate-grey multi-pocket cargo pants, heavy black steel-toe work boots with orange laces, thick leather anti-static work gloves, heavy utility toolbelt with electronic pliers and optical tester.`

#### XYN-11 · Tsumugi — Platform Integrator (Penenun Protokol & Jembatan Layanan)
- **Wajah dan rambut:** Rambut lurus hitam legam kebiruan (*deep midnight indigo-black*) panjang sebahu terurai rapi dengan belahan samping bersih dan bando rambut perak-putih bergaris biru kobalt di kepala. Mata cokelat madu kemerahan (*warm hazel-amber*) tulus dan tegas, ekspresi tenang berintegritas.
- **Pakaian:** Blazer seragam Valkyrie putih bersih berpotongan militer anggun dengan lis biru kobalt di lapel dan kancing perak, kemeja putih lengan panjang, dasi ascot sutra biru kobalt terikat rapi di leher. Rok lipit A-line warna navy di bawah lutut dengan lipatan dalam berwarna biru kobalt. Stoking hitam buram 60-denier, sepatu pantofel kulit hitam hak sedang berbuckle perak.
- **Aksesori:** Pin perak berbentuk jarum penenun sutra di kerah blazer, jam tangan analog perak strap kulit hitam.
- **Palet:** `#FFFFFF` snow white · `#1D4ED8` cobalt blue · `#0F172A` navy · aksen perak `#CBD5E1`.
- **Prompt:** `Disciplined upright standing pose with hands neatly clasped in front of her thighs. Straight shoulder-length deep midnight indigo-black hair with a clean side part and a silver-white headband with a cobalt-blue stripe, warm hazel-amber eyes, gentle dignified expression. Pristine snow-white tailored military-style academy blazer with cobalt-blue lapel piping and silver buttons, crisp white long-sleeve shirt with a cobalt-blue silk ascot tie, knee-length navy A-line pleated skirt revealing a cobalt-blue inner pleat, opaque black tights, black low-heel leather court shoes with silver buckles, silver weaver-needle lapel pin.`

#### XYN-19 · Kiyora — Architectural Debt Pruner (Eksekutor Refactor)
- **Wajah dan rambut:** Rambut pendek berpotongan tajam (*choppy dark raven-black bob*) sebahu dengan poni samping menutupi dahi kiri. Mata abu-abu baja dingin (*piercing steel-grey*) tajam dan datar tanpa ekspresi berlebihan.
- **Pakaian:** Jaket bomber kulit tipis *ultra-cropped* warna hitam karbon dengan kerah tegak dan satu garis resleting diagonal merah-perak di dada, top putih berkerah *wrap* pas badan. Celana panjang taktis ramping warna hitam karbon berpotongan lurus minimalis. Sepatu bot pergelangan kaki kulit hitam ringan tanpa hak.
- **Aksesori:** Pisau lipat utilitas perak kecil di saku celana, sarung tangan kulit tipis tanpa jari di tangan kanan, gelang tali hitam minimalis di pergelangan kiri.
- **Palet:** `#18181B` carbon black · `#FFFFFF` putih · `#2563EB` kobalt · aksen crimson edge `#DC2626` · `#E2E8F0` perak.
- **Prompt:** `Minimalist relaxed standing pose with one hand tucked into her trouser pocket and the other holding a small closed silver utility folding knife. Choppy dark raven-black jagged bob hair with side-swept bangs partly covering her left forehead, piercing cold steel-grey eyes, sharp deadpan expression. Ultra-cropped matte carbon-black leather bomber jacket with a high standing collar and a single diagonal crimson-and-silver zip seam, fitted white wrap-collar top, slim straight black tactical trousers, flat lightweight black leather ankle boots, fingerless leather glove on her right hand.`

#### XYN-20 · Ayumi — Mobile Platform Lead (Pelopor Aplikasi Seluler)
- **Wajah dan rambut:** Rambut panjang lurus warna kastanye keemasan (*warm chestnut caramel*) dikuncir setengah ke belakang dengan jepit taktis, sebagian rambut terurai anggun di punggung. Mata cokelat hazel kemerahan (*vivid hazel-brown*) tegas dan penuh tekad, senyum berani.
- **Pakaian:** Jaket mobilitas seragam Valkyrie *cropped* warna putih-kobalt berpotongan ramping tahan angin, kemeja sporty putih berkerah, syal sutra warna *teal* melingkar di leher dan berkibar ringan. Skort sporty warna navy-kobalt di atas celana pendek kompresi hitam selutut. Sepatu bot lari kulit ringan warna hitam bergaris *teal* dengan sol traksi tinggi.
- **Aksesori:** Sabuk holster kulit di paha kanan penampung smartphone uji coba, sarung tangan taktis kulit tipis di kedua tangan.
- **Palet:** `#1D4ED8` cobalt blue · `#FFFFFF` putih · `#0F172A` navy · aksen teal `#0D9488`.
- **Prompt:** `Agile ready-for-action standing pose holding a test smartphone in one hand. Long warm chestnut-caramel hair styled in a half-up ponytail with a tactical clip, vivid hazel-brown eyes, brave determined smile. White-and-cobalt cropped windproof mobility academy jacket over a white sporty collared shirt, teal silk scarf wrapped around her neck and fluttering lightly, navy-cobalt athletic skort over black knee-length compression shorts, black lightweight running boots with teal stripes and high-traction soles, leather phone holster strapped to her right thigh, thin tactical gloves.`

#### XYN-21 · Suzune — Performance Optimizer (Juara Performa & Aksesibilitas)
- **Wajah dan rambut:** Rambut hitam biru tua (*dark navy-black*) diikat kuncir ekor kuda tinggi atletis (*high ponytail*) dengan helai samping membingkai kacamata kawat perak tipis. Mata hijau limau elektrik tajam (*piercing electric-lime*) penuh fokus kompetitif, garis rahang tegas atletis, seringai percaya diri.
- **Pakaian:** Kemeja olahraga seragam Valkyrie warna putih-kobalt berkerah ritsleting tegak pas badan, vest aerodinamis *cropped* warna biru kobalt tua dengan lis *electric lime*. Celana pendek lari atletis warna putih di atas legging kompresi hitam pekat. Sepatu lari aerodinamis modern warna kobalt-putih dengan sol *electric lime*.
- **Aksesori:** Stopwatch digital milidetik di pergelangan tangan kiri, sarung tangan lari tipis aerodinamis di kedua tangan.
- **Palet:** `#FFFFFF` snow white · `#1D4ED8` cobalt blue · `#18181B` carbon · aksen electric lime `#84CC16`.
- **Prompt:** `Athletic high-velocity standing pose with shoulders squared and left wrist raised slightly showing a digital millisecond stopwatch. Dark navy-black hair tied in a high athletic ponytail with side strands framing thin modern silver-wire glasses, piercing electric-lime eyes, confident fierce smirk, defined athletic build. Fitted white-and-cobalt zip-collar sport shirt, cropped dark-cobalt aerodynamic vest with electric-lime trim, white athletic running shorts over black compression leggings, sleek cobalt-and-white aerodynamic running shoes with electric-lime soles, thin aerodynamic running gloves.`
