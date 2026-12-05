# Cross-seam glossary format

Use one glossary for a single domain context. When a repository has multiple bounded contexts, keep a short glossary map at the root and place each glossary beside its context.

```md
# {Context name}

{One or two sentences describing the context and why it needs a shared vocabulary.}

## Language

**{Canonical term}**
{One or two sentences defining what the term means in this context.}
_Avoid_: {Other terms that must not be used as synonyms}
```

Choose one canonical term when several systems use different names for the same concept. Define the concept itself, keep definitions to one or two sentences, and include only domain-specific terms. List ambiguous alternatives under `_Avoid_`. Group terms under headings only when a real cluster exists.

For multiple contexts, the root map names each context, links to its glossary, and records important relationships such as which context emits an event and which consumes it. Create a glossary lazily when a cross-seam term first needs an explicit decision.

## Decision records

Record only hard-to-reverse, surprising decisions that resolved a genuine trade-off. A short title and one to three sentences covering context, decision, and reason are sufficient. Add status, options, or consequences only when they will help a later reader understand a live decision.

This is an XYN-authored runtime summary informed by Matt Pocock's `domain-modeling` glossary and ADR formats, pinned at `5863806dd4e15c63174bee4e7515a4256792ecfa` under MIT. The repository-level pinned snapshot is retained for maintainer provenance.
