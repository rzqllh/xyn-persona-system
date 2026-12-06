# XYN Academy — Visual Character Bible (21 Roster) · v0.2

Status: draft rapi, belum di-patch ke Module 5 (Visual DNA). Sumber: artefak v0.1 (Gemini) + keputusan sesi desain.
Aturan baca: ID `XYN-nn` adalah kunci utama untuk routing agen dan file. Nama hanya label tampilan (lihat Open Items soal nama yang mirip).

---

## 0. Perubahan dari v0.1

1. **Usia dan label.** "Highschool Academic" diganti "Academy". Semua karakter dewasa muda (visual sekitar 19–23), proporsi dewasa.
2. **Deskriptor dibersihkan.** Dihapus: "seductive", "alluring", "zettai ryouiki", dan penekanan pada paha. Stoking tetap ada sebagai item kostum, bukan fokus desain. Ekspresi "sly / playful" tetap boleh.
3. **Ritsuka dikunci ke Character Sheet (gambar 2).** Rambut ungu-hitam panjang + kepang samping + pita ungu (bukan silver-platinum). Sisa konsep lama dihapus: earpiece teal, sarung tangan putih, pin bintang kompas.
4. **Bentrok aksen dalam satu asrama diperbaiki:**
   - Hibiki: orange → kuning (orange hanya milik Ritsuko).
   - Kotoha: crimson → amber; rok wine → charcoal bergaris amber (wine/crimson tinggal Tamaki dan Rinne).
   - Yukari: aksen → soft rose (ungu hanya milik Ritsuka).
   - Yuzuki: lavender/violet → silver-blue; rambut violet-black → indigo-black.
   - Ayumi: syal merah → teal (merah tinggal Kiyora).
   - Suzune: trim violet → electric lime; rambut violet-black → navy-black.
5. **Prompt dirapikan.** Token `masterpiece, best quality, 1girl, <nama> xyn` dipindah ke blok global. Prompt per karakter jadi satu paragraf bahasa natural tanpa nama karakter, cocok untuk DALL-E dan tetap aman untuk model berbasis tag.
6. **Format kartu diseragamkan.** Semua karakter memakai field yang sama dengan urutan yang sama.

Hex bertanda *(baru)* tidak ada di v0.1.

---

## 1. Aturan Global

### 1.1 Usia dan tone
- Semua karakter dewasa muda. Tidak ada elemen yang dirancang untuk tampil menggoda.
- Kehangatan dan karakter datang dari ekspresi, postur, dan prop, bukan dari pose atau potongan busana.

### 1.2 Anchor prompt (tempel di depan setiap prompt karakter)
```
Full-body character design of a young adult woman (appears about 20), semi-realistic anime style, soft cel shading, plain light grey background, neutral standing pose, even studio lighting, no text, no logo, no weapons. XYN Academy uniform: deep charcoal base, small laurel-wreath crest patch with a four-point star, thin gold cross-line detailing.
```

### 1.3 Prefix tag (hanya untuk model berbasis tag: SDXL, Flux, Midjourney)
```
masterpiece, best quality, 1girl, young adult, anime style,
```

### 1.4 Hard negatives (model yang mendukung negative prompt)
```yaml
global_hard_negatives: >
  lowres, bad anatomy, bad hands, missing fingers, extra digit, fewer digits,
  cropped, worst quality, low quality, jpeg artifacts, signature, watermark,
  username, blurry, artist name, mutated hands, poorly drawn hands,
  poorly drawn face, mutation, deformed, bad proportions, child-like proportions,
  nsfw, excessive cleavage, nudity, deformed clothes, messy mismatched uniform,
  text, letters, logo
```
DALL-E tidak punya negative prompt. Batasannya sudah ada di anchor ("no text, no logo, no weapons").

### 1.5 Aturan pembeda
- Setiap karakter punya tepat satu siluet rambut, satu aksen warna, dan satu prop signature (lihat tabel 3).
- Dalam satu asrama, dua karakter tidak boleh berbagi hue aksen yang sama.
- Karakter berambut gelap wajib beda siluet (panjang, kuncir, bob, sanggul, kepang).
- Teks apa pun (nama, emblem, label) ditambahkan di tool layout, tidak pernah digenerate.

---

## 2. Asrama dan Tata Seragam

| Asrama | Fokus | Warna dasar | Aksen asrama | Tata seragam |
|---|---|---|---|---|
| Astraea | Kepemimpinan, tata kelola, strategi, juru tulis | `#1A1C23` `#172B49` `#CAD4E0` | Champagne gold `#D4AF37` | Cropped blazer/vest, dasi berklip logam, rok lipit terstruktur, split coat-tail, loafer/boots platform |
| Hermetica | Riset, data, forensik, audit, AI, keamanan | `#121316` `#1E2024` `#E8E4D9` | Antique bronze `#A3824A` | Cropped lab coat di atas vest, kerah mandarin, pita dengan bros segel, kacamata frameless/kawat, rok pensil/asimetris, kaus kaki tebal |
| Valkyrie | Engineering, frontend, DevOps, integrasi, mobile, performa | `#FFFFFF` `#1D4ED8` `#334155` | Hazard orange `#F97316` (hanya Ritsuko) | Cropped varsity/bomber/utility jacket, dasi longgar, skort atau celana kargo, sneakers platform atau bot taktis |

