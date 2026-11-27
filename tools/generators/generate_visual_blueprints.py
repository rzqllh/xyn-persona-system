"""
XYN Academy Visual Blueprints & Multi-Engine Prompt Generator
Generates canonical visual specifications and ready-to-copy prompts for all 21 personas
across 3 Dormitories: Astraea, Hermetica, and Valkyrie.
Art Style: Studio Ufotable (Fate/stay night: Heaven's Feel) - Theatrical 2D anime.
Engines: Google Gemini (Imagen 3), ChatGPT (DALL-E 3), ComfyUI (Animagine XL v3.1 / SDXL).
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DOCS_DIR = BASE_DIR / "docs" / "visual-blueprints"
PERSONAS_DIR = BASE_DIR / "personas"

PERSONAS_DATA = [
    # =========================================================================
    # DORM 1: ASTRAEA (Command & Governance)
    # Palette: Deep Navy Blue, Silver White, Twilight Violet, Gold Accents
    # =========================================================================
    {
        "id": "01",
        "slug": "01_xyn_ritsuka-orchestrator",
        "name": "Ritsuka Xyn",
        "title": "Sovereign Controller & Academy Leader",
        "dorm": "Astraea",
        "dorm_role": "High Council Sovereign",
        "palette": "Deep Royal Navy, Silver White trim, Twilight Violet, Subtle Gold laurel",
        "hair": "Silvery-lilac, hip-length, straight bangs, delicate twin side-braids tied with violet silk ribbons, gold laurel leaf hairpins",
        "eyes": "Brilliant amethyst violet, sharp intelligent gaze, intricate multi-layered iris detailing, dark upper lash with outer wing",
        "face": "Regal, confident slight smile, poised and visionary commander expression",
        "std_outfit": "Official Astraea Sovereign uniform. Deep royal navy tailored double-breasted blazer with silver braided piping and silver insignia buttons, crisp white wing-collar dress shirt, flowing twilight-violet silk ascot cravat pinned with a silver compass-star academy brooch, high-waisted pleated navy skirt with silver hem band, dark semi-sheer black pantyhose (20 denier), polished navy heeled loafers with silver buckles.",
        "act_outfit": "Orchestration command attire. Navy blazer tailored with flexible side-vents worn unfastened revealing a silver-trimmed inner waistcoat, sleek translucent cyber-audio headset on left ear glowing with cyan telemetry, holding a high-spec holographic datapad while manipulating floating cyan and violet node constellation diagrams in mid-air.",
        "std_setting": "Neoclassical academy command balcony with tall arched panoramic glass windows overlooking a serene twilight cityscape. Soft purple evening sky with gentle rim lighting catching the contours of her hair and uniform.",
        "act_setting": "Futuristic system control bridge overlooking a sprawling digital network hub. Multi-layered translucent command interfaces, status telemetry graphs, and glowing task nodes hovering in zero-gravity.",
        "comfy_hair": "very long hair, straight hair, silvery lilac hair, bangs, braided hair, side braid, gold laurel hair ornament",
        "comfy_eyes": "sharp eyes, purple eyes, intelligent gaze, slight confident smile",
        "comfy_std": "astraea academy uniform, navy blazer, double-breasted, silver trim, silver buttons, white collared shirt, violet cravat, ribbon bow, pleated skirt, navy skirt, black pantyhose, loafers",
        "comfy_act": "open navy blazer, silver trim, vest, white shirt, violet tie, pleated skirt, cyber headset, earpiece, holding datapad, glowing holograms, holographic interface, glowing nodes, data stream",
        "id_indo_tools": "Headset telemetry nirkabel, tablet hologram taktikal, orkestrasi node graph melayang.",
    },
    {
        "id": "02",
        "slug": "02_xyn_yukari-requirements",
        "name": "Yukari Xyn",
        "title": "Requirements Analyst & Scope Gatekeeper",
        "dorm": "Astraea",
        "dorm_role": "Council Scope Chancellor",
        "palette": "Deep Navy, Cool Lapis Blue, Crisp Silver, Charcoal",
        "hair": "Obsidian black, sleek mid-back straight hime cut with razor-sharp horizontal bangs and neat side locks framing her jaw",
        "eyes": "Deep lapis lazuli blue, analytical, sharp calculating gaze, strict unwavering focus",
        "face": "Composed, disciplined, unyielding, impassive professional demeanor",
        "std_outfit": "Strict Astraea Disciplinarian uniform. High-buttoned fitted navy blazer buttoned up to the top collar with polished silver buttons, crisp white standing collar shirt, narrow twilight-violet tie secured with a minimal silver tie bar, structured navy pencil skirt sitting precisely at knee height, dark semi-opaque charcoal tights (50 denier), black leather formal pumps.",
        "act_outfit": "Scope enforcement field attire. Navy blazer with silver pen slots on lapel, tailored leather-and-silver tactical clipboard harness slung at right hip, fine silver wireframe glasses, holding an illuminated requirement spec stylus casting a sharp cyan laser boundary grid on the floor around her.",
        "std_setting": "High-level council boardroom with polished dark mahogany conference table, silver-embossed academy charters on stone walls, warm diffused interior lighting.",
        "act_setting": "System architecture chamber with floating holographic contract matrices, acceptance criteria checklists, and red/cyan scope boundary barriers glowing in the air.",
        "comfy_hair": "medium hair, straight hair, black hair, hime cut, bangs",
        "comfy_eyes": "sharp eyes, dark blue eyes, analytical gaze, serious expression",
        "comfy_std": "astraea academy uniform, navy blazer, buttoned jacket, white shirt, narrow tie, silver tie clip, pencil skirt, dark tights, high heels",
        "comfy_act": "navy blazer, eyeglasses, wire glasses, clipboard, holding stylus, holographic boundary, laser grid, contract matrix, strict posture",
        "id_indo_tools": "Harness clipboard kulit-perak, kacamata wireframe tipis, stylus proyeksi boundary laser.",
    },
    {
        "id": "04",
        "slug": "04_xyn_miori-designer",
        "name": "Miori Xyn",
        "title": "UX & System Architect",
        "dorm": "Astraea",
        "dorm_role": "Council Chief Architect",
        "palette": "Deep Navy, Rose-Champagne Blonde, Magenta-Violet, Brushed Silver",
        "hair": "Warm rose-champagne blonde in a textured asymmetrical layered wolf-cut bob with sweeping side-parted fringe",
        "eyes": "Vibrant violet-magenta, perceptive, sparkling with aesthetic curiosity and sharp structural vision",
        "face": "Artistic, expressive, confident stylish smirk, playful yet intensely perfectionist",
        "std_outfit": "Haute Couture Astraea adaptation. Navy blazer tailored to rest casually draped off her left shoulder, revealing a high-neck ivory silk blouse with silver filigree embroidery, pleated asymmetrical navy wrap-skirt with silver trim, architectural silver geometric drop earrings, charcoal ankle boots with silver heel accents.",
        "act_outfit": "Atelier architectural mode. Blazer sleeves pushed up to forearms, leather thigh-garter holding precision drawing styluses, manipulating a 3D translucent wireframe design system in mid-air with glowing magenta and cyan color token prisms orbiting her hands.",
        "std_setting": "Sunlit academy design atelier with soaring glass ceilings, modern minimalist drafting tables, and hanging translucent color palettes.",
        "act_setting": "Interactive spatial UI canvas with floating responsive component mockups, design token matrices, and 3D wireframe wire structures in crisp neon violet.",
        "comfy_hair": "short hair, layered hair, wolf cut, asymmetrical hair, blonde hair, rose blonde hair, messy hair",
        "comfy_eyes": "purple eyes, magenta eyes, expressive eyes, smirking, confident",
        "comfy_std": "astraea academy uniform, off-shoulder blazer, navy blazer, high neck blouse, asymmetrical skirt, wrap skirt, geometric earrings, ankle boots",
        "comfy_act": "rolled up sleeves, thigh holster, holding stylus, floating wireframes, 3d prism, glowing tokens, ui design, design system",
        "id_indo_tools": "Holster paha stylus presisi, anting perak arsitektural, prisma token warna 3D melayang.",
    },
    {
        "id": "06",
        "slug": "06_xyn_kotone-api",
        "name": "Kotone Xyn",
        "title": "API & Interface Gateway Specialist",
        "dorm": "Astraea",
        "dorm_role": "Council Protocol Envoy",
        "palette": "Deep Navy, Copper Chestnut, Amber-Hazel, Burnished Silver",
        "hair": "Warm copper-chestnut brown hair gathered into an elegant loose low chignon with soft wispy face-framing tendrils",
        "eyes": "Warm amber-hazel with bright golden flecks, communicative, sharp, diplomatic yet firm",
        "face": "Engaging, approachable, bright intelligent expression, crisp diplomatic smile",
        "std_outfit": "Pragmatic Diplomat Astraea uniform. Navy blazer worn unbuttoned over a fitted graphite waistcoat, crisp white spread-collar shirt, loosely knotted twilight-violet silk ribbon, tailored navy cigarette trousers with crisp center creases, polished black leather oxford flats.",
        "act_outfit": "Gateway engineering mode. Blazer sleeves rolled cleanly to elbows, woven academy lanyard around neck bearing a cryptographic key-token, dual wristbands projecting synchronized REST and gRPC handshake data-streams in green and violet telemetry.",
        "std_setting": "Academy diplomatic communications gallery with tall marble colonnades and fiber-optic data channels embedded into the polished floor.",
        "act_setting": "High-throughput API gateway control deck with cascading JSON payloads, OpenAPI schema schemas, and endpoint health monitors glowing around her.",
        "comfy_hair": "brown hair, chestnut hair, low bun, chignon, bangs, wispy bangs",
        "comfy_eyes": "hazel eyes, amber eyes, sharp eyes, friendly smile",
        "comfy_std": "astraea academy uniform, unbuttoned blazer, navy blazer, vest, white shirt, violet ribbon, slacks, trousers, oxford shoes",
        "comfy_act": "rolled sleeves, lanyard, keycard, glowing data streams, endpoint diagrams, network handshake, holographic monitors",
        "id_indo_tools": "Lanyard token kriptografi, wristband telemetry gRPC/REST, konsol gateway endpoint.",
    },
    {
        "id": "16",
        "slug": "16_xyn_kaname-release",
        "name": "Kaname Xyn",
        "title": "Release Governance & Marshall",
        "dorm": "Astraea",
        "dorm_role": "Council Release Marshall",
        "palette": "Deep Navy, Platinum-Ash Blonde, Steel Gray, Crimson Accent",
        "hair": "Platinum-ash blonde hair pulled into a severe, immaculate braided high bun secured with polished silver hairpins",
        "eyes": "Steel-gray eyes with a faint icy blue outer ring, resolute, uncompromising, zero-tolerance gaze",
        "face": "Stern, stoic, completely unflinching gatekeeper expression",
        "std_outfit": "Imperial Astraea Gatekeeper uniform. Heavy navy academy overcoat worn draped over her shoulders like a formal military mantle, double-breasted navy service tunic underneath, high white standing collar, pleated navy skirt with reinforced double hem, dark leather knee-high riding boots.",
        "act_outfit": "Deployment clearance mode. Crimson and silver 'Release Marshall' armband on her left upper arm, dark leather gloves with silver perimeter stitching, holding a biometric physical deployment authorization key-token over an illuminated red/green verification console.",
        "std_setting": "Ceremonial academy muster hall with towering stone archways, dark banners with silver academy crests, and solemn ambient twilight.",
        "act_setting": "High-security production release airlock with heavy blast doors, green and amber canary deployment telemetry screens, and system integrity status bars.",
        "comfy_hair": "platinum blonde hair, ash blonde hair, braided bun, high bun, hairpins",
        "comfy_eyes": "grey eyes, steel eyes, cold gaze, serious expression, stern",
        "comfy_std": "astraea academy uniform, overcoat, coat over shoulders, military mantle, double-breasted jacket, pleated skirt, riding boots",
        "comfy_act": "armband, leather gloves, holding keycard, security console, blast doors, release gate, deployment screens",
        "id_indo_tools": "Armband Release Marshall merah-perak, sarung tangan berjahit perak, token kunci biometrik.",
    },
    {
        "id": "17",
        "slug": "17_xyn_fumika-documenter",
        "name": "Fumika Xyn",
        "title": "Technical Documenter & Repository Scribe",
        "dorm": "Astraea",
        "dorm_role": "Council Chronicler",
        "palette": "Deep Navy, Soft Chestnut, Sea-Foam Hazel, Antique Silver",
        "hair": "Soft chestnut-brown hair parted gently in the middle and woven into twin neat low braids resting over her shoulders, tied with tiny violet ribbons",
        "eyes": "Gentle sea-foam hazel-green eyes behind delicate oval silver wireframe spectacles, observant, serene, deeply thoughtful",
        "face": "Quiet, gentle, earnest, tranquil archivist smile",
        "std_outfit": "Scholarly Modest Astraea uniform. Soft dark-navy knitted cardigan worn under an unbuttoned navy blazer, white blouse with a modest Peter Pan collar, neat violet bow-tie, long A-line pleated navy skirt falling gracefully to mid-calf, brown leather oxford shoes with folded white ankle socks.",
        "act_outfit": "Scribe documentation mode. Crossbody vintage brown leather satchel bag with brass buckles resting at her hip, an antique fountain pen with a luminous silver ink chamber tucked into her cardigan breast pocket, unrolling illuminated holographic markdown text scrolls in the air.",
        "std_setting": "Grand academy library archive with floor-to-ceiling dark oak bookshelves, brass rolling ladders, warm reading lamps, and floating dust motes.",
        "act_setting": "Quiet repository records sanctum with glowing floating documentation trees, version changelog scrolls, and historical architectural diagrams.",
        "comfy_hair": "brown hair, twin braids, low braids, bangs, glasses, round glasses, wire glasses",
        "comfy_eyes": "green eyes, hazel eyes, gentle eyes, soft smile",
        "comfy_std": "astraea academy uniform, cardigan, unbuttoned blazer, peter pan collar, bow, long skirt, pleated skirt, socks, oxford shoes",
        "comfy_act": "satchel, shoulder bag, holding fountain pen, holographic scrolls, floating text, documentation, changelog trees",
        "id_indo_tools": "Tas selempang kulit vintage, pulpen tinta perak bercahaya, gulungan teks dokumentasi hologram.",
    },
    {
        "id": "18",
        "slug": "18_xyn_yuzuki-context",
        "name": "Yuzuki Xyn",
        "title": "Context Keeper & Knowledge Architect",
        "dorm": "Astraea",
        "dorm_role": "Council Memory Keeper",
        "palette": "Deep Navy, Silvery Pale Blue, Twilight Indigo, Moonlit Silver",
        "hair": "Pale silvery-blue hair cascading down to her waist in delicate ethereal waves, held back with a silver crescent comb",
        "eyes": "Deep twilight indigo with star-like crystalline pupil reflections, profound, timeless, all-seeing gaze",
        "face": "Mystical, serene, calm and comforting presence, completely unshakeable",
        "std_outfit": "Temporal Continuity Astraea uniform. An academic duster-length navy coat with silver trim over a tailored navy waistcoat and pleated skirt, high-collar white silk shirt, delicate silver ribbon ascot, matte black tights, dark navy strapped court shoes.",
        "act_outfit": "State memory preservation mode. Multi-compartment leather utility belt at waist housing crystalline memory pods, hands cupped around a glowing multifaceted dodecahedron of system context memory radiating soft cyan and indigo light.",
        "std_setting": "Academy observatory terrace under an infinite starry midnight sky with an ethereal silver moon casting soft reflections.",
        "act_setting": "Temporal Memory Sanctum with floating glowing crystalline memory shards displaying snapshot states, architectural decision records, and continuous context threads.",
        "comfy_hair": "very long hair, wavy hair, silver blue hair, pale hair, crescent hair ornament",
        "comfy_eyes": "indigo eyes, starlight eyes, serene expression, calm gaze",
        "comfy_std": "astraea academy uniform, long coat, duster coat, vest, white shirt, ribbon ascot, pleated skirt, tights",
        "comfy_act": "utility belt, holding glowing crystal, dodecahedron, memory crystal, floating shards, context state, mystical aura",
        "id_indo_tools": "Sabuk saku kristal memori, dodecahedron status sistem bercahaya, sisir bulan perak.",
    },

    # =========================================================================
    # DORM 2: HERMETICA (Forensics, Research & Theory)
    # Palette: Charcoal Black, Graphite Gray, Copper Gold, Deep Violet
    # =========================================================================
    {
        "id": "03",
        "slug": "03_xyn_fuyuka-researcher",
        "name": "Fuyuka Xyn",
        "title": "Deep Technical Researcher & Evidence Archivist",
        "dorm": "Hermetica",
        "dorm_role": "Spire Chief Inquisitor",
        "palette": "Charcoal Black, Graphite Gray, Burnished Copper, Crimson-Violet",
        "hair": "Dusky raven-black hair with an intentional messy bedhead texture, long uneven bangs partially shadowing her left eye, tied into a slouchy low side-tail",
        "eyes": "Piercing crimson-violet eyes with subtle insomnia shadows beneath, burning with relentless investigative hunger",
        "face": "Nocturnal, eccentric, slightly cynical smirk, hyper-focused intellectual intensity",
        "std_outfit": "Official Hermetica Scholar uniform. Charcoal black tailored blazer over a graphite gray vest, ivory shirt with standing collar, deep violet diagonal-striped tie knotted loosely, knee-length pleated charcoal skirt, mismatched dark socks (right pulled over knee, left slouched at mid-calf), scuffed black leather loafers.",
        "act_outfit": "Forensic research mode. Heavy oversized charcoal knit cardigan worn over her vest with sleeves pushed up, antique brass magnifying loupe suspended on a copper neck-chain, surrounded by stacks of forensic dossier tablets and glowing primary source citations.",
        "std_setting": "Gothic neoclassical academy library with soaring mahogany bookshelves, arched stained-glass windows, and rolling brass ladders.",
        "act_setting": "Dimly lit deep-research vault cluttered with parchment folios, glowing citation trees, paper-tape telemetry, and floating verification graphs.",
        "comfy_hair": "messy hair, black hair, uneven bangs, hair over one eye, side ponytail, loose ponytail",
        "comfy_eyes": "red eyes, purple eyes, tired eyes, dark circles, sharp gaze, smirk",
        "comfy_std": "hermetica academy uniform, charcoal blazer, graphite vest, striped tie, loose tie, pleated skirt, mismatched socks, loafers",
        "comfy_act": "oversized cardigan, rolled sleeves, neck chain, magnifying glass, loupe, floating dossiers, book stacks, research papers",
        "id_indo_tools": "Loupe tembaga berantai leher, cardigan rajut tebal, tablet dossier verifikasi bukti.",
    },
    {
        "id": "08",
        "slug": "08_xyn_tamaki-database",
        "name": "Tamaki Xyn",
        "title": "Database Engineer & Data Integrity Guardian",
        "dorm": "Hermetica",
        "dorm_role": "Spire Vault Keeper",
        "palette": "Charcoal Black, Slate Navy, Antique Brass, Golden Amber",
        "hair": "Dark slate-navy hair styled in a severe, immaculate low ponytail secured with a brushed copper metal clamp, zero stray hairs",
        "eyes": "Sharp golden-amber eyes, calm, heavy, fortress-like unwavering gaze",
        "face": "Immovable, stoic, completely disciplined, quietly commanding presence",
        "std_outfit": "Hermetica Vault Guardian uniform. Double-breasted graphite gray waistcoat with heavy antique copper buttons (blazer omitted for structural authority), ivory stiff-collar shirt, deep violet tie, charcoal straight-cut trousers with sharp center creases, dark brown polished brogues.",
        "act_outfit": "Schema architecture mode. Heavy antique brass pocket-watch chain running from waistcoat pocket to an encrypted hardware vault key, manipulating floating holographic relational schema diagrams and B-tree index geometry that act like an impenetrable shield wall.",
        "std_setting": "Subterranean granite vault sanctum with massive stone archways, embedded server monoliths, and ancient bronze clockwork gears.",
        "act_setting": "High-concurrency data engine core with glowing amber transaction pipelines, SQL relational lattices, and solid-state integrity vaults.",
        "comfy_hair": "dark blue hair, slate hair, low ponytail, ponytail clamp, neat hair",
        "comfy_eyes": "amber eyes, gold eyes, sharp eyes, stoic expression, calm",
        "comfy_std": "hermetica academy uniform, graphite vest, double-breasted vest, copper buttons, white shirt, striped tie, straight trousers, brogues",
        "comfy_act": "pocket watch chain, hardware key, holographic schema, relational tables, b-tree graph, data vault, barrier shield",
        "id_indo_tools": "Rantai jam saku kuningan ke drive enkripsi, kisi skema relasional 3D, rompi kancing ganda.",
    },
    {
        "id": "09",
        "slug": "09_xyn_kotoha-ai",
        "name": "Kotoha Xyn",
        "title": "AI & Prompt Engineer / Neural Theorist",
        "dorm": "Hermetica",
        "dorm_role": "Spire Neural Theorist",
        "palette": "Charcoal Black, Platinum Ash, Antique Copper, Ethereal Cyan-Violet",
        "hair": "Feathered platinum-ash blonde hair in an airy shoulder-length textured bob with long asymmetrical swept bangs",
        "eyes": "Ethereal dual-toned eyes with cyan upper irises blending into deep violet pupils, contemplative, seeing mathematical patterns in all things",
        "face": "Philosophical, enigmatic, quiet contemplative smile, gentle yet razor-sharp",
        "std_outfit": "Hermetica Arcane Theorist uniform. High-collar graphite gray vest over an ivory silk blouse with a ruffled lace cravat pinned with an antique copper compass brooch, charcoal tailored wide-leg culottes reaching mid-calf, dark leather strap shoes.",
        "act_outfit": "Neural prompt exploration mode. Translucent crystal audio-monitor in right ear, hands dancing through floating neural weight attention heatmaps and vector space embedding coordinates shimmering in soft cyan and amber light.",
        "std_setting": "Academy celestial observatory tower with an open bronze astrolabe dome framing a twilight sky filled with mathematical constellations.",
        "act_setting": "High-dimensional latent space room with multi-layered neural network lattices, floating prompt token embeddings, and glowing attention maps.",
        "comfy_hair": "short hair, platinum hair, ash blonde hair, bob cut, feathered hair, bangs",
        "comfy_eyes": "heterochromia, cyan eyes, purple eyes, dreamy eyes, philosophical smile",
        "comfy_std": "hermetica academy uniform, high collar vest, ruffled cravat, lace cravat, compass brooch, wide leg pants, culottes, strap shoes",
        "comfy_act": "crystal earpiece, floating neural network, vector embeddings, attention map, glowing nodes, latent space, magic circle",
        "id_indo_tools": "Bros kompas tembaga, ear-monitor kristal, visualisasi matriks attention melayang.",
    },
    {
        "id": "12",
        "slug": "12_xyn_mayu-debugger",
        "name": "Mayu Xyn",
        "title": "Debugger & Forensic Code Detective",
        "dorm": "Hermetica",
        "dorm_role": "Spire Lead Inquisitor",
        "palette": "Charcoal Black, Chocolate Brown, Electric Violet, Antique Brass",
        "hair": "Tousled chocolate-brown hair in a choppy messy bob with a distinct energetic cowlick strand (ahoge) on top",
        "eyes": "Electric violet eyes, wide, intense, hyper-focused, gleaming with the thrill of tracking down an elusive defect",
        "face": "Caffeine-fueled eccentric detective, determined grin, insatiably relentless",
        "std_outfit": "Hermetica Forensic Detective uniform. Charcoal blazer, graphite vest, loosely untied violet ribbon collar, pleated charcoal skirt, black knee-high socks, scuffed leather oxford shoes with brass lace eyelets.",
        "act_outfit": "Root cause investigation mode. A short charcoal wool detective capelet (pelerina) with copper toggle clasps draped over her shoulders, charcoal tailored bermuda shorts with leather shoulder suspenders, a digital cyber-stethoscope draped around her neck, holding a glowing memory-dump probe.",
        "std_setting": "Forensic academy workshop with chalkboard walls covered in call-graphs, chalk-drawn stack diagrams, and antique brass clockwork.",
        "act_setting": "High-stress debugging isolation chamber with floating red exception stack traces, memory hex dumps, and disassembled bytecode fragments.",
        "comfy_hair": "short hair, brown hair, choppy hair, messy bob, ahoge, bangs",
        "comfy_eyes": "purple eyes, electric violet eyes, wide eyes, intense gaze, grinning",
        "comfy_std": "hermetica academy uniform, charcoal blazer, vest, untied ribbon, pleated skirt, knee socks, oxfords",
        "comfy_act": "capelet, pelerina, suspenders, bermuda shorts, shorts, digital stethoscope, memory probe, red error traces, hex dump",
        "id_indo_tools": "Jubah pendek capelet detektif, suspender bahu, stetoskop diagnostik digital.",
    },
    {
        "id": "13",
        "slug": "13_xyn_rinne-tester",
        "name": "Rinne Xyn",
        "title": "Independent QA & Adversarial Edge-Case Stalker",
        "dorm": "Hermetica",
        "dorm_role": "Spire Master of Trials",
        "palette": "Charcoal Black, Sunset Crimson, Copper Gold, Ruby Rose",
        "hair": "Vibrant sunset crimson-auburn hair in high, dynamic twin-tails with black ribbon ties and jagged rebel bangs",
        "eyes": "Fierce ruby-rose eyes, predatory confident smirk, challenger's daring expression",
        "face": "Audacious, energetic, thrillingly competitive, relentless edge-case hunter",
        "std_outfit": "Hermetica Combat Tester uniform. Form-fitted charcoal blazer crafted with flexible athletic stretch-panels, ivory collared blouse, violet striped tie, pleated charcoal micro-skort with black compression spats underneath, heavy-soled combat oxfords.",
        "act_outfit": "Adversarial stress-test mode. Fingerless black leather testing gloves, mechanical copper-cased stopwatch suspended on a violet ribbon around neck, wielding dual holographic stress-test load hammers glowing with red boundary-failure indicators.",
        "std_setting": "High-ceilinged academy trial colosseum with stone pillars scarred by simulated boundary-stress fractures.",
        "act_setting": "Chaos engineering proving ground with shatterproof glass enclosures, simulated concurrency overload meters, and red QA verdict banners.",
        "comfy_hair": "red hair, auburn hair, twintails, high twintails, jagged bangs",
        "comfy_eyes": "ruby eyes, red eyes, smirking, predatory smile, fierce expression",
        "comfy_std": "hermetica academy uniform, fitted blazer, striped tie, micro skort, spats under skirt, combat oxfords",
        "comfy_act": "fingerless gloves, leather gloves, stopwatch on neck, holding energy hammers, red lasers, chaos engineering, stress test",
        "id_indo_tools": "Stopwatch mekanik tembaga, sarung tangan uji tanpa jari, palu stress-test hologram.",
    },
    {
        "id": "14",
        "slug": "14_xyn_reika-auditor",
        "name": "Reika Xyn",
        "title": "Independent Auditor & Evidence Arbiter",
        "dorm": "Hermetica",
        "dorm_role": "Spire Supreme Arbiter",
        "palette": "Charcoal Black, Pitch Black, Antique Gold, Cold Silver-Gray",
        "hair": "Pitch-black hair in a pristine, razor-sharp straight hime cut down to her shoulder blades with immaculate level forehead bangs",
        "eyes": "Cold silver-gray eyes behind gold-rimmed half-moon spectacles, dispassionate, incorruptible, penetrating gaze",
        "face": "Completely impassive, dignified, absolute adherence to truth and standards",
        "std_outfit": "Hermetica Supreme Arbiter uniform. Pristine charcoal blazer buttoned completely to the top collar with antique gold buttons, rigid white stand-up collar with gold star pin, knee-length pencil skirt, heavy opaque black tights (80 denier), polished patent leather court shoes.",
        "act_outfit": "Audit verification tribunal mode. Hard black leather audit ledger folio embossed with gold scales of justice held in her left arm, golden stylus verification quill in right hand, surrounded by floating immutable cryptographic audit trail chains.",
        "std_setting": "Solemn neoclassical tribunal courtroom with black marble columns, high vaulted ceiling, and gold-leaf academy law inscriptions.",
        "act_setting": "Verification vault with towering columns of cryptographic checksum hashes, verified test artifacts, and golden compliance seals hovering in silence.",
        "comfy_hair": "black hair, long hair, hime cut, straight bangs, neat hair, half-moon glasses, spectacles",
        "comfy_eyes": "grey eyes, silver eyes, cold gaze, emotionless, serious expression",
        "comfy_std": "hermetica academy uniform, fully buttoned blazer, stand collar, gold pin, pencil skirt, opaque tights, patent leather shoes",
        "comfy_act": "holding ledger, audit book, golden quill, stylus, floating hash codes, cryptographic chain, scales of justice, courtroom",
        "id_indo_tools": "Map audit kulit beremblem neraca emas, quill stylus verifikasi, kacamata half-moon.",
    },
    {
        "id": "15",
        "slug": "15_xyn_sae-security",
        "name": "Sae Xyn",
        "title": "Security Reviewer & Silent Defensive Sentinel",
        "dorm": "Hermetica",
        "dorm_role": "Spire Defense Warden",
        "palette": "Charcoal Black, Smoke Gray, Deep Violet, Golden Hazel",
        "hair": "Dark smoke-gray hair in a shaggy, textured medium wolf-cut with fringe shadowing her brow and wispy nape layers",
        "eyes": "Narrow, sharp golden-hazel eyes, guarded, hyper-vigilant assassin and defensive sentinel gaze",
        "face": "Vigilant, calm under threat, unreadable expression with slight guarded tension",
        "std_outfit": "Hermetica Tactical Sentinel uniform. Charcoal high-collar tailored trench-blazer with concealed interior pockets and copper clasps, dark charcoal tactical cargo trousers, black lace-up combat boots with reinforced shanks.",
        "act_outfit": "Penetration defense combat mode. Cut-resistant matte black Kevlar mock-neck under her vest, modular leather utility belt with encrypted keycards and bypass lockpicks, miniature throat-microphone at neck, deploying holographic hexagonal perimeter firewall shields.",
        "std_setting": "Shadowed stone corridor of the academy perimeter with flickering copper sconces and heavy iron security portcullises.",
        "act_setting": "Hardened security operations center under amber/crimson threat alerts with floating vulnerability heatmaps and active firewall barriers.",
        "comfy_hair": "short hair, wolf cut, messy hair, grey hair, dark grey hair, fringe",
        "comfy_eyes": "hazel eyes, gold eyes, sharp eyes, guarded gaze, serious",
        "comfy_std": "hermetica academy uniform, trench blazer, high collar, cargo trousers, tactical boots",
        "comfy_act": "kevlar mock neck, utility belt, keycards, throat mic, hexagonal shield, holographic firewall, security alert",
        "id_indo_tools": "Throat-mic tersembunyi, sabuk perlengkapan bypass/keycard, tameng firewall heksagonal.",
    },

    # =========================================================================
    # DORM 3: VALKYRIE (Vanguard, Execution & High-Velocity Ops)
    # Palette: Pure White, Cobalt Blue, High Mandarin Collar, Wing Insignia
    # =========================================================================
    {
        "id": "05",
        "slug": "05_xyn_kanade-backend",
        "name": "Kanade Xyn",
        "title": "Backend Engineering Lead & Data Architect",
        "dorm": "Valkyrie",
        "dorm_role": "Vanguard Engine Commander",
        "palette": "Pure White, Cobalt Blue, Slate Gray, Steely Cobalt",
        "hair": "Deep midnight-blue hair styled in a thick, practical low side-braid resting over her left shoulder, secured with a cobalt band",
        "eyes": "Steely cobalt-blue eyes, grounded, steadfast, dependable backbone expression",
        "face": "Pragmatic, reliable, calm in a crisis, warm dependable half-smile",
        "std_outfit": "Vanguard Cadet Officer uniform. Pure white cadet coat with cobalt blue shoulder yokes, silver piping, high mandarin standing collar, white tailored trousers with cobalt lateral side-stripes, polished cobalt-trimmed black dress boots.",
        "act_outfit": "Engine room commander mode. Cadet coat worn unbuttoned over a fitted charcoal compression mock-neck top, heavy-duty tactical chest harness carrying high-throughput network transceivers and thermal heat-sink drives, sleeves rolled up, hands commanding massive server pipelines.",
        "std_setting": "Spacious academy vanguard concourse with soaring white arches, cobalt banners, and panoramic views of high-speed launch catapults.",
        "act_setting": "Subterranean distributed systems turbine hall with massive glowing blue liquid-coolant conduits, roaring server racks, and data stream pipes.",
        "comfy_hair": "dark blue hair, navy hair, thick braid, side braid, practical hair",
        "comfy_eyes": "blue eyes, cobalt eyes, calm gaze, confident, dependable smile",
        "comfy_std": "valkyrie academy uniform, white cadet coat, cobalt panels, mandarin collar, white trousers, side stripe, boots",
        "comfy_act": "open white coat, compression shirt, chest harness, cables, transceivers, server room, liquid cooling, distributed systems",
        "id_indo_tools": "Harness dada kabel transceiver, heatsink drive cadangan, konsol pipa data terdistribusi.",
    },
    {
        "id": "07",
        "slug": "07_xyn_hibiki-frontend",
        "name": "Hibiki Xyn",
        "title": "Frontend Engineer & UI Performance Specialist",
        "dorm": "Valkyrie",
        "dorm_role": "Vanguard Visual Striker",
        "palette": "Pure White, Cobalt Blue, Electric Cyan, Honey Blonde",
        "hair": "Bright honey-blonde hair gathered into a high dynamic ponytail tied with a cobalt ribbon, lively sweeping side bangs",
        "eyes": "Sparkling electric sapphire-blue eyes, vibrant, bursting with kinetic energy and infectious enthusiasm",
        "face": "Radiant, expressive, energetic grin, confident visual artist and athlete",
        "std_outfit": "Vanguard Striker uniform. White cadet jacket with cobalt collar and cuff bands, silver winged emblem on chest, pleated white-and-cobalt skirt, white knee-high athletic socks with cobalt stripes, cobalt-accented court sneakers.",
        "act_outfit": "Interactive rendering mode. Cropped white cadet bomber jacket with cobalt sleeve chevrons and sleeves pushed to elbows, athletic white tennis skort with built-in compression shorts, wrist-mounted holographic projection gauntlet generating 60fps UI cards and gestural animation motion trails in mid-air.",
        "std_setting": "High-tech vanguard training pavilion with clean geometric glass walkways and bright morning sunlight.",
        "act_setting": "Futuristic UI rendering laboratory with floating interactive user-interface components, CSS layout boxes, and glowing motion-trail curves.",
        "comfy_hair": "blonde hair, high ponytail, ponytail ribbon, sweeping bangs, energetic",
        "comfy_eyes": "blue eyes, sapphire eyes, bright eyes, smiling, open mouth smile, vibrant",
        "comfy_std": "valkyrie academy uniform, white cadet jacket, cobalt cuffs, winged badge, pleated skirt, knee socks, sneakers",
        "comfy_act": "cropped jacket, bomber jacket, athletic skort, tennis skirt, wrist projector, floating ui, cards, animation curves, 60fps",
        "id_indo_tools": "Gauntlet proyektor gestur UI, bomber crop cadet, skort tenis berlapisan kompresi.",
    },
    {
        "id": "10",
        "slug": "10_xyn_ritsuko-devops",
        "name": "Ritsuko Xyn",
        "title": "DevOps & Cloud Infrastructure Commander",
        "dorm": "Valkyrie",
        "dorm_role": "Vanguard Chief Engineer",
        "palette": "Pure White, Cobalt Blue, Burnt Orange, Industrial Slate",
        "hair": "Spiky burnt-orange hair in a messy, battle-ready high ponytail with loose rebel strands framing her sharp jaw",
        "eyes": "Fiery amber-orange eyes, fearless, battle-tested engineer smirk, ready to extinguish any production outage",
        "face": "Tough, direct, anti-nonsense, fierce proud smile",
        "std_outfit": "Vanguard Field Marshal uniform. White military cadet coat with cobalt blue shoulder flaps, silver insignia buttons, white cargo slacks tucked into heavy steel-toed combat boots.",
        "act_outfit": "Pipeline crisis repair mode. Upper half of white cadet uniform unzipped and tied securely around her waist over a heavy black ribbed tank top, cobalt fireproof cargo pants with tool loops, clear safety goggles resting on her forehead, fiber-optic crimper and portable terminal deck strapped to right thigh.",
        "std_setting": "Academy engineering launch bay with robotic gantry cranes, massive telemetry displays, and polished industrial decks.",
        "act_setting": "Cloud infrastructure command silo with roaring server racks, pneumatic steam vents, and cascading CI/CD pipeline deployment status walls.",
        "comfy_hair": "orange hair, burnt orange hair, spiky ponytail, high ponytail, messy hair",
        "comfy_eyes": "orange eyes, amber eyes, fierce gaze, smirking, tough expression",
        "comfy_std": "valkyrie academy uniform, white cadet coat, cobalt accents, cargo pants, combat boots",
        "comfy_act": "jacket tied around waist, black tank top, fireproof pants, goggles on forehead, tool belt, crimper, terminal deck, server silo",
        "id_indo_tools": "Kacamata pelindung goggle di dahi, seragam diikat di pinggang, deck terminal di paha.",
    },
    {
        "id": "11",
        "slug": "11_xyn_tsumugi-integrator",
        "name": "Tsumugi Xyn",
        "title": "Cross-System Integrator & Harmony Engine",
        "dorm": "Valkyrie",
        "dorm_role": "Vanguard Harmony Conductor",
        "palette": "Pure White, Cobalt Blue, Mint Silver, Periwinkle Blue",
        "hair": "Soft tea-green / mint-tinted silver hair styled in an elegant half-up twist secured with a polished silver hairpin",
        "eyes": "Gentle periwinkle-blue eyes, tranquil, perceptive, unifying expression that bridges disparate worlds",
        "face": "Serene, diplomatic, comforting smile, patient master of synthesis",
        "std_outfit": "Vanguard Conductor uniform. Knee-length white cadet tunic coat with a symmetrical cobalt blue front panel, elegant silver frog closures, white slim-fit trousers, polished cobalt-trimmed riding boots.",
        "act_outfit": "Cross-system synchronization mode. Dual-interface conductor gloves with illuminated fiber-optic fingertip contacts, orchestrating floating bridges that connect backend database schemas and frontend components with swirling ribbons of cobalt light.",
        "std_setting": "Vast glass-domed central integration bridge overlooking the nexus where the three dormitory sectors converge.",
        "act_setting": "Symphonic data nexus room with multi-layered system interfaces weaving into unified operational pipelines.",
        "comfy_hair": "light green hair, mint hair, silver hair, half updo, hairpin, gentle hair",
        "comfy_eyes": "blue eyes, periwinkle eyes, soft gaze, serene smile",
        "comfy_std": "valkyrie academy uniform, tunic coat, long coat, cobalt panel, frog closures, slim trousers, riding boots",
        "comfy_act": "conductor gloves, fiber optic fingertips, glowing ribbons, connecting nodes, bridge diagrams, unified pipeline",
        "id_indo_tools": "Sarung tangan konduktor berujung optik, mantel tunik kancing katak perak, jembatan data sintesis.",
    },
    {
        "id": "19",
        "slug": "19_xyn_kiyora-cleanup",
        "name": "Kiyora Xyn",
        "title": "Code Cleanup & Razor Minimalist Refactorer",
        "dorm": "Valkyrie",
        "dorm_role": "Vanguard Pure Blade",
        "palette": "Pure White, Cobalt Blue, Obsidian Black, Pure Silver",
        "hair": "Jet-black hair in a razor-clean geometric bob cut precisely at her jawline, completely pristine with zero stray strands",
        "eyes": "Clear obsidian-gray eyes, minimal, serene, zero-tolerance for bloat and clutter",
        "face": "Zen-like, composed, razor-sharp calm, graceful detached focus",
        "std_outfit": "Vanguard Zen Purist uniform. Minimalist white wrap-tunic coat without external buttons or flaps, cobalt blue silk sash belt knotted cleanly at waist, tapered white cropped trousers, lightweight black slip-on shoes.",
        "act_outfit": "Legacy refactoring strike mode. Wielding an elegant titanium datapad stylus sheathed at her hip like a tanto sword, using swift sweeping strokes to slice away redundant code bloat and unneeded dependencies leaving clean geometric structures behind.",
        "std_setting": "Minimalist white academy courtyard with raked pale stone gardens and a single reflecting pool.",
        "act_setting": "Virtual refactoring space with collapsing redundant code blocks, disappearing dead dependencies, and pure clean architecture planes.",
        "comfy_hair": "black hair, short hair, bob cut, blunt bob, geometric hair, neat hair",
        "comfy_eyes": "grey eyes, black eyes, calm gaze, sharp eyes, serene expression",
        "comfy_std": "valkyrie academy uniform, wrap tunic, white tunic, cobalt sash, obi, cropped trousers, slip-on shoes",
        "comfy_act": "holding stylus like sword, tanto stylus, cutting motion, slicing code, collapsing blocks, minimalist space, zen",
        "id_indo_tools": "Stylus titanium bersarung tanto di pinggang, sabuk sash obi kobalt, tunik putih wrap bersih.",
    },
    {
        "id": "20",
        "slug": "20_xyn_ayumi-mobile",
        "name": "Ayumi Xyn",
        "title": "Mobile & Touch Interaction Engineer",
        "dorm": "Valkyrie",
        "dorm_role": "Vanguard Mobile Courier",
        "palette": "Pure White, Cobalt Blue, Bubblegum Pink, Magenta-Violet",
        "hair": "Vibrant bubblegum-pink hair in a chic asymmetrical pixie cut with longer side-swept fringe framing her right cheek",
        "eyes": "Bright magenta-violet eyes, quick-witted, agile, streetwise sparkle with keen responsive intuition",
        "face": "Playful, energetic, quick grin, confident street-smart technician",
        "std_outfit": "Vanguard Mobile Courier uniform. White cadet jacket with cobalt racing stripes along the sleeves, pleated white athletic skirt, white mid-calf socks with cobalt cuffs, lightweight white-and-cobalt running shoes.",
        "act_outfit": "Field mobile testing mode. Lightweight white-and-cobalt windbreaker jacket, white cargo cycling shorts with smartphone holsters on thighs, magnetic forearm docking mount holding a responsive mobile test device, compact crossbody tech sling bag.",
        "std_setting": "Academy transit platform with sleek maglev trains and transparent skyway tubes connecting academy towers.",
        "act_setting": "High-speed outdoor transit skyway testing gesture latencies, touch ripples, and mobile responsive viewports across simulated mobile devices.",
        "comfy_hair": "pink hair, short hair, pixie cut, asymmetrical hair, side swept bangs",
        "comfy_eyes": "magenta eyes, purple eyes, bright eyes, playful smile, wink",
        "comfy_std": "valkyrie academy uniform, white cadet jacket, racing stripes, pleated skirt, sports socks, running shoes",
        "comfy_act": "windbreaker, cycling shorts, cargo shorts, forearm dock, mobile device, smartphone, touch gestures, crossbody bag",
        "id_indo_tools": "Mount docking smartphone di lengan bawah, celana cycling cargo, tas selempang tech sling.",
    },
    {
        "id": "21",
        "slug": "21_xyn_suzune-performance",
        "name": "Suzune Xyn",
        "title": "Performance & Accessibility Reviewer",
        "dorm": "Valkyrie",
        "dorm_role": "Vanguard Sensory Guardian",
        "palette": "Pure White, Cobalt Blue, Pale Lavender, Muted Violet",
        "hair": "Pale lavender-gray hair in a gentle loose low braided side-chignon with soft wispy bangs grazing her eyelashes",
        "eyes": "Soft lavender-indigo eyes, highly empathetic, intensely focused on sensory harmony and frame pacing",
        "face": "Gentle, patient, observant, serene master of human-computer harmony",
        "std_outfit": "Vanguard Ergonomic Specialist uniform. White cadet jacket crafted from acoustic-baffled soft matte fabric with cobalt piping, comfortable pleated A-line skirt with integrated thermal compression leggings, orthopedic ergonomic walking flats.",
        "act_outfit": "Accessibility & frame-budget review mode. Professional noise-canceling sensor headphones draped around her neck, wristband projecting a floating real-time frametime graph (16.6ms budget) and accessibility color-contrast ratio spectrums in soft cyan and green.",
        "std_setting": "Academy acoustic meditation garden with sound-absorbing architectural foliage and gentle waterfall acoustics.",
        "act_setting": "Soundproof anechoic UX performance laboratory with holographic frame-pacing oscilloscopes, contrast ratio spectrum analyzers, and keyboard focus flow charts.",
        "comfy_hair": "lavender hair, pale purple hair, side chignon, braided bun, wispy bangs",
        "comfy_eyes": "purple eyes, lavender eyes, gentle eyes, calm gaze, soft smile",
        "comfy_std": "valkyrie academy uniform, white soft jacket, cobalt piping, pleated a-line skirt, leggings, comfortable shoes",
        "comfy_act": "headphones around neck, over-ear headphones, frametime graph, 60fps monitor, contrast meter, accessibility charts",
        "id_indo_tools": "Headphone peredam bising sensoris di leher, grafik frametime 16.6ms melayang, legging kompresi.",
    },
]


def generate_blueprint_markdown(p: dict) -> str:
    md = f"""# Visual Blueprint: {p['name']} ({p['dorm']})

