# ToolKit X release audit - defective fixture

Fictional research note that degrades every checker rule. Do not treat any statement here as evidence about real software.

## Sources

| ID | Type | Locator | Title | Date | Accessed | License |
|---|---|---|---|---|---|---|
| S-01 | primary | https://github.example.org/acme/toolkitx/releases/tag/v2.4 (accessed 2026-11-30) | Toolkit X v2.4 release | 2026-03-14 | 2026-11-30 | MIT |
| S-02 | secondary | https://blog.example.net/toolkitx-2-4-outlook (accessed 2026-11-30) | Third-party post on Toolkit X 2.4 | 2026-04-01 | 2026-11-30 | unknown |
| S-03 | vendor-whitepaper |  | Toolkit X whitepaper | 2026-02-10 | 2026-11-30 | unknown |
| S-04 | secondary | https://news.example.org/toolkitx-roadmap (accessed 2026-11-30) | Roadmap news |  | 2026-11-30 | unknown |
| S-01 | primary | https://github.example.org/acme/toolkitx/releases/tag/v2.4 (accessed 2026-11-30) | Duplicate row | 2026-03-14 | 2026-11-30 | MIT |

## Claims

CLAIM: C-01
claim: Toolkit X 2.4 ships offline export
source: S-02
confidence: high
state: Observed
locator:
contradicts:
resolution:

CLAIM: C-02
claim: Toolkit X 2.4 ships offline export
source: S-99
confidence: certain
state: Definitely
locator:
contradicts:
resolution:

CLAIM: C-03
claim: Toolkit X 2.4 changelog announces offline export
source: S-01
confidence: high
state: Observed
locator: https://github.example.org/acme/toolkitx/releases/tag/v2.4
contradicts: C-04
resolution:

CLAIM: C-04
claim: Toolkit X 2.4 does not support offline export
source: S-02
confidence: medium
state: Inference
locator:
contradicts:
resolution:

CLAIM: C-05
claim: Toolkit X ships the fastest export pipeline in the market today
source: S-03
confidence: high
state: Observed
locator: whitepaper
contradicts:
resolution:

CLAIM: C-06
claim: Toolkit X 2.4 ships offline export
source: S-02
confidence: high
state: Unknown
locator:
contradicts:
resolution:

CONTRADICTION: K-02
claims: C-01
status: resolved
test:
resolution: single claim cannot contradict itself

CONTRADICTION: K-03
claims: C-01, C-06
status: pending
test: run the authorized export
resolution: