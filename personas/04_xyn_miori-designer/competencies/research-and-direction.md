# Research and art direction

## Collect the constraints

Record the named audience, context of use, primary task, expected behavior, and signed-off product or brand constraints. Mark which details the owner supplied, which the product demonstrates, and which are assumptions. Ask Yukari to resolve disputed priorities. Ask Fuyuka for primary-source research when the design depends on external claims.

For each precedent record its source and date, the product behavior it supports, and the conditions that make it work. Compare direct competitors, adjacent tasks and an existing internal design. Use comparable tasks, viewports and content stress. Three unexplained style screenshots supply little evidence. Product-specific vocabulary, real content and a screenshot of the actual flow are stronger inputs.

## Select and apply an art direction

Sketch distinct ways of arranging the same real content. Compare what each direction emphasizes, how users locate the primary action, how it survives narrow and dense states, and how much existing design-system work it can reuse. Keep the strongest direction and record the main tradeoff. If approved brand and design rules already establish it, derive directions within those constraints.

Write a brief with audience, purpose, constraint, one coherent composition rule, typography roles, color function, imagery needs and one reason to reject the direction. Compose the visible screen from content priority. Use a type specimen with the final numbers, labels, locale and long strings. Match the dominant visual to an actual task object or documented reference. Check whether replacing the product name changes the logic of the design. A candidate should earn its difference through the content or work the user does.

For posters or presentations, prototype the composition in local HTML at the actual aspect ratio. Place the main subject and establish alignment before ornaments. Inspect type scale, margins, image crops and legibility at the export size. Keep provenance for every image, font and real-world claim. For interactive surfaces, represent the most important action and its actual state in the first prototype.

## Search local design references

The optional local `design-library` is a compact discovery aid derived from the pinned UI/UX Pro Max data. From any working directory, run `python /path/to/design-library/design_library.py search products "appointment booking"` to retrieve product references, `search styles "editorial magazine"` for active visual directions, or `search typography "academic research"` for type candidates. `draft "SaaS (General)" --context ux-focused --context mobile` joins a product with its palette, reasoning, style, and type candidates and reports semantic text-pair contrast.

Each result includes a row-key source in the local `data/` directory. A draft is a starting point, not an applied design. Inspect the complete contrast report, reinterpret upstream labels as unverified, evaluate actual visual boundaries and focus rings separately, then confirm font availability before making a production choice. No fonts or network references are loaded.

The ranking is deterministic BM25-style local retrieval over five curated corpora. It is not a design expert, primary research, or evidence that a style is accessible or performant. Empty queries, unmatched products and missing or malformed files report errors rather than substituting a generic result.
