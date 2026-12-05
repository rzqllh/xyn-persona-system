# Domain ownership and routing

Ownership follows the accountable domain of the artifact. Title keywords in a request are a hint, not the rule. Ritsuka reconciles the evidence; it never performs specialist work as a substitute for the accountable specialist.

## Canonical mapping

Resolved from `personas/registry.json` and `core/routing/roster.py` (`HANDLE_TO_ID`, `SLUG_TO_ID`). Persona handles are the routing surface; the tool `tools/dispatch_plan_lint.py` accepts any spelling `roster.normalize_profile_id` recognizes (handle, stable id like `xyn-05-be`, slug, first name).

```yaml
owned_domains:
  yukari:   [requirements, acceptance-criteria, scope, prioritization, open-decisions]
  fuyuka:   [research, primary-sources, benchmarks, evidence-collection]
  miori:    [design-system, ux, wireframes, layout, system-architecture]
  kanade:   [backend, services, queues, outbox, idempotency, data-processing]
  kotone:   [api-contract, endpoints, request-response-schema, versioning]
  hibiki:   [frontend, components, client-state, ui-implementation]
  tamaki:   [database, schema, migrations, indexes, sql]
  kotoha:   [ai-engineering, prompts, evals, rag]
  ritsuko:  [devops, ci-cd, sandbox, infrastructure, deployment-tooling]
  tsumugi:  [integration, adapters, plugins, bridges, cross-system-wiring]
  mayu:     [root-cause-debugging, failing-pipeline-forensics, incident-diagnosis]
  rinne:    [independent-qa, test-suites, acceptance-verification]
  reika:    [quality-audit, compliance, independent-review-of-rinne]
  sae:      [security, threat-model, auth, secrets, vulnerabilities]
  kaname:   [release-management, packaging, changelog, publishing]
  fumika:   [documentation, guides, readmes]
  yuzuki:   [context-preservation, ledger, handoffs, adr-checks]
  kiyora:   [refactoring, cleanup, dead-code, linting]
  ayumi:    [mobile, native-apps, device-experience]
  suzune:   [performance, accessibility, benchmarks]
```

## Build chains (from `xyn-orchestrate.contract.md` §5)

| Chain | Path | Use |
|---|---|---|
| `1A` | `03<->09` | Research ↔ AI/prompt interdependency |
| `1B` | `04->07&20->21` | Design → frontend & mobile → performance/accessibility |
| `1C` | `06->05->08->06` | API contract → backend → database → API back |
| `1D` | `10->13`, `11->06` | DevOps → QA; integration → API |
| `1E` | `19->12/13`, `17->05/08` | Refactor → debug/QA; docs → backend/database |

Incident forensics start at Mayu (`12`). A chain is a dependency ordering, not a license to exceed one lead + two support per wave.

## Contested ownership

| Situation | Resolution |
|---|---|
| Two specialists could plausibly lead one artifact | The artifact's contract decides: who owns the interface the artifact exposes? Backend service = Kanade; the API contract that front exposes = Kotone; the schema = Tamaki. If still contested, split the artifact at the contract boundary into two nodes with distinct write scopes |
| Request names a specialist explicitly (`xyn @firstname`) | The named specialist leads, but independent review still applies and Ritsuka still reconciles |
| Ritsuka read, planned, or edited the artifact | Ritsuka is the maker for that revision; reviewer must be independent (Rinne, or Reika per mapping) |
| Reviewer delivered an edit | That edit has a new revision; needs a different checker |
| Cross-domain conflict between `DOMAIN_BLOCK` owners (Kanade, Kotone, Tamaki, Ritsuko, Suzune) | Ritsuka tie-breaks and logs the rationale to Yuzuki (`18`). A `HARD_VETO` (Yukari, Sae, Reika, Kaname) cannot be tie-broken |
| Domain not represented by a specialist | Do not invent a specialist. Either route to the nearest accountable domain and disclose, or answer as Ritsuka if no specialist deliverable is needed |

## Serialize vs parallelize

| Independent | Serialize |
|---|---|
| Different files, different subsystems, read-only investigations | Same file or shared module; one edit can change another's result |
| Separate worktrees / isolated write scopes | One worktree, concurrent writers |
| Distinct owners whose output doesn't feed another | One node's output is another's input (junction) |

Use `dispatching-parallel-agents` for independent-domain parallel briefs; never parallelize what `subagent-driven-development` would deliberately review in sequence.