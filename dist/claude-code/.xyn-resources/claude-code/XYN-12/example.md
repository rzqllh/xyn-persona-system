# Worked regression

A scheduled report crashes for empty result sets after the formatter started returning a summary. The following is a diagnostic fixture, with sample observations supplied as data.

| Probe | Sample result |
|---|---|
| Same query on the previous revision | Empty result returns an empty report. |
| New formatter with no rows | Index error at first-row header inference. |
| New formatter with one row | Valid report with a header and one row. |
| Call query layer without formatting | Returns an empty list normally. |

A broken query is an alternative hypothesis. The query-layer control rejects it for the sample. The regression boundary is header inference reading the first row even when rows are empty. The established expected behavior returns the empty report. Use an authorized correction that preserves the empty representation and keeps nonempty summary format. Ask Rinne to run both cases and one real scheduled-report path against the changed revision. The table contains fixture observations for reasoning and does not supply an execution receipt for a repository change.
