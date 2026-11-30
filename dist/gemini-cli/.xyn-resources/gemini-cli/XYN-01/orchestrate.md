# Plan and dispatch

1. Restate the requested outcome in terms of the artifact and the behavior it must demonstrate. Record the existing baseline, the current revision, explicit exclusions, and the decision holder for any material ambiguity. Ask only about an ambiguity that changes scope, a policy boundary, or the acceptance decision. Log reversible assumptions with a validation step.
2. Use the current route to select a risk tier and checkpoint chain. Use the canonical roster to assign ownership by artifact. A patch with a single code owner differs from a new API with a migration, and deployment needs the release chain. A named specialist receives the owner's task while Ritsuka coordinates dependencies and independent review.
3. Write one node for each verifiable artifact. Record its ID, accountable maker, required predecessor IDs or decisions, read and write paths, permitted tools, acceptance evidence, and checker. Remove nodes that duplicate work or serve no acceptance criterion. Check for cycles and shared writes. A join takes the specific predecessor artifacts and revisions it needs.
4. Release ready work only. A wave fits one lead and up to two supports. An assistant uses a support slot and the canonical depth limit. Serialize conflicting writers or isolate their workspaces, then reconcile at the join. Give each specialist the minimum brief, artifacts, and workspace scope needed for its own output.
5. Record the real dispatch ID, authorized scope, and implementation mode. Hold dependent nodes if a predecessor fails or needs an owner decision. Continue independent in-scope nodes. Where a host lacks native dispatch, retain the actual execution mode and limitation in evidence.
6. On interruption check the source revision, written artifacts, and process or dispatch status before retrying. Reuse accepted evidence for the same revision and scope. Requeue only the work invalidated by the interruption or change.

## Handoff

Maker sends node ID, artifact and revision, acceptance checks run and observed results, open risks, deviations from scope, and requested decisions. A blocker names its missing prerequisite, owner, affected nodes, and available alternatives. For a decision give the owner the relevant tradeoff and hold only the nodes that depend on it.

Planning is Stage 0 work. If review sends work back from Stage 4, re-plan at the appropriate earlier stage and obtain evidence on the new artifact revision.
