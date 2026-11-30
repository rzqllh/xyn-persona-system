# Local design library

This competency-local command searches a focused UI/UX Pro Max data selection and drafts product-linked design-system candidates. It requires Python 3.10 or later and the standard library. It does not require the upstream checkout, network access, font installation, or third-party Python packages.

Run it from any current working directory with Python:

```text
python /path/to/design-library/design_library.py search products "appointment booking"
python /path/to/design-library/design_library.py search styles "editorial magazine"
python /path/to/design-library/design_library.py search typography "academic research"
python /path/to/design-library/design_library.py draft "SaaS (General)" --context ux-focused --context mobile
```

Search results and draft sections include a local data file and row key. Draft output identifies the chosen product category, layout, palette, typography and style candidates, RTL notes, motion ideas, review prompts and semantic text-pair checks. A pair below 4.5:1 is placed in `revise_color_pairs` and excluded from `color_seed`.

Product matching selects the top local BM25-style result and labels whether the match was exact. Review the alternatives when it is ranked. Style and type candidates are suggestions, not decisions. The upstream corpus's performance and accessibility descriptions are reported as source claims, not test results. Focus rings, borders, actual component boundaries, non-text contrast and rendered gradients need artifact-specific checks. Confirm font availability in the target environment.

A draft validates all decision-rule keys and actions for its selected product, including rules whose contexts are inactive. A style action must reference an active catalog entry. Only style and constraint actions from the default rule and selected CLI contexts affect the draft. Rules for other upstream contexts and the pattern and mode actions are retained as reference data.

A no-match returns JSON with status `no_match` and exit status 1. Invalid queries, missing files, malformed CSV or rule data return a diagnostic on stderr and status 2. The command reads only its adjacent `data/` directory and does not modify files, load URLs, or invoke upstream code.