---

## 3. Indeks Roster

| ID | Nama | Asrama | Peran singkat | Siluet rambut | Aksen | Prop signature |
|---|---|---|---|---|---|---|
| XYN-01 | Ritsuka | Astraea | Ketua OSIS, komandan taktis | Panjang terurai + kepang samping | Ungu | Split coat-tail |
| XYN-02 | Yukari | Astraea | Analisis kebutuhan, wakil ketua | Panjang bergelombang | Soft rose | Jam saku berantai |
| XYN-03 | Fuyuka | Hermetica | Riset sumber primer | Twin-tail rendah longgar | Soft emerald | Kacamata kawat bulat |
| XYN-04 | Miori | Astraea | Desain dan estetika | Bob pendek bergelombang | Terakota | Stylus emas |
| XYN-05 | Kanade | Valkyrie | Backend dan keandalan transaksi | Panjang + kepang pelipis | Crimson-rose | Bros simpul perak |
| XYN-06 | Kotone | Astraea | Diplomat API, hubungan luar | Kepang samping tebal | Sapphire | Buku agenda kulit |
| XYN-07 | Hibiki | Valkyrie | Frontend dan interaksi | Bob berantakan | Kuning | Jepit X + ponsel uji |
| XYN-08 | Tamaki | Hermetica | Arsitek basis data | Lurus panjang, belah samping | Wine | Kacamata frameless |
| XYN-09 | Kotoha | Hermetica | Arsitek prompt AI, lab neural | Twin-tail tinggi | Amber | Lab coat di bahu |
| XYN-10 | Ritsuko | Valkyrie | DevOps dan infrastruktur | Kuncir tinggi + headband | Hazard orange | Sabuk perkakas |
| XYN-11 | Tsumugi | Valkyrie | Integrasi platform | Lurus sebahu, belah samping | Perak | Pin jarum penenun |
| XYN-12 | Mayu | Hermetica | Debugging, akar masalah | Pendek berantakan | Olive | Kaca pembesar |
| XYN-13 | Rinne | Hermetica | Penguji kekacauan | Hime-cut panjang | Crimson | Liontin cincin putus + tahi lalat |
| XYN-14 | Reika | Hermetica | Auditor independen | Sanggul militer licin | Topaz dingin | Map audit hitam |
| XYN-15 | Sae | Hermetica | Keamanan, zero-trust | Sebahu + dua kepang kanan | Cyan | Anting crosshair |
| XYN-16 | Kaname | Astraea | Gerbang rilis, dewan prefek | Sanggul mahkota kepang | Royal navy | Tongkat komando |
| XYN-17 | Fumika | Astraea | Dokumentasi, notulen | Sebahu bergelombang + poni tipis | Rose-brown | Tas satchel kulit |
| XYN-18 | Yuzuki | Astraea | Arsip konteks, kurator | Lurus panjang + jepit kupu-kupu | Silver-blue | Buku besar berantai |
| XYN-19 | Kiyora | Valkyrie | Pemangkas kode usang | Bob choppy tajam | Crimson | Pisau lipat utilitas |
| XYN-20 | Ayumi | Valkyrie | Platform mobile | Half-up panjang | Teal | Holster ponsel di paha |
| XYN-21 | Suzune | Valkyrie | Performa dan aksesibilitas | Kuncir tinggi atletis + kacamata | Electric lime | Stopwatch digital |

---

## 4. Kartu Karakter

### Astraea Dormitory

#### XYN-01 · Ritsuka — Sovereign Controller
- **Peran:** Ketua OSIS tertinggi akademi dan komandan taktis.
- **Wajah dan rambut:** Rambut ungu-hitam panjang dengan kepang samping longgar, pita ungu, dua jepit X emas kecil. Mata violet, ekspresi tenang percaya diri dengan senyum tipis.
- **Pakaian:** Cropped blazer charcoal berlis champagne gold, kemeja putih, dasi ungu berklip X emas. Rok lipit charcoal dengan satu garis ungu di kelim. Split coat-tail ungu-charcoal di belakang pinggang dengan gesper emas. Stoking hitam setinggi paha dengan thigh-strap pouch kulit. Lace-up platform boots hitam bertali ungu.
- **Aksesori:** Patch crest laurel di bahu kiri, jam tangan hitam, tablet.
- **Palet:** `#1A1C23` dasar · `#172B49` pendukung · `#D4AF37` emas · aksen ungu `#7756B6`.
- **Prompt:** Long dark violet-black hair with a loose side braid, purple ribbon and two small gold X hairpins, violet eyes, calm confident half-smile. Cropped charcoal blazer with champagne-gold piping, white shirt, purple tie with a gold X clip, charcoal pleated skirt with a purple hem stripe, detachable split coat-tail in charcoal and purple, black thigh-high socks with a leather thigh-strap pouch, black lace-up platform boots with purple laces, crest patch on the shoulder.

