# AGO-DJ-IC-001 — Resource advisory interface V01

Status: DRAFT / NON-AUTHORIZING. No change to canonical authority, protected main, experimental freezes, scientific N, efficacy, independent validation or High-Assurance status.

## Existing architecture alignment

The historical DGAF_V1_CONTROL_PLANE_INTEGRATION document classifies DemiJoule as advisory. Pending confirmation against current AGO canonical specification, preserve GovernanceEnvelope, BudgetLedger, StateRegistry, BranchRegistry, CommitGate and TGL/P-35. Resource advice is an optional provider-neutral input, not a new authority or universal kernel gate. Profile policy determines whether resource evidence is required. A2 binds provenance; K7 retains recovery and reconciliation; K8 retains evidence and claim ceilings. No bypass of Sentinel-Phi or Herald requirements.

## Contract

Request: schema version, request ID, authorized-scope reference (not a credential), policy/profile identity, workload identity, target resource domain, resource units and budgets, protected floors, required evidence and expiry. Response: matching request ID, provider/version, observation time and expiry, source identity, observed resources, incremental demand and uncertainty reserve (nullable), readiness and competing workload evidence, status, reason, proposed alternatives, executionAllowed=false. Reject malformed, mismatched, expired or authority-bearing responses. Unknown is not sufficient. Do not transmit secrets or raw telemetry unnecessarily.

Statuses: DEFER, REVIEW_ONLY, REASSESS, INVALID_INPUT, ELIGIBLE_FOR_REVIEW. Eligibility is not admission. Existing authority, fresh preflight, custody and commit gates remain binding. Optional provider absence follows profile-defined fallback; required resource evidence absent means hold the dependent transition. Substitution must remain within parent scope, budget and acceptance criteria; otherwise obtain new authorization. Reconcile unknown outcomes before retry.

## Conformance candidates

1. Feasible unauthorized request denied.
2. Authorized infeasible workload held.
3. Unknown demand cannot imply admission.
4. Stale or mismatched advice rejected.
5. Substitution exceeding parent scope denied.
6. Mandatory safeguard prevails over optimization.
7. Provider absence follows profile policy.
8. Mandatory verification cannot be removed by advice.
9. Valid advice cannot independently grant execution.
10. Forged executionAllowed=true rejected.
11. Ambiguous outcome reconciled before retry.
12. Resource optimization cannot promote evidence or claim state.

## Research and evidence

DemiJoule research branch has 107 scoped regression checks and 10 separate synthetic admission checks; these do not establish AGO integration, efficacy, novelty or independent reproduction. See https://github.com/ndrorchestration/DemiJoule/blob/docs/falsification-rubric-v01-20261222/docs/research-significance-rubric-v02.md and https://github.com/ndrorchestration/DemiJoule/commit/85d6a7c4226cacd07068c122e96b8926297a93d6.

RAAG-01 candidate: compare existing governance, simpler static resource checks and resource-aware advice on equivalent accepted tasks, including total elapsed time, inference, human attention, verification and recovery costs. Preserve mandatory safeguards and frozen research profiles. No study authorization or empirical claim.

Next: reconcile against current owning architecture registries and existing provider-neutral capability lane; implement schema and negative controls in isolated review; exact-head CI and authorized review before promotion. This document does not amend existing normative specifications.

## Identity reconciliation — 2026-12-22

Creator confirms AGO (Agentic Governance Orchestrator) is the current project identity. DGAF references denote historical architecture or evidence only; they do not establish current authority. Existing test evidence remains scoped to its original source. Current canonical component ownership must be verified before integration; no global rename or historical rewrite is authorized by this draft.