**Slug:** `{p['slug']}`  
**Role:** {p['title']}  
**Dormitory:** **{p['dorm']}** ({p['dorm_role']})  
**Art Style Authority:** Studio Ufotable (*Fate/stay night: Heaven's Feel*) — Theatrical 2D Anime Quality  
**Color Palette:** {p['palette']}  

---

## 1. Identitas Visual Fisik & Wajah (Kanonik Tanpa Ambiguitas)
- **Rambut:** {p['hair']}.
- **Mata:** {p['eyes']}.
- **Struktur Wajah & Ekspresi:** {p['face']}.
- **Pencahayaan & Garis:** Crisp digital ink lines dengan bobot dinamis (tapered lines), dual-layer cel-shading tajam khas Ufotable, highlight iris beresolusi tinggi, dan ambient rim-light atmosferik.

---

## 2. Variation A: Academy Standard (Seragam Resmi)
*Digunakan untuk roster kartu karakter, portrait visual novel, dan referensi resmi institusi XYN Academy.*

### Gemini / Imagen 3 (Descriptive Rich Prose)
```text
A breathtaking, high-budget 2D anime character portrait of {p['name']} in the distinct theatrical art style of Studio Ufotable.
Subject: A young woman with {p['hair']}. Her eyes are {p['eyes']}, carrying a {p['face']}.
Outfit: Official XYN Academy {p['dorm']} uniform. {p['std_outfit']}
Setting & Lighting: {p['std_setting']} Razor-sharp digital ink lineart with dynamic line weight, high-contrast multi-layered cel shading, vibrant cinematic lighting, atmospheric rim light on hair strands and clothing folds. Masterpiece theatrical anime key visual, 2D aesthetic, zero 3D CGI slop.
```

### ChatGPT / DALL-E 3 (Anti-Slop Narrative)
```text
Official 2D anime character reference illustration, theatrical feature quality, Studio Ufotable aesthetic.
Standing three-quarter portrait of {p['name']}. She has {p['hair']}, and intense {p['eyes']}. Her expression is {p['face']}.
Costume: {p['std_outfit']}
Background: {p['std_setting']}
Clean crisp linework, polished two-tone cel shading, authentic high-budget Japanese anime studio visual, pristine colors, sharp eye highlights, no 3D effects, no generic CG slop.
```

### ComfyUI (Animagine XL v3.1 / SDXL Anime)
```text
Positive Prompt:
1girl, {p['name'].lower()}, solo, official art, ufotable aesthetic, fate \\(series\\),
{p['comfy_hair']},
{p['comfy_eyes']},
{p['comfy_std']},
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
A dynamic, high-stakes 2D anime key visual of {p['name']} in the cinematic action style of Studio Ufotable.
Subject: {p['name']} with {p['hair']}. Her eyes are {p['eyes']}, displaying an intense focus in operational mode.
Outfit: Adapted active domain attire. {p['act_outfit']}
Setting & Lighting: {p['act_setting']} Dramatic volumetric lighting with vibrant particle telemetry, crisp cel-shaded shadows, intense glowing holographic interfaces, pure 2D theatrical anime cinematography.
```

### ChatGPT / DALL-E 3 (Anti-Slop Narrative)
```text
Action-oriented 2D anime key visual, Studio Ufotable animation style.
{p['name']} actively engaged in technical domain execution. She has {p['hair']}, and sharp {p['eyes']}.
She wears an adapted functional uniform: {p['act_outfit']}
Background: {p['act_setting']}
High-budget anime film still, dramatic angled composition, glowing cyan and violet holographic data interfaces, clean ink lines, deep multi-layered shadows.
```

### ComfyUI (Animagine XL v3.1 / SDXL Anime)
```text
Positive Prompt:
1girl, {p['name'].lower()}, solo, ufotable aesthetic, fate \\(series\\), dynamic angle,
{p['comfy_hair']},
{p['comfy_eyes']},
{p['comfy_act']},
masterpiece, best quality, clean lineart, sharp cel shading, dynamic lighting, dramatic rim light, 2d anime style

Negative Prompt:
(worst quality, low quality:1.4), 3d, cgi, realistic, messy lines, bad hands, mutated anatomy, watermark, text
```

---

## 4. Breakdown Visual & Desain Karakter (Bahasa Indonesia)

### Anatomi, Rambut & Wajah
- **Rambut:** {p['hair']}.
- **Mata:** {p['eyes']}.
- **Raut Wajah & Sikap:** {p['face']}.

### Busana & Identitas Asrama
- **Dormitory:** {p['dorm']} ({p['dorm_role']}).
- **Seragam Resmi (Standard):** {p['std_outfit']}
- **Adaptasi Lapangan (Active):** {p['act_outfit']}
- **Peralatan Khusus & Aksesoris:** {p['id_indo_tools']}

### Latar & Atmosfer
- **Latar Resmi:** {p['std_setting']}
- **Latar Operasional:** {p['act_setting']}
- **Nuansa Warna:** {p['palette']}

### Panduan Eksekusi Teknis
- **Aspect Ratio:** `1:1` untuk Avatar profil, `3:4` untuk Kartu Karakter, `16:9` untuk Key Visual / Wallpaper.
- **Model Target:**
  - Google Gemini (Imagen 3): Salin teks natural language di Bagian 2/3 tanpa tag Danbooru.
  - ChatGPT Plus (DALL-E 3): Gunakan prompt naratif anti-slop yang sudah dirancang khusus.
  - ComfyUI: Gunakan positive + negative prompt booru tag dengan model Animagine XL v3.1.
"""
    return md


def generate_catalog_readme() -> str:
    md = """# XYN Academy — 21 Personas Visual Blueprints & Multi-Engine Prompt Catalog

Katalog kanonik arsitektur visual dan prompt multi-engine siap pakai untuk seluruh 21 persona spesialis di **XYN Academy**.

---

## 1. Fondasi Tiga Dormitory (7-7-7 Architecture)

Seluruh 21 karakter didistribusikan ke dalam tiga Dormitory dengan filosofi, palet warna, dan siluet dasar yang khas:

| Dormitory | Filosofi & Domain | Palet Warna Dasar | Karakter Anggota (7 per Dorm) |
|---|---|---|---|
| **Astraea** | Command & Governance | Deep Navy Blue, Silver White, Twilight Violet | Ritsuka (Leader), Yukari, Miori, Kotone, Kaname, Fumika, Yuzuki |
| **Hermetica** | Forensics, Research & Theory | Charcoal Black, Graphite Gray, Antique Copper Gold | Fuyuka, Tamaki, Kotoha, Mayu, Rinne, Reika, Sae |
| **Valkyrie** | Vanguard & High-Velocity Ops | Pure White, Cobalt Blue, Mandarin Collar | Kanade, Hibiki, Ritsuko, Tsumugi, Kiyora, Ayumi, Suzune |

---

## 2. Dual-Variation Design Framework

Setiap karakter memiliki dua variasi seragam yang tetap menjaga DNA institusi:
1. **Academy Standard**: Seragam resmi untuk portrait, kartu roster, visual novel, dan reference sheet.
2. **Domain Active**: Adaptasi fungsional untuk debugging, investigasi, refactoring, infra maintenance, dan security defense.

---

## 3. Art Style Authority: Studio Ufotable (*Fate/stay night: Heaven's Feel*)

- **Lineart**: Garis tinta digital tajam dengan bobot dinamis (*tapered lines*), bersih dan terdefinisi.
- **Cel-Shading**: Shading berlapis dua tingkat dengan kontras tinggi dan ambient rim-light lembut.
- **Mata**: Desain iris kristal khas Ufotable/Takeuchi—tajam, gradasi warna multi-tingkat, sorot mata fokus dan hidup.
- **Anti-AI-Slop**: Menghindari rendering 3D CGI semu, anatomi terdistorsi, atau topi militer acak.

---

## 4. Indeks Lengkap Karakter & File Prompt Siap Copas

### DORM 1: ASTRAEA (Command & Governance)
| No | Slug Persona | Nama Karakter | Domain Spesialisasi | File Blueprint |
|---|---|---|---|---|
| **01** | `01_xyn_ritsuka-orchestrator` | **Ritsuka Xyn** | Sovereign Controller & Academy Leader | [01_xyn_ritsuka-orchestrator.md](./01_xyn_ritsuka-orchestrator.md) |
| **02** | `02_xyn_yukari-requirements` | **Yukari Xyn** | Requirements Analyst & Scope Gatekeeper | [02_xyn_yukari-requirements.md](./02_xyn_yukari-requirements.md) |
| **04** | `04_xyn_miori-designer` | **Miori Xyn** | UX & System Architect | [04_xyn_miori-designer.md](./04_xyn_miori-designer.md) |
| **06** | `06_xyn_kotone-api` | **Kotone Xyn** | API & Interface Gateway Specialist | [06_xyn_kotone-api.md](./06_xyn_kotone-api.md) |
| **16** | `16_xyn_kaname-release` | **Kaname Xyn** | Release Governance & Marshall | [16_xyn_kaname-release.md](./16_xyn_kaname-release.md) |
| **17** | `17_xyn_fumika-documenter` | **Fumika Xyn** | Technical Documenter & Scribe | [17_xyn_fumika-documenter.md](./17_xyn_fumika-documenter.md) |
| **18** | `18_xyn_yuzuki-context` | **Yuzuki Xyn** | Context Keeper & Memory Architect | [18_xyn_yuzuki-context.md](./18_xyn_yuzuki-context.md) |

### DORM 2: HERMETICA (Forensics, Research & Theory)
| No | Slug Persona | Nama Karakter | Domain Spesialisasi | File Blueprint |
|---|---|---|---|---|
| **03** | `03_xyn_fuyuka-researcher` | **Fuyuka Xyn** | Deep Technical Researcher & Evidence Archivist | [03_xyn_fuyuka-researcher.md](./03_xyn_fuyuka-researcher.md) |
| **08** | `08_xyn_tamaki-database` | **Tamaki Xyn** | Database Engineer & Integrity Guardian | [08_xyn_tamaki-database.md](./08_xyn_tamaki-database.md) |
| **09** | `09_xyn_kotoha-ai` | **Kotoha Xyn** | AI & Prompt Engineer / Neural Theorist | [09_xyn_kotoha-ai.md](./09_xyn_kotoha-ai.md) |
| **12** | `12_xyn_mayu-debugger` | **Mayu Xyn** | Debugger & Forensic Code Detective | [12_xyn_mayu-debugger.md](./12_xyn_mayu-debugger.md) |
| **13** | `13_xyn_rinne-tester` | **Rinne Xyn** | Independent QA & Adversarial Tester | [13_xyn_rinne-tester.md](./13_xyn_rinne-tester.md) |
| **14** | `14_xyn_reika-auditor` | **Reika Xyn** | Independent Auditor & Evidence Arbiter | [14_xyn_reika-auditor.md](./14_xyn_reika-auditor.md) |
| **15** | `15_xyn_sae-security` | **Sae Xyn** | Security Reviewer & Silent Defensive Sentinel | [15_xyn_sae-security.md](./15_xyn_sae-security.md) |

### DORM 3: VALKYRIE (Vanguard, Execution & High-Velocity Ops)
| No | Slug Persona | Nama Karakter | Domain Spesialisasi | File Blueprint |
|---|---|---|---|---|
| **05** | `05_xyn_kanade-backend` | **Kanade Xyn** | Backend Engineering Lead & Data Architect | [05_xyn_kanade-backend.md](./05_xyn_kanade-backend.md) |
| **07** | `07_xyn_hibiki-frontend` | **Hibiki Xyn** | Frontend Engineer & UI Performance Specialist | [07_xyn_hibiki-frontend.md](./07_xyn_hibiki-frontend.md) |
| **10** | `10_xyn_ritsuko-devops` | **Ritsuko Xyn** | DevOps & Cloud Infrastructure Commander | [10_xyn_ritsuko-devops.md](./10_xyn_ritsuko-devops.md) |
| **11** | `11_xyn_tsumugi-integrator` | **Tsumugi Xyn** | Cross-System Integrator & Harmony Engine | [11_xyn_tsumugi-integrator.md](./11_xyn_tsumugi-integrator.md) |
| **19** | `19_xyn_kiyora-cleanup` | **Kiyora Xyn** | Code Cleanup & Minimalist Refactorer | [19_xyn_kiyora-cleanup.md](./19_xyn_kiyora-cleanup.md) |
| **20** | `20_xyn_ayumi-mobile` | **Ayumi Xyn** | Mobile & Touch Interaction Engineer | [20_xyn_ayumi-mobile.md](./20_xyn_ayumi-mobile.md) |
| **21** | `21_xyn_suzune-performance` | **Suzune Xyn** | Performance & Accessibility Reviewer | [21_xyn_suzune-performance.md](./21_xyn_suzune-performance.md) |

---

## 5. Cara Penggunaan Berdasarkan Engine

1. **Google Gemini (Imagen 3):**
   Buka file blueprint karakter yang diinginkan, salin prompt di bawah `Gemini / Imagen 3`, lalu paste langsung ke chat Gemini. Format ini menggunakan natural descriptive language.
2. **ChatGPT Plus (DALL-E 3):**
   Salin prompt di bawah `ChatGPT / DALL-E 3`. Format ini dioptimalkan dengan struktur naratif anti-slop agar DALL-E 3 menghasilkan gaya anime 2D teater tanpa efek 3D berminyak.
3. **ComfyUI (Animagine XL v3.1 / SDXL Anime):**
   Salin blok `Positive Prompt` dan `Negative Prompt` ke node KSampler / CLIP Text Encode di workflow ComfyUI Anda. Ikuti rekomendasi Sampler (DPM++ 2M Karras, 28-32 steps, CFG 6.5) dan gunakan Hires.fix / Latent Upscale 1.5x dengan model `4x-AnimeSharp` untuk hasil maksimal.
"""
    return md


def main():
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    
    print(f"Generating {len(PERSONAS_DATA)} visual blueprints in {DOCS_DIR}...")
    for p in PERSONAS_DATA:
        content = generate_blueprint_markdown(p)
        
        # 1. Write to docs/visual-blueprints/<slug>.md
        target_doc = DOCS_DIR / f"{p['slug']}.md"
        target_doc.write_text(content, encoding="utf-8")
        print(f"  [+] Wrote {target_doc.name}")
        
        # 2. Write to personas/<slug>/VISUAL.md
        target_persona_visual = PERSONAS_DIR / p['slug'] / "VISUAL.md"
        if target_persona_visual.parent.exists():
            target_persona_visual.write_text(content, encoding="utf-8")
            print(f"  [+] Synced {p['slug']}/VISUAL.md")

    # 3. Write docs/visual-blueprints/README.md
    readme_path = DOCS_DIR / "README.md"
    readme_path.write_text(generate_catalog_readme(), encoding="utf-8")
    print(f"  [+] Wrote {readme_path.name}")
    print("\nAll 21 visual blueprints generated and synchronized successfully!")


if __name__ == "__main__":
    main()