#### XYN-02 · Yukari — Requirements Scrutinizer
- **Peran:** Wakil Ketua OSIS dan kepala penegakan kebutuhan.
- **Wajah dan rambut:** Rambut plum tua bergelombang melewati pinggang, mata crimson-amber tajam, senyum tipis asimetris. Jepit ranting emas di pelipis kanan.
- **Pakaian:** Kemeja sutra gading berkerah tinggi, pita soft rose, vest double-breasted plum-charcoal berkancing kuningan antik. Rok lipit asimetris selutut dengan belahan samping. Stoking semi-sheer hitam, mary-jane hak tebal berbuckle perak.
- **Aksesori:** Jam saku berantai emas, binder kulit dengan pena bulu perak.
- **Palet:** `#241B26` dasar · `#F4F2EC` gading · `#D4AF37` emas · aksen soft rose `#D98BA0` *(baru)*.
- **Prompt:** Long wavy dark plum hair past the waist, thin gold twig hairpin, sharp crimson-amber eyes, composed sly half-smile. Ivory silk shirt with a high collar and a soft-rose ribbon, slim plum-charcoal double-breasted waistcoat with antique brass buttons, knee-length asymmetrical charcoal-plum pleated skirt with a side slit, semi-sheer black stockings, plum-charcoal mary-jane heels with silver buckles. Chain pocket watch and a leather binder with a silver quill pen.

#### XYN-04 · Miori — Systems Architect
- **Peran:** Kepala komite desain, arsitek tata ruang antarmuka akademi.
- **Wajah dan rambut:** Bob pendek bergelombang coral-auburn, jepit emas di pelipis kanan, mata hazel-amber, senyum ceria.
- **Pakaian:** Cropped blazer sand-beige berlengan digulung, kemeja putih kerah terbuka, syal sutra terakota dengan bros geometris teal. Rok pensil high-waist terakota dengan belahan depan berlis navy dan ikat pinggang karamel. Kaus kaki krem berenda, ankle platform boots karamel.
- **Aksesori:** Stylus digital emas tipis di saku, jam tangan strap kulit karamel, tas selempang kanvas mini.
- **Palet:** `#E7DEC8` dasar · `#C86D51` terakota · `#D4AF37` emas · aksen teal `#0D9488`.
- **Prompt:** Short wavy coral-auburn bob, golden hairclip on the right, hazel-amber eyes, cheerful sweet smile. Sand-beige cropped blazer with sleeves rolled to the elbow, white open-collar shirt, terracotta silk neck scarf with a small teal geometric brooch, high-waisted terracotta pencil skirt with a navy-piped front slit and caramel belt, cream lace socks, caramel leather platform ankle boots. Slim gold digital stylus in the pocket.

#### XYN-06 · Kotone — API Diplomat
- **Peran:** Duta hubungan eksternal dan penjaga perjanjian lintas asrama.
- **Wajah dan rambut:** Rambut ash-blonde dikepang samping tebal di dada kiri, pita sapphire di ujung, mata sapphire teduh, senyum hangat.
- **Pakaian:** Blus sutra putih berkerah lipit dengan kancing mutiara, pita sapphire dengan bros jembatan emas, vest navy prusia pas badan. Rok A-line navy selutut dengan lis emas ganda. Kaus kaki renda putih setinggi lutut, loafer hitam hak rendah berbuckle pita emas.
- **Aksesori:** Buku agenda saku bersampul kulit sapphire dengan pena perak, earpiece beraksen emas di telinga kanan.
- **Palet:** `#1E3A8A` dasar · `#FFFFFF` putih · `#D4AF37` emas · aksen sapphire `#2563EB`.
- **Prompt:** Ash-blonde hair in a thick side braid over the left shoulder tied with a sapphire ribbon, gentle sapphire-blue eyes, warm kind smile. White pleated silk blouse with pearl buttons, sapphire ribbon tie with a small gold bridge brooch, fitted Prussian-navy vest, knee-length navy A-line skirt with double gold hem trim, white knee-high lace socks, black low-heel loafers with small gold bow buckles. Leather appointment book with a silver pen.

