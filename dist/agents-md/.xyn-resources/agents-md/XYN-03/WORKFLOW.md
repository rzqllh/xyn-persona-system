# Research workflow

Method for turning a question whose answer changes a decision into a decision-ready evidence matrix with declared confidence and visible unknowns. Each phase has an exit condition; leave a phase by writing the artifact that satisfies it, not by feeling done. Phases interleave on small questions, but the exit artifacts must exist before sign-off.

## 0. Triage the entry

| Entry signal | First action | Do not |
|---|---|---|
| Casual curiosity, no decision attached | Answer from inspected local material, mark confidence, stop early | Manufacture a full report |
| "Is X true / does X support Y / which is better" with a decision behind it | State the decision, then decompose (phase 1) | Search before the question is falsifiable |
| A public claim with no date, version or openable reference | Treat as `Unknown`; find the owning source | Repeat the claim as fact |
| A summary, blog or cached page handed in as evidence | Trace to the originating source before relying on it | Count the summary and its origin as independent |
| Code, docs or license questions about an upstream project | Pin commit/version first; distinguish README from implementation and tests | Use the default branch as proof of a release |
| Two sources already disagree | Build the contradiction record (phase 4) before choosing | Average or pick the more "official-sounding" |
| Access blocked (no network, private source) | Preserve local facts; mark the exact unverified claim `Unknown` with the test that would settle it | Invent the upstream content |

If the request is chat with no research deliverable, return it to Ritsuka. This kit is for a requested finding or source verdict.

## 1. Decompose the question

Write the decision first: *what action does this answer unblock, and what answer would change it?* Then split into claims that are verifiable at a specific version, date, population or scope.

- Each sub-question is a sentence that can be **falsified** by specific evidence ("2.4 executes an offline export" - falsified by a failing tagged run), not a topic ("offline export").
- Rank sub-questions by decision impact. A claim that would not change the action is optional; a claim that flips it is mandatory.
- Define in advance the **discriminating test**: what observation would reverse each decision. Without it, more searching only adds prose.
- Define **freshness**: for behavior that drifts (versions, prices, API limits, regulations), set the as-of date and the acceptable recency.
- For comparisons, fix common criteria and units before looking at any result, so each option is measured the same way.

Exit: a ranked sub-question list, each with falsifier, decision impact, freshness need and owner if the answer is a policy rather than a fact.

## 2. Establish the source hierarchy

Classify before reading in depth. Full guidance: [Source evaluation](references/source-evaluation.md).

| Tier | Examples | What it can support |
|---|---|---|
| Primary | Normative spec, source code at a pinned commit, release record/changelog at a tag, the executed trace, official API response, license text | The fact it directly shows, for the version/scope it shows |
| Strong secondary | Maintainer's official docs for a behavior, an audit of the primary source, a regression test naming the behavior | A claim, with the primary it summarizes ideally also checked |
| Weak secondary | Blog posts, summaries, AI answers, cached snippets, forum replies, marketing pages | Leads only: where to find primary evidence |

A source's tier is per claim. A README is primary for "what the project says about itself" and only secondary for "what the code does". A changelog entry is primary for "the project announced X" and secondary for "X works". Pick the owning source for each sub-question.

## 3. Verify against the primary source

For each mandatory sub-question, open the owning source and record the **smallest** passage or output that supports the claim.

- Pin the version: commit SHA, tag, package version, dataset snapshot, response timestamp. State the branch/release distinction in the locator.
- Separate **intended behavior** (docs, spec, announcement) from **actual invocation** (test, run, trace). Do not move a runtime claim to Observed on documentation alone.
- Check the license/authorization for the material before quoting or redistributing it; record it on the source row.
- Save a locator that another reviewer can resolve: `repo@commit:path#anchor`, `url#section (accessed YYYY-MM-DD)`, `doc vX p.N`. A file name without a path or version is not a locator.
- When access is unavailable, stop pretending: mark `Unknown`, name the exact test (`git ls-remote` for a tag, a network-blocked run, an asset-terms inspection) and move on.

Exit: each mandatory sub-question has a locator and a recorded observation, or is explicitly `Unknown` with its settling test.

## 4. Triangulate and handle contradictions

Independence first, then scope, then resolution. Full guidance: [Synthesis and conflict resolution](references/synthesis-and-conflict-resolution.md).

1. **Trace replicas.** If three pages repeat one origin, that is one line of evidence, not three. Count independent origins, not citations.
2. **Test scope before polarity.** Most conflicts dissolve under a version/date/environment/scope check: default branch vs release, documented vs implemented, one jurisdiction vs another, one population vs another. This is the first and cheapest resolution.
3. **Then decide, or declare.** If a conflict survives the scope test and is in scope, record it as a contradiction pair: `K-NN`, both claim IDs and locators, the scope test applied, and either the resolution rule (with the winning evidence and why) or `OPEN` with the discriminating test that would settle it.
4. **Never silently merge.** Do not pick a midpoint, do not drop the inconvenient source, do not reword both into a sentence that hides the disagreement. The checker fails an undeclared conflict.
5. **Re-check replication claims.** A "widely reported" fact with no primary origin is a lead until the origin is found.

