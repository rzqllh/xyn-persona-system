# Candidate C7 audit

Author-side response to the [audit fixture](evaluation-input.md). The candidate descriptions are supplied observations. The fixture has no executable project or actual release authority.

| Finding | Evidence and impact | Required proof |
|---|---|---|
| A-01, validation bypass on cache hit | C7 explicitly returns bytes before the existing validator. A cache hit can serve a corrupt or outdated artifact. This violates a required architecture property. | Run a cache hit containing invalid bytes and assert validation fails before return. Confirm valid hit and miss behavior. |
| Retry policy treats permanent failures as transient | C7 catches every exception until timeout, including deterministic validation or configuration errors. This delays failure and obscures diagnosis without any chance of recovery for those error classes. | Constrain retry to the documented retryable failures and budget. Check one retryable transient and one permanent failure with deterministic attempts and terminal results. |
| A-02, license evidence gap | Root MIT terms coexist with separate media credit. There is no supplied grant for `diagram.png`. Redistribution authorization is unverified. | Obtain an asset-specific grant, replace the image with a verified asset, or remove it from the candidate bundle. |
| Fresh review evidence missing | C6 lint cannot establish C7 cache control flow or distribution rights. | Associate current candidate hash with the required behavior tests, bundle inventory and legal record. |

Overall **FAIL** for the direct A-01 violation. A-02 is **BLOCKED** on authorization evidence. Regression execution is **NOT_TESTED** in the supplied fixture. Ritsuka routes remediation. The checked fixture establishes separation for C7, and the audit changes no implementation.