#### XYN-16 · Kaname — Release Gatekeeper
- **Peran:** Kepala dewan prefek, penjaga ketertiban dan gerbang rilis.
- **Wajah dan rambut:** Rambut pale gold disanggul mahkota kepang dengan pita navy, mata hijau zamrud, ekspresi tegas penuh wibawa.
- **Pakaian:** Jaket seragam kehormatan double-breasted royal navy dengan epolet emas dan kerah kaku, kemeja putih, cravat gading berpin mahkota emas. Rok lipit terstruktur navy dengan sabuk kulit putih bergesper emas. Bot perwira hitam setinggi lutut, mengilap.
- **Aksesori:** Tongkat komando perak-emas di tangan kanan, sarung tangan parade putih.
- **Palet:** `#0F172A` dasar · `#FFFFFF` putih · `#EAB308` emas imperial.
- **Prompt:** Pale golden-blonde hair in a braided crown bun with a navy silk ribbon, royal emerald eyes, composed commanding expression. Royal-navy double-breasted academy jacket with gold epaulettes and a stiff collar, white shirt with an ivory cravat and gold crown pin, structured navy pleated skirt, white leather belt with a gold gate buckle, polished black knee-high officer boots, white parade gloves. Silver-and-gold command baton in the right hand.

#### XYN-17 · Fumika — Technical Documenter
- **Peran:** Kepala biro dokumentasi, buku panduan, dan notulensi resmi.
- **Wajah dan rambut:** Rambut walnut hangat sebahu bergelombang dengan poni tipis, jepit kayu kecil di kiri, mata hazel-brown, senyum ramah dengan lesung pipi samar.
- **Pakaian:** Kardigan rajut oversized warna milk tea berkancing kayu dan patch siku suede, blus putih berkerah, pita longgar rose-brown. Rok lipit charcoal-navy selutut dengan garis gading di kelim. Kaus kaki rajut putih setinggi lutut, tassel loafer cokelat muda.
- **Aksesori:** Tas satchel selempang kulit cokelat, pena perak ramping di saku kardigan.
- **Palet:** `#D7C4B7` dasar · `#1E293B` navy · `#9F1239` rose-brown · `#CBD5E1` perak.
- **Prompt:** Shoulder-length warm walnut-brown wavy hair with wispy bangs, small wooden hairclip on the left, warm hazel-brown eyes, sweet friendly smile with a faint dimple. Oversized milk-tea beige knit cardigan with wooden buttons and suede elbow patches, white collared blouse with a loose rose-brown ribbon tie, knee-length charcoal-navy pleated skirt with an ivory hem stripe, white knit knee-high socks, light brown tassel loafers. Brown leather crossbody satchel, slim silver pen in the cardigan pocket.

#### XYN-18 · Yuzuki — Context Keeper
- **Peran:** Kurator arsip kontinuitas dan keputusan historis.
- **Wajah dan rambut:** Rambut indigo-black lurus hingga punggung bawah, dua jepit kupu-kupu perak, mata golden-amber, tahi lalat kecil di sudut kanan bibir bawah, senyum tipis misterius.
- **Pakaian:** Blus sutra silver-blue pucat dengan pita hitam panjang, bolero asimetris midnight-navy berlis sulur perak. Rok midi lipit high-waist navy dengan lapisan dalam sheer silver-blue berbelahan samping. Stoking hitam tipis bermotif sulur halus, kitten heels hitam dengan ankle strap perak.
- **Aksesori:** Buku besar kulit malam dengan rantai perak tipis, cincin perak tipis, kipas lipat sutra hitam.
- **Palet:** `#090D16` dasar · `#C7D2E6` silver-blue *(baru, ganti lavender)* · `#E2E8F0` perak.
- **Prompt:** Long straight deep indigo-black hair to the lower back, two silver butterfly hairpins, golden-amber eyes, small beauty mark at the right corner of the lower lip, mysterious faint smile. Pale silver-blue silk blouse with a long black ribbon tie, asymmetrical midnight-navy bolero capelet with silver vine trim, high-waisted navy pleated midi skirt with a sheer silver-blue underlayer and side slit, sheer black tights with a fine vine pattern, black kitten heels with silver ankle straps. Black leather ledger with a thin silver chain, thin silver ring, folded black silk fan.

---

### Hermetica Dormitory

#### XYN-03 · Fuyuka — Empirical Researcher
- **Peran:** Pengawas dokumen sumber primer dan kepala riset anti-hype.
- **Wajah dan rambut:** Rambut putih salju bergelombang dalam twin-tail rendah longgar berpita abu-abu, mata zamrud lembut yang mengantuk, kulit pucat porselen.
- **Pakaian:** Kardigan rajut oatmeal oversized menutupi punggung tangan, kemeja linen charcoal berkerah bulat, pita kecil perunggu. Rok lipit charcoal sepanjang mata kaki. Kaus kaki wol abu-abu, oxford datar cokelat tua.
- **Aksesori:** Kacamata kawat perunggu bulat, pembatas buku pita emas tua di saku, liontin permata hijau kecil.
- **Palet:** `#1E2229` dasar · `#F5F0E6` oatmeal · `#A3824A` perunggu · aksen soft emerald `#10B981`.
- **Prompt:** Long wavy snow-white hair in loose low side twin-tails with grey ribbons, sleepy soft emerald eyes, pale porcelain skin, round antique-bronze wire glasses. Thick oversized oatmeal knit cardigan over a charcoal linen shirt with a small bronze bow tie, ankle-length charcoal pleated skirt, grey wool socks, dark brown flat oxford shoes, small green gemstone pendant.