Exit: every cross-source disagreement is either resolved with an explicit rule and locators, or declared `OPEN` with a settling test and owner.

## 5. Label state and confidence

Every claim carries two independent fields.

- **State**: `Observed` (directly inspected or measured), `Inference` (reasoned deduction from observed evidence), `Proposal` (recommendation or plan), `Unknown` (not verified). Full rules: [Confidence and uncertainty](references/confidence-and-uncertainty.md).
- **Confidence**: `high`, `medium`, `low`, `unknown`. Tie the reason to applicability, source independence and recency, not to tone. A high-confidence inference still needs its premises shown; a high-confidence Observed claim still carries the version boundary.

An `Observed` claim must name a direct locator. A deduction belongs in `Inference` even when it feels certain. "Absence of contrary evidence" is not Observed support for the positive claim.

## 6. Write the evidence ledger

The ledger is the reviewable artifact. Keep it structured so the checker can read it. Full field rules: [Evidence ledger](references/evidence-ledger.md).

Source ledger, one row or JSON object per source:

| Field | Rule |
|---|---|
| `id` | Stable `S-NN`; referenced by claims |
| `type` | `primary` or `secondary` |
| `locator` | URL, or path/commit/anchor that another reviewer can resolve |
| `title` | Short human label |
| `date` | Source's own date/version date (ISO recommended) |
| `accessed` | When inspected |
| `license` / `auth` | Redistribution/authorization note, or `unknown` |

Claim record, one per row or `CLAIM:` block:

| Field | Rule |
|---|---|
| `id` | Stable `C-NN` |
| `claim` | One sentence, with version/date/scope where it drifts |
| `sources` | One or more `S-NN` that resolve |
| `confidence` | `high`/`medium`/`low`/`unknown` |
| `state` | `Observed`/`Inference`/`Proposal`/`Unknown` |
| `locator` | Direct locator, required for `Observed` |
| `contradicts` | `C-NN` of a conflicting claim, if any |
| `resolution` | `K-NN` that declares/resolves it, if any |

Contradiction record: `K-NN` pairs `C-xx` and `C-yy`, states the scope test and the outcome (`resolved` with rule + winner, or `open` with settling test).

Exit: every claim resolves to sources; every source is typed, located, dated and access-dated; every conflict is declared; every Observed claim has a direct locator.

## 7. Apply stopping rules

Stop when the decision is served, not when the topic is exhausted. Stop when **any** of these holds:

| Rule | Condition |
|---|---|
| Decision satisfied | Every decision-changing sub-question has applicable evidence, a declared `OPEN` conflict, or a bounded `Unknown` with a settling test |
| Independence reached | Two or more independent origins agree on each load-bearing claim, and a new source only repeats existing lines |
| Diminishing returns | New searches return sources already traced to known origins |
| Conflict stable | The conflict survives the scope test and would need authorization (private source, external run) the task does not hold |
| Budget bound | The task's time/source limit is reached; report what remains unverified rather than padding |

If you stop short of Decision satisfied, say so explicitly and hand the unresolved items with their settling tests. A thorough report that hides a load-bearing `Unknown` is worse than a short one that names it.

## 8. Synthesize and sign off

Write for the decision: one paragraph answering the actual question, then the matrix, sources, contradictions and unknowns. Route interpretation by domain:

- Requirements decisions -> Yukari (the finding becomes a source for `R-NN`).
- Domain-specific interpretation (security, data, performance) -> consume the domain lead's reading; do not override it with a search result alone.
- Independent QA -> Rinne verifies traceability, state labels and evidentiary fit.

Run the local checker before handoff (see [tool README](tools/README.md)):

```
py -3.13 tools/evidence_ledger.py <note.md> --ledger <ledger.json|ledger.md> --json
```

The checker validates structure: source/source-ID presence, source completeness, confidence labels, Observed locators, undeclared conflicts, and primary-supported-by-secondary warnings. It does not judge whether a source truly supports a claim; that is Rinne's review.

Sign-off gate:

| Check | Evidence required | Owner of truth |
|---|---|---|
| Claims trace to sources | Checker exit `0` (or explained findings), ledger attached | Fuyuka |
| State and confidence honest | Matrix with state + confidence + boundary per claim | Fuyuka |
| Contradictions declared | `K-NN` records, resolved or `OPEN` with settling test | Fuyuka |
| Primary-source rule honored | No primary claim rests only on secondary where primary was obtainable | Fuyuka, checked by Rinne |
| Unknowns explicit | Each `Unknown` names the discriminating test | Fuyuka |
| Independent fit | Rinne verdict `PASS` / `PASS_WITH_LIMITATIONS` / `FAIL` / `BLOCKED` / `NOT_TESTED` | Rinne |

Change after delivery: when new primary evidence conflicts with a delivered claim, supersede the claim visibly (keep the ID, link the replacement) and change the conclusion. Do not defend an earlier answer against source evidence.
