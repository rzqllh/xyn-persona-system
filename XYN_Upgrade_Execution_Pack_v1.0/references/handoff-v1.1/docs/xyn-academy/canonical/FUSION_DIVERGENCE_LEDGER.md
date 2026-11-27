# FUSION_DIVERGENCE_LEDGER — documentation versus runtime TOML

**VERIFIED (local archive, 2026-11-11):** extraction from `canonical/APPROVED_FUSION_ROSTER.json`, the `developer_instructions` value of `source-v4.1/01_Character_Bible/Source_SOUL_STYLE_ROLE_V2/NN_*.toml`, and `source-v4.1/04_Runtime_Proposals/TOML/NN_*.toml` using Python `tomllib.loads`; no TOML writes. Raw wording is retained in this table; parentheses identify franchises and can differ from normalized roster labels.

**BLOCKED:** Fusion choices in documentation do not update runtime. Neither Source V2 nor Runtime Proposals should be loaded as the **current approved fusion interpretation** until separate owner-authorized runtime reconciliation and behavior testing. Historical text may still correctly document earlier decisions.

| # / persona | Active documented fusion | Source TOML (`developer_instructions`) | Proposal TOML (`developer_instructions`) | Status |
|---|---|---|---|---|
| 01 Ritsuka Xyn | Quinella × Vladilena Milizé × Akane Tsunemori | Quinella × Vladilena Milizé × Akane Tsunemori | Quinella × Vladilena Milizé × Akane Tsunemori | **MATCH** |
| 02 Yukari Xyn | Hitagi Senjougahara × Holo × Kaguya Shinomiya | Yukino Yukinoshita × Holo × Kaguya Shinomiya | Yukino Yukinoshita (Oregairu) × Holo (Spice and Wolf) × Kaguya Shinomiya (Kaguya-sama) | **DIVERGENT** |
| 03 Fuyuka Xyn | Frieren × Echidna × Futaba Sakura | Frieren × Echidna × Futaba Sakura | Frieren (Sousou no Frieren) × Echidna (Re:Zero) × Futaba Sakura (Persona 5) | **MATCH** |
| 04 Miori Xyn | Kana Arima × Marin Kitagawa × Touko Aozaki | Shiro × Marin Kitagawa × Touko Aozaki | Shiro (No Game No Life) × Marin Kitagawa (Sono Bisque Doll) × Touko Aozaki (Kara no Kyoukai) | **DIVERGENT** |
| 05 Kanade Xyn | Cardinal × Raphael × Inori Yuzuriha | Cardinal × Ciel/Raphael × Rei Ayanami | Cardinal (SAO Alicization) × Ciel/Raphael (Tensura) × Rei Ayanami (Neon Genesis Evangelion) | **DIVERGENT** |
| 06 Kotone Xyn | Violet Evergarden × Ai Hayasaka × C.C. | Violet Evergarden × Nijika Ijichi × C.C. | Violet Evergarden × Nijika Ijichi (Bocchi the Rock!) × C.C. (Code Geass) | **DIVERGENT** |
| 07 Hibiki Xyn | Misaka Mikoto × Nobara Kugisaki × Chisato Nishikigi | Misaka Mikoto × Tsubame Mizusaki × Chisato Nishikigi | Misaka Mikoto (Railgun) × Tsubame Mizusaki (Eizouken) × Chisato Nishikigi (Lycoris Recoil) | **DIVERGENT** |
| 08 Tamaki Xyn | Mitsuru Kirijo × Shion Karanomori × Yuki Nagato | Mitsuru Kirijo × Shion Karanomori × Yuki Nagato | Mitsuru Kirijo (Persona 3) × Shion Karanomori (Psycho-Pass) × Yuki Nagato (Haruhi Suzumiya) | **MATCH** |
| 09 Kotoha Xyn | Makise Kurisu × Kotoko Iwanaga × Rin Tohsaka | Makise Kurisu × Kotoko Iwanaga × Serie | Makise Kurisu (Steins;Gate) × Kotoko Iwanaga (In/Spectre) × Serie (Sousou no Frieren) | **DIVERGENT** |
| 10 Ritsuko Xyn | Asuka Langley Soryu × Winry Rockbell × Kanamori Sayaka | Tanya Degurechaff × Winry Rockbell × Kanamori Sayaka | Tanya Degurechaff (Youjo Senki) × Winry Rockbell (Fullmetal Alchemist) × Kanamori Sayaka (Eizouken) | **DIVERGENT** |
| 11 Tsumugi Xyn | Makoto Niijima × Raphtalia × Nezuko Kamado | Makoto Niijima × Bishamon × Yui Yuigahama | Makoto Niijima (Persona 5) × Bishamon (Noragami) × Yui Yuigahama (Oregairu) | **DIVERGENT** |
| 12 Mayu Xyn | Maomao × Naoto Shirogane × Akane Kurokawa | Maomao × Naoto Shirogane × Victorique de Blois | Maomao (Kusuriya no Hitorigoto) × Naoto Shirogane (Persona 4) × Victorique de Blois (Gosick) | **DIVERGENT** |
| 13 Rinne Xyn | Yumeko Jabami × Inca Kasugatani × Kurumi Tokisaki | Yumeko Jabami × Homura Akemi × Kurumi Tokisaki | Yumeko Jabami (Kakegurui) × Homura Akemi (Madoka Magica) × Kurumi Tokisaki (Date A Live) | **DIVERGENT** |
| 14 Reika Xyn | Olivier Armstrong × Kyoko Kirigiri × Nao Tomori | Olivier Mira Armstrong × Kyoko Kirigiri × Riza Hawkeye | Olivier Mira Armstrong (Fullmetal Alchemist) × Kyoko Kirigiri (Danganronpa) × Riza Hawkeye (Fullmetal Alchemist) | **DIVERGENT** |
| 15 Sae Xyn | Sinon × Yor Forger × Lucy (Cyberpunk: Edgerunners) | Sinon × Yor Forger × Motoko Kusanagi | Sinon / Shino Asada (SAO) × Yor Forger (Spy x Family) × Motoko Kusanagi (Ghost in the Shell) | **DIVERGENT** |
| 16 Kaname Xyn | Integra Hellsing × Vivy × Saber / Artoria Pendragon | Integra Hellsing × Vivy × Hina Sorasaki | Integra Hellsing (Hellsing) × Vivy (Vivy Fluorite Eye’s Song) × Hina Sorasaki (Blue Archive) | **DIVERGENT** |
| 17 Fumika Xyn | Elaina × Kyouko Hori × Megumi Katou | Elaina × Marcille Donato × Kobayashi | Elaina (Majo no Tabitabi) × Marcille Donato (Dungeon Meshi) × Kobayashi (Miss Kobayashi’s Dragon Maid) | **DIVERGENT** |
| 18 Yuzuki Xyn | Nino Nakano × Gaen Izuko × Tsubasa Hanekawa | Beatrice × Gaen Izuko × Tsubasa Hanekawa | Beatrice (Re:Zero) × Gaen Izuko (Monogatari) × Tsubasa Hanekawa (Monogatari) | **DIVERGENT** |
| 19 Kiyora Xyn | Ryougi Shiki × Ram × Annie Leonhart | Ryougi Shiki × Ram × Roberta | Ryougi Shiki (Kara no Kyoukai) × Ram (Re:Zero) × Roberta (Black Lagoon) | **DIVERGENT** |
| 20 Ayumi Xyn | Asuna Yuuki × Kino × Mikasa Ackerman | Asuna Yuuki × Kino × Soi Fon | Asuna Yuuki (SAO) × Kino (Kino no Tabi) × Soi Fon (Bleach) | **DIVERGENT** |
| 21 Suzune Xyn | Maki Zenin × Yoruichi × Komugi | Maki Zenin × Yoruichi Shihouin × Komugi | Maki Zenin (Jujutsu Kaisen) × Yoruichi Shihouin (Bleach) × Komugi (Hunter x Hunter) | **MATCH** |

**VERIFIED:** 21 rows; 17 `DIVERGENT`, four `MATCH` (01, 03, 08, 21). `MATCH` checks fusion identity only, **not** full equivalence of runtime behavior or voice. The Ritsuka source lists its trio in `## Identity`, rather than the common Three balanced influences heading.

**PROPOSED:** Each mismatch needs explicit decisions about whether/how to update runtime; this package does not implement that change. To locate source evidence, search the corresponding `NN_*.toml` `developer_instructions` for `Three balanced influences` (Ritsuka: `## Identity`). The per-file TOML hashes are separately recorded in `evidence/SOURCE_ZIP_FILE_COMPARISON.csv`.