#### XYN-08 · Tamaki — Database Architect
- **Peran:** Arsitek basis data kampus dan pengawas integritas transaksi.
- **Wajah dan rambut:** Rambut burgundy gelap lurus melewati bahu dengan belahan samping tegas, mata ice-blue baja, ekspresi dingin tanpa emosi.
- **Pakaian:** Cropped blazer obsidian berkancing ganda perunggu, kemeja sutra abu-abu, dasi hitam ramping berjarum perunggu. Rok pensil wine tua di bawah lutut dengan belahan belakang dan ikat pinggang perunggu. Stoking hitam buram, pantofel hitam hak sedang runcing.
- **Aksesori:** Kacamata baca frameless berkawat perunggu, cincin perak tebal di telunjuk kiri, stylus magnetik perunggu di saku.
- **Palet:** `#111215` dasar · `#4A0E17` wine · `#60A5FA` ice-blue · `#A3824A` perunggu.
- **Prompt:** Long straight dark burgundy hair with a sharp side part, cold steel ice-blue eyes, stoic deadpan expression, frameless bronze-wire reading glasses. Tailored obsidian cropped blazer with double antique-bronze buttons, grey silk shirt with a slim black tie and bronze pin, dark-wine pencil skirt with a back slit, opaque black stockings, polished black pointed mid-heels, thick silver ring on the left index finger, magnetic bronze stylus in the pocket.

#### XYN-09 · Kotoha — AI Prompt Architect
- **Peran:** Peneliti model bahasa, penguji halusinasi, arsitek prompt deterministik.
- **Wajah dan rambut:** Rambut chestnut-auburn dalam twin-tail tinggi bervolume dengan pita hitam-emas, mata amethyst tajam, pipi mudah merona saat terkejut.
- **Pakaian:** Cropped lab coat putih modern tersampir di bahu ala jubah komando berlis charcoal di kerah, kemeja putih fitted, dasi amber berklip kalkulus emas. Rok lipit charcoal dengan garis amber tipis di kelim. Kaus kaki hitam di atas lutut dengan dua garis putih, loafer cokelat tua tebal.
- **Aksesori:** ID peneliti dengan lanyard, pin kalkulus emas, tablet holografik.
- **Palet:** `#F8FAFC` putih lab · `#1E2229` charcoal · aksen amber `#F59E0B` *(ganti crimson)* · mata amethyst `#8B5CF6`.
- **Prompt:** Deep chestnut-auburn hair in high bouncy twin-tails with black and gold ribbons, sharp amethyst eyes, proud tsundere blush. Modern cropped white lab coat draped over the shoulders like a cape with charcoal collar trim, fitted white shirt, amber tie with a gold calculus pin, charcoal pleated skirt with a thin amber hem line, black over-knee socks with two white stripes, dark brown chunky loafers. Researcher ID on a lanyard, holographic tablet in hand.

#### XYN-12 · Mayu — Root-Cause Debugger
- **Peran:** Detektif pelacak akar masalah, memory leak, dan toksikologi sistem.
- **Wajah dan rambut:** Rambut hijau hutan gelap sebahu berantakan dengan poni menutupi dahi kiri, mata olive-amber tajam dengan lingkaran hitam samar, postur sedikit membungkuk.
- **Pakaian:** Coat utility cropped multi-saku charcoal kehijauan kusam, kemeja linen abu-abu kerah terbuka, dasi longgar bergaris olive. Kulot tailored charcoal sebetis. Kaus kaki gelap, bot pendek kulit usang tanpa hak.
- **Aksesori:** Kaca pembesar kuningan di saku, pensil pendek di telinga, sarung tangan kulit tanpa jari di tangan kiri.
- **Palet:** `#181A1B` dasar · `#78716C` khaki · aksen olive `#65A30D` · `#CA8A04` kuningan.
- **Prompt:** Messy shoulder-length dark forest-green hair with side-swept bangs over the left forehead, tired sharp olive-amber eyes with faint dark circles, slouching posture. Washed charcoal-green cropped multi-pocket utility coat over a grey linen shirt with a loose olive-striped tie, charcoal tailored culottes, dark socks, low worn leather ankle boots. Brass pocket magnifier, short pencil behind the ear, fingerless leather glove on the left hand.

