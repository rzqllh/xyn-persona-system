# Source evaluation

How to decide which source owns a claim, what that source can support, and what it cannot. Use before reading in depth, and again whenever a claim's locator feels vague.

## The owning-source question

For every sub-question ask: *who originates this fact?* Read from the originator, not from someone describing the originator.

| Sub-question | Owning source | Weak sources |
|---|---|---|
| What does the contract require? | Normative spec (RFC, W3C, ECMA, ISO), at the cited section | Tutorials summarizing it |
| What does the code do at version X? | Source at the tagged commit, plus tests naming the behavior | README, blog "how it works" |
| Is version X released / does tag X exist? | Tag list / release record / package registry metadata | "The docs say 3.5" |
| What did the project announce? | Changelog/release notes at the tag | News articles repeating the notes |
| Is it allowed to redistribute? | The license text and NOTICE/per-asset terms | "It's open source" |
| How fast/secure/large is it? | The benchmark/measurement with dataset, version, hardware, command | Vendor marketing page |
| Does the deployed system behave this way? | Actual run/trace/logs from the authorized environment | Documentation of intended behavior |

## Source tiers and what each supports

**Primary.** The artifact itself: spec text, source, release record, executed output, license, first-party API response at a timestamp.
Supports the specific fact it shows, for the version/scope it shows. Does **not** automatically support "in general", "in the latest version" or "on the default branch".

**Strong secondary.** Maintainer docs for an implemented behavior, an audit that cites the primary, a regression test that names the behavior. Supports a claim; still check the primary if a decision depends on it.

**Weak secondary.** Blog posts, summaries, AI-generated answers, cached snippets, marketing claims, forum posts. Supports only "this is what someone said"; use to find primary evidence, never as the finding itself. **A snippet or cached description is a lead, not evidence** - you have not inspected it.

## Repository and version provenance

Research about software must pin identity before pinning behavior.

- Record **canonical owner/repo** and the **selected revision** (SHA or tag). A tag name alone can be moved; a SHA cannot.
- Distinguish: repository default branch, released tag, package registry version, and deployed build. A finding is valid only for the surface it was checked on.
- A tag existing does not prove a published release asset; a package version string does not prove a separate release; a notice racing past does not prove a remote published release. Each needs its own receipt.
- When you copy text/code/assets, record the **file-specific** license. A root LICENSE can coexist with assets owned by others or with a NOTICE that adds conditions.

## Applying a source to a claim

A source supports a claim when all of these hold:

1. **Topic fit** - it addresses the same subject, not an adjacent one.
2. **Scope fit** - same version, date, population, environment, jurisdiction as the claim.
3. **Directness** - the passage says it or shows it, rather than the researcher inferring it across a gap. Cross-gap conclusions belong in `Inference`.
4. **Independence** - the source is not a copy of another source you already counted.
5. **Freshness** - within the recency the claim demands.

If any fails, the claim is `Inference`, `Unknown`, or narrower in scope. Do not widen a version-specific fact into a universal one.

## Anti-patterns

- **Byline laundering**: treating a well-known outlet as primary for a fact the project itself published.
- **README realism**: quoting intended behavior as actual behavior.
- **Main-branch creep**: using the default branch to answer a "version X" question.
- **Citation pile-up**: listing five sources that all descend from one origin and calling it triangulation.
- **Authority spill**: a source strong on topic A used as if strong on adjacent topic B.
- **True-of-anything claim**: a claim so vague ("it is fast and modern") that no locator could disconfirm it.
- **License inference**: assuming a code license covers bundled images, fonts or data.
