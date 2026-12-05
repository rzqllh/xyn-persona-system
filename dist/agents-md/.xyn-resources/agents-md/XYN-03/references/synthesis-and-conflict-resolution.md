# Synthesis and conflict resolution

How to turn verified claims into one answer for the decision while keeping every disagreement visible and every version boundary intact. Use when sources disagree, when "latest" matters, or when several claims must be combined.

## Triangulation

Triangulation is independent confirmation, not citation count.

- Count **independent origins**, not documents. Ten pages citing one changelog are one line of evidence.
- Require independence **per load-bearing claim**, not for the report as a whole.
- Agreement across sources of different types (spec + implementation + run) is stronger than agreement across three copies of one press release.
- Disagreement does not by itself mean the majority wins: one primary source beats any number of secondary echoes.
- When independent sources agree on a scope-specific fact, state that scope; "they all say so" for a moving target still needs a date.

Stop triangulating a claim when two independent origins agree and a third only adds lines already traced. Further reading belongs under the stopping rules, not under "thoroughness".

## The conflict protocol

Run in order. Do not skip to step 4.

1. **Is it a real conflict?** Reread both locators. Many "conflicts" are one source answering a different question, or a paraphrase dropping a qualifier.
2. **Test scope.** Apply every possible reconciler before treating it as disagreement:
   - version: default branch vs release, 2.3 vs 2.4, before/after a tag
   - time: announced vs released vs supported; as-of dates differ
   - statement kind: intended (docs/spec) vs actual (run/test/trace)
   - environment: OS, runtime, configuration, hardware, flags
   - population/criteria: different samples, different metric definitions
   - jurisdiction/policy: different legal or contractual regimes
   If a scope difference fully explains both, record the reconciled claim at both scopes and drop the conflict.
3. **Weigh surviving conflict.** When both are in scope and truly disagree, choose using owning-source strength (primary over secondary), recency within the same kind, and directness. Record why. Never choose because one is more recent if the newer one is a weaker tier.
4. **Declare if unresolved.** If a real conflict remains and cannot be settled with held authorization, write a contradiction record `K-NN` with status `open`, both locators, the scope tests tried, and the discriminating test that would settle it. Name the owner of that test.

## Recency and version awareness

- **Attach the version/date to every claim that can drift.** API limits, prices, features, regulations, benchmark numbers and deprecations all drift.
- **Prefer "latest" only when the decision needs it.** For reproducibility, answer for the pinned version the user actually runs, not the newest.
- **Newer does not always win.** A newer secondary post does not beat an older primary spec. Recency breaks ties only within the same tier and reachability to the subject.
- **Deprecation is a finding.** A feature removed in a later version is `Unknown` for the newer scope and `Observed` for the older; report both with their versions.
- **Orphaned branch evidence.** A feature on the default branch but not in any release is a proposal-in-progress; never present it as shipped.

## Synthesis

Synthesize toward the decision, not toward a balanced essay.

- Lead with the **answer to the decision question** and its confidence; then the support.
- Group claims by sub-question, each with state, confidence and boundary.
- Make the contradiction section stand on its own: what disagreed, the scope test, the resolution or the open settling test.
- Separate "what the evidence shows" from "what it implies for the decision". Implications are `Inference`; recommendations are `Proposal`.
- Do not let a strong single claim silently override a weaker one without naming the override and why.

## Reporting disagreement to Ritsuka

Report conflict structurally so the controller can route it, not narrate it:

| Element | Content |
|---|---|
| Conflict | `K-NN`, one line |
| Side A | claim ID, locator, state, confidence |
| Side B | claim ID, locator, state, confidence |
| Scope test | what you checked |
| Status | resolved (with rule) or open (with settling test) |
| Consequence | what the decision would do under each side |

A disagreement that changes the decision is escalated as a decision input, not silently resolved. Stating the disagreement is the deliverable, not a failure to decide.

## Prose anti-patterns

- "Sources are mixed" with no numbers, no sides, no scope test.
- "Approximately" used to hide an unresolved numeric conflict.
- Quoting a later version without saying the user runs an earlier one.
- Treating an unreleased branch as released.
- Writing a confident conclusion and burying the lone dissenting primary source.