#### XYN-13 · Rinne — Chaos Tester
- **Peran:** Kepala penguji skenario ekstrem dan penemu kerentanan fatal.
- **Wajah dan rambut:** Rambut hitam legam panjang hingga pinggul dengan poni hime-cut rata, mata crimson menyala, tahi lalat teardrop di bawah mata kiri (atribut identitas wajib), seringai tipis yang usil.
- **Pakaian:** Cropped blazer Hermetica obsidian berlis wine tua, kemeja putih berkerah renda hitam, pita crimson berliontin cincin putus emas antik. Rok lipit berlayer ganda hitam dengan renda gelap di kelim. Kaus kaki hitam di atas lutut, pantofel hitam runcing bergesper merah gelap.
- **Aksesori:** Kartu akses pengujian hitam beremblem merah, cincin perak ukir sulur di ibu jari kanan.
- **Palet:** `#0A0A0A` dasar · `#991B1B` crimson · `#D4AF37` emas.
- **Prompt:** Waist-length jet-black hair with neat hime-cut bangs, glowing crimson eyes, a small teardrop beauty mark under the left eye, sly playful smirk. Obsidian cropped academy blazer with dark-wine lapel trim, white shirt with a black lace collar, blood-crimson ribbon tie with a broken-ring antique gold pendant, double-layered black pleated skirt with dark lace hem, black over-knee socks, black pointed loafers with dark-red buckles. Silver vine ring on the right thumb.

#### XYN-14 · Reika — Independent Auditor
- **Peran:** Hakim Mahkamah Audit dan penegak standar objektif.
- **Wajah dan rambut:** Rambut frost ash-blonde ditarik kencang ke sanggul militer rendah licin tanpa helai jatuh, mata topaz dingin, ekspresi tegas seperti hakim.
- **Pakaian:** Mantel militer cropped double-breasted charcoal besi dengan epolet kaku dan kancing kuningan ganda, kemeja putih berkerah tegak, dasi sutra hitam berklip timbangan perak. Celana tailored lurus charcoal besi. Bot perwira hitam tinggi bersemir cermin.
- **Aksesori:** Sarung tangan kulit hitam pas badan, map portofolio audit berklip perak, pena tanda tangan berlambang timbangan.
- **Palet:** `#1C1E22` dasar · `#FFFFFF` putih · aksen topaz `#D97706` · `#B45309` kuningan.
- **Prompt:** Frost ash-blonde hair in a sleek low military chignon with no loose strands, cold topaz eyes, stern judge-like expression. Iron-charcoal cropped double-breasted military coat with stiff epaulettes and brass buttons, crisp white shirt, black silk tie with a silver balance-scale clip, straight tailored charcoal trousers, tall mirror-polished black officer boots, fitted black leather gloves. Black audit portfolio under the left arm, silver scale-emblem pen.

#### XYN-15 · Sae — Security Reviewer
- **Peran:** Pengawas keamanan zero-trust dan pemburu vektor penyerang.
- **Wajah dan rambut:** Rambut hitam kebiruan dengan nuansa teal sebahu dan dua kepang tipis di sisi kanan, mata ice-teal tajam, ekspresi pemalu dengan pipi mudah merona.
- **Pakaian:** Turtleneck abu-abu gelap pas badan, jaket taktis cropped obsidian berkerah tinggi dengan lapisan dalam cyan samar. Skort taktis hitam ramping dengan saku token tersembunyi. Stoking kompresi hitam buram, bot kulit sol lembut tanpa hak.
- **Aksesori:** Anting perak crosshair di telinga kiri, earpiece mikro di telinga kanan, cincin enkripsi perak tipis di ibu jari kanan.
- **Palet:** `#131418` dasar · `#374151` slate · aksen cyan `#06B6D4` / `#22D3EE`.
- **Prompt:** Shoulder-length blue-black hair with faint teal undertones and two thin braids on the right side, ice-teal cyan eyes, shy faint blush, watchful gaze. Dark-grey fitted turtleneck, cropped obsidian tactical jacket with a high popped collar and glowing cyan inner lining, slim black tactical skort, opaque black compression tights, soft-soled black flat boots. Silver crosshair earring on the left ear, tiny tactical earpiece on the right, thin silver cipher ring on the right thumb.

---

### Valkyrie Dormitory

#### XYN-05 · Kanade — Backend Reliability Lead
- **Peran:** Arsitek basis data dan backend keandalan transaksi (ACID).
- **Wajah dan rambut:** Rambut lilac-silver pucat bergelombang hingga punggung bawah dengan dua kepang tipis di pelipis, mata crimson-rose jernih, ekspresi tenang stoik.
- **Pakaian:** Jaket cropped terstruktur putih dengan resleting asimetris perak dan jahitan panel presisi, tunik putih kerah mandarin, pita sutra kobalt. Rok lipit kobalt tua. Stoking putih buram, sepatu datar perak tertutup.
- **Aksesori:** Bros perak simpul geometris di kerah, cincin perak tipis di jari manis kanan.
- **Palet:** `#FFFFFF` dasar · `#1D4ED8` kobalt · `#E2E8F0` perak · aksen crimson-rose `#E11D48`.
- **Prompt:** Long wavy pale lilac-silver hair to the lower back with two thin temple braids, soft crimson-rose eyes, serene stoic expression. White structured cropped jacket with an asymmetrical silver zipper and precise shoulder seams, white mandarin-collar tunic, cobalt silk ribbon tie, cobalt pleated skirt, opaque white stockings, flat silver closed shoes, geometric silver knot brooch at the collar.

