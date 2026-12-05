# Google Fonts privacy claim - as-of 2026-11-30

Fictional research note used to exercise the evidence-ledger checker on a clean case: it expects `PASS` with zero errors and zero warnings. Every claim resolves to a typed source with locator and dates; the single cross-version conflict is declared and resolved. The secondary explainer is used only as a claim about what the explainer says, so no primary-source warning applies.

## Sources

| ID | Type | Locator | Title | Date | Accessed | License |
|---|---|---|---|---|---|---|
| S-01 | primary | https://policies.example.org/google/privacy#font-serving (accessed 2026-11-30) | Google Privacy Policy, font serving section | 2026-10-01 | 2026-11-30 | review-only |
| S-02 | primary | https://developers.example.org/fonts/docs/getting_started#self_hosting (accessed 2026-11-30) | Fonts API docs, self-hosting section | 2026-09-15 | 2026-11-30 | CC BY 4.0 |
| S-03 | primary | https://github.example.org/google/fonts@3f9c1a2:css2/README.md#privacy (accessed 2026-11-30) | google/fonts css2 README at 3f9c1a2 | 2026-06-20 | 2026-11-30 | Apache-2.0 |
| S-04 | primary | https://developers.example.org/fonts/docs/getting_started?rev=2026-03-01#self_hosting (accessed 2026-11-30) | Fonts API docs, self-hosting, archived 2026-03-01 revision | 2026-03-01 | 2026-11-30 | CC BY 4.0 |

## Claims

CLAIM: C-01
claim: The Fonts API returns font files and CSS that embed the requesting page URL in Referer log records (policy revision 2026-10-01)
source: S-01
confidence: high
state: Observed
locator: https://policies.example.org/google/privacy#font-serving
contradicts:
resolution:

CLAIM: C-02
claim: google/fonts css2 README states the API endpoint logs the requesting page URL (commit 3f9c1a2)
source: S-03
confidence: high
state: Observed
locator: https://github.example.org/google/fonts@3f9c1a2:css2/README.md#privacy
contradicts:
resolution:

CLAIM: C-03
claim: Self-hosting fonts avoids sending request URLs to the font provider, per the Fonts API docs
source: S-01, S-02
confidence: high
state: Inference
locator:
contradicts:
resolution:

CLAIM: C-04
claim: The 2026-03 docs revision described self-hosting as "not recommended"
source: S-04
confidence: high
state: Observed
locator: https://developers.example.org/fonts/docs/getting_started?rev=2026-03-01#self_hosting
contradicts:
resolution:

CONTRADICTION: K-01
claims: C-03, C-04
status: resolved
test: docs revision 2026-03-01 vs 2026-09-15
resolution: Current docs (S-02, 2026-09-15) supersede the 2026-03 recommendation; recency within the same owning source.