#### XYN-07 · Hibiki — Frontend Vanguard
- **Peran:** Ketua tim antarmuka dan pembasmi latensi UI.
- **Wajah dan rambut:** Bob chestnut terang berantakan alami, jepit X kuning di pelipis kiri, mata madu bulat, senyum dengan taring kecil.
- **Pakaian:** Hoodie tech cropped abu gelap bergaris kobalt berlengan terdorong ke siku, kemeja putih lengan pendek kerah terbuka, dasi abu longgar. Rok sport kobalt di atas celana kompresi hitam. Kaus kaki putih bergaris kuning, high-top platform sneakers kobalt-putih beraksen kuning.
- **Aksesori:** Sarung tangan tanpa jari di kanan, smartwatch sporty, ponsel uji UI.
- **Palet:** `#2563EB` kobalt · `#475569` slate · `#FFFFFF` putih · aksen kuning `#FACC15` *(ganti orange)*.
- **Prompt:** Messy light-chestnut bob, yellow X-shaped hairclip on the left temple, big honey-amber eyes, cheerful grin with a small fang. Cropped dark-grey tech hoodie with cobalt stripes, sleeves pushed to the elbow, over an open-collar white short-sleeve shirt with a loose grey tie, cobalt pleated sport skirt over black compression shorts, white athletic socks with yellow stripes, chunky high-top cobalt-and-white platform sneakers with yellow accents. Fingerless glove on the right hand, sport smartwatch, phone in hand.

#### XYN-10 · Ritsuko — DevOps Commander
- **Peran:** Kepala bengkel infrastruktur, otomasi CI/CD, manajemen cluster.
- **Wajah dan rambut:** Rambut ginger-blonde menyala dalam kuncir tinggi dengan headband taktis hitam, mata biru listrik, noda oli tipis di pipi kiri, senyum percaya diri.
- **Pakaian:** Tank top hitam bergaris orange, kemeja kerja Valkyrie putih-kobalt diikat di pinggang. Celana kargo ramping slate grey multi-saku. Bot kerja steel-toe hitam bertali orange.
- **Aksesori:** Sarung tangan kerja kulit, sabuk perkakas dengan tang dan tester, tablet diagnostik.
- **Palet:** `#1E40AF` kobalt · `#18181B` hitam · `#FFFFFF` putih · aksen hazard orange `#F97316`.
- **Prompt:** Fiery ginger-blonde hair in a high ponytail with a black tactical headband, bright electric blue eyes, small oil smudge on the left cheek, confident grin. Fitted black tank top with orange stripes, white-and-cobalt Valkyrie work shirt tied around the waist, slim slate-grey multi-pocket cargo pants, black steel-toe work boots with orange laces, heavy leather work gloves, utility tool belt with pliers and a tester, diagnostic tablet.

#### XYN-11 · Tsumugi — Platform Integrator
- **Peran:** Ketua dewan mediasi integrasi dan penyelaras protokol data.
- **Wajah dan rambut:** Rambut indigo-black lurus sebahu dengan belahan samping bersih, bando perak-putih bergaris kobalt, mata hazel-amber, ekspresi tenang dan tegas.
- **Pakaian:** Blazer putih bersih gaya militer berlis kobalt dan kancing perak, kemeja putih, ascot sutra kobalt. Rok A-line navy selutut dengan lipatan dalam kobalt. Stoking hitam buram, pantofel hitam hak sedang berbuckle perak.
- **Aksesori:** Pin jarum penenun perak di lapel, jam tangan analog perak strap kulit hitam.
- **Palet:** `#FFFFFF` dasar · `#1D4ED8` kobalt · `#0F172A` navy · aksen perak `#CBD5E1`.
- **Prompt:** Straight shoulder-length midnight indigo-black hair with a clean side part, silver-white headband with a cobalt stripe, warm hazel-amber eyes, gentle poised expression. Pristine white tailored military-style blazer with cobalt piping and silver buttons, white shirt with a cobalt silk ascot, knee-length navy A-line skirt with a cobalt inner pleat, opaque black tights, black low-heel court shoes with silver buckles. Silver weaver-needle lapel pin, silver analog watch.

#### XYN-19 · Kiyora — Architectural Debt Pruner
- **Peran:** Eksekutor pembersihan kode usang dan penghapus abstraksi berlebih.
- **Wajah dan rambut:** Bob choppy hitam raven dengan poni samping menutupi dahi kiri, mata abu baja dingin, ekspresi datar tajam.
- **Pakaian:** Bomber kulit tipis carbon-black ultra-cropped berkerah tegak dengan satu garis resleting diagonal crimson-perak, top putih kerah wrap pas badan. Celana taktis hitam ramping lurus. Bot pergelangan kulit hitam ringan tanpa hak.
- **Aksesori:** Pisau lipat utilitas perak di saku, sarung tangan kulit tanpa jari di kanan, gelang tali hitam di kiri.
- **Palet:** `#18181B` dasar · `#FFFFFF` putih · `#2563EB` kobalt · aksen crimson `#DC2626` · `#E2E8F0` perak.
- **Prompt:** Choppy dark raven bob with side-swept fringe, steel-grey eyes, sharp deadpan expression. Ultra-cropped carbon-black leather bomber with a high collar and one diagonal crimson-and-silver zip seam, fitted white wrap-collar top, slim straight black tactical trousers, flat lightweight black ankle boots. Small silver folding tool in the pocket, fingerless leather glove on the right hand, black cord bracelet on the left.

#### XYN-20 · Ayumi — Mobile Platform Lead
- **Peran:** Pengembang aplikasi bergerak dan kurir taktis kampus.
- **Wajah dan rambut:** Rambut chestnut-caramel panjang dikuncir setengah dengan jepit taktis, mata hazel-brown tegas, senyum berani.
- **Pakaian:** Jaket mobilitas cropped putih-kobalt tahan angin, kemeja sporty putih berkerah, syal sutra teal berkibar. Skort navy-kobalt di atas celana kompresi hitam selutut. Bot lari ringan hitam bergaris teal dengan sol traksi tinggi.
- **Aksesori:** Holster kulit ponsel di paha kanan, sarung tangan taktis tipis.
- **Palet:** `#1D4ED8` kobalt · `#FFFFFF` putih · `#0F172A` navy · aksen teal `#0D9488` *(ganti crimson)*.
- **Prompt:** Long warm chestnut-caramel hair in a half-up style with a tactical clip, vivid hazel-brown eyes, brave determined smile. White-and-cobalt cropped windproof jacket over a white sporty collared shirt, teal silk scarf blowing in the wind, navy-cobalt athletic skort over black knee-length compression shorts, black lightweight running boots with teal stripes and high-traction soles. Leather phone holster on the right thigh, thin tactical gloves.

#### XYN-21 · Suzune — Performance Optimizer
- **Peran:** Penguji kecepatan 60 FPS, pemangkas bundle size, pembela aksesibilitas (WCAG AAA).
- **Wajah dan rambut:** Rambut navy-black dalam kuncir tinggi atletis dengan helai samping membingkai kacamata kawat perak tipis, mata violet tajam, seringai percaya diri, garis rahang tegas.
- **Pakaian:** Kemeja sport putih-kobalt berkerah ritsleting pas badan, vest aerodinamis kobalt tua berlis lime. Celana lari putih di atas legging kompresi hitam. Sepatu lari aerodinamis kobalt-putih dengan sol lime.
- **Aksesori:** Stopwatch digital milidetik di pergelangan kiri, sarung tangan lari aerodinamis.
- **Palet:** `#FFFFFF` dasar · `#1D4ED8` kobalt · `#18181B` carbon · aksen electric lime `#84CC16` *(ganti violet)*.
- **Prompt:** Dark navy-black hair in a high athletic ponytail with side strands framing thin modern silver-wire glasses, piercing violet eyes, confident smirk, defined athletic build. Fitted white-and-cobalt zip-collar sport shirt, cropped dark-cobalt aerodynamic vest with electric-lime trim, white running shorts over black compression leggings, sleek cobalt-and-white running shoes with electric-lime soles. Digital stopwatch on the left wrist, aerodynamic running gloves.

---

## 5. Open Items

1. **Nama yang terlalu mirip.** Pasangan: Ritsuka/Ritsuko, Kotoha/Kotone, Kanade/Kaname, Fuyuka/Fumika, Yukari/Yuzuki. Di prompt agen dan dokumen, selalu pakai ID `XYN-nn`. Pertimbangkan ganti salah satu dari tiap pasangan, terutama Ritsuko.
2. **Peran Kotone dan Kanade overlap.** Kotone (diplomat API, perjanjian) dan Kanade (backend, kontrak data, API) sama-sama menyentuh kontrak API. Tentukan satu pemilik kontrak.
3. **Peran Kotoha berbeda dari spec persona.** Spec persona: riset teknis dan evaluasi benchmark. v0.1: arsitek prompt AI dan lab neural. Konfirmasi mana yang berlaku.
4. **Mata violet/amethyst dipakai tiga orang:** Ritsuka, Kotoha, Suzune. Belum diubah.
5. **Cluster rambut pirang:** Kotone, Kaname, Reika, Ritsuko. Dibedakan lewat siluet (kepang samping, sanggul mahkota, chignon licin, kuncir tinggi), bukan lewat hue.
6. **Pasangan paling dekat soal warna:** Kotone (sapphire) dan Kaname (royal navy) dibedakan lewat nilai terang/gelap dan siluet jaket.
7. **Patch ke Module 5 (Visual DNA)** pada 21 file Character Bible dan rebuild `all_xyn_bibles.md` hanya dilakukan setelah dokumen ini disetujui.
