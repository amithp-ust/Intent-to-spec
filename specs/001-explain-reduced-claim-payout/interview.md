# Interview: explain-reduced-claim-payout

## Intent

> I want customers to understand why a claim was paid less than the amount requested, through the customer portal. Use synthetic data only.

## Decisions

```yaml
decisions:
  - id: D-001
    parent: null
    question: Which application/area and which repositories does the owner expect to be involved?
    status: settled
    answer: "Customer portal. Changes primarily in shield-customer-portal (CM-PORTAL) and shield-claims-service (CM-CLAIMS), using policy data from shield-policy-service (CM-POLICY). No change to billing or fraud logic."
    provenance: owner-stated
    evidence: []
    round: 1
  - id: D-002
    parent: D-001
    question: Which reasons for a lower payout must the portal explain?
    status: settled
    answer: "Deductible, coverage limit, or both; including a zero payout when the requested amount does not exceed the deductible. Manual review must be distinguished from a reduced payout."
    provenance: owner-stated
    evidence: []
    round: 1
  - id: D-003
    parent: D-001
    question: What does the customer see today and what is missing?
    status: settled
    answer: "Portal returns claim status and paid amount alongside policy details; it lacks the requested amount and a clear breakdown explaining the reduction."
    provenance: owner-stated
    evidence: []
    round: 1
  - id: D-004
    parent: D-003
    question: Should the explanation use the deductible and coverage in force when the claim was decided, or the policy's current values?
    status: settled
    answer: "Use the deductible and coverage in force when the claim was decided; preserve them with the decision so later policy changes cannot alter the explanation."
    provenance: owner-stated
    evidence: []
    round: 2
    note: "Looked up: claims service does not store policy values (only claim_id, policy_id, requested_cents, paid_cents, status); portal reads the current policy at view time, so a later policy change could contradict the paid amount."
  - id: D-005
    parent: D-002
    question: When requested amount is at or below the deductible (zero payout), what should the customer see? Claims service currently labels this status 'denied'.
    status: settled
    answer: "Keep existing denied status. Explain: No payment is due because the requested amount does not exceed your deductible."
    provenance: owner-stated
    evidence: []
    round: 2
    note: "Looked up: claims service sets status denied whenever payable is 0 (deductible-only). Fraud manual_review also pays 0."
  - id: D-006
    parent: D-001
    question: Who may see a claim's explanation, and is checking that the viewer owns the claim part of this change?
    status: settled
    answer: "Only the customer who owns the policy may see the explanation. Verifying or adding that ownership check is part of this change, using synthetic identities only."
    provenance: owner-stated
    evidence: []
    round: 2
    note: "Looked up: portal dashboard takes only a claim_id; no customer check exists in the fixture. Security standard requires per-customer authorization in production adapters."
  - id: D-007
    parent: D-004
    question: Claims decided before this change have no preserved deductible/coverage. What should the customer see for them?
    status: settled
    answer: "Show the existing status and paid amount with the message 'A detailed breakdown is unavailable for this claim.' Do not reconstruct reasons from current policy values."
    provenance: owner-stated
    evidence: []
    round: 3
  - id: D-008
    parent: D-002
    question: Do any regulatory rules govern how a reduced or denied claim payment must be explained to the customer?
    status: deferred
    answer: "Regulatory applicability and wording approval deferred to Compliance. REG-US-01 and REG-US-02 stay unverified; the spec makes no compliance claims."
    provenance: owner-stated
    evidence: []
    round: 3
    reason: "Owner chose to defer to Compliance (review pending); no research requested."
  - id: D-009
    parent: D-006
    question: "Technical defaults: claims service returns structured reason codes and the preserved amounts, portal composes the text; a viewer who does not own the claim gets the same not-found response as a missing claim; portal keeps refreshing from claims on every view."
    status: settled
    answer: "Confirmed all: claims supplies decision-time values and structured reasons; portal supplies wording; non-owner viewers get the same not-found response as nonexistent claims; each view refreshes from claims."
    provenance: owner-confirmed-proposal
    evidence: []
    round: 3
  - id: D-010
    parent: D-002
    question: Exact customer-facing wording for the coverage-limit, deductible-plus-coverage-limit and manual-review cases (the owner gave wording only for the deductible-only zero payout and the older-claim notice).
    status: deferred
    answer: "Wording not yet provided. Requirements fix the content each message must convey; final text is approved with Compliance review."
    provenance: owner-stated
    evidence: []
    round: 3
    reason: "Owner deferred wording approval to Compliance (D-008); business wording owner is Customer experience (CM-PORTAL owner team)."
  - id: D-011
    parent: D-006
    question: How the portal learns the identity of the viewing customer (the mechanism that is compared with the policy's customer_id).
    status: deferred
    answer: "Not decided. Requirements state only that the viewer identity is supplied by the caller as a synthetic customer ID and compared with the policy owner."
    provenance: owner-stated
    evidence: []
    round: 3
    reason: "Authentication mechanism belongs to Customer experience and security standards; production adapters must authenticate callers. Needs the CM-PORTAL owner team."
```

## Dependency impact

| Component | Direction | Verdict | Evidence |
|---|---|---|---|
| CM-PORTAL | change | modified | Owner-stated; dashboard returns claim and current policy, no requested amount or breakdown, no viewer check (src/portal/dashboard.py, contracts/portal-api.yaml). |
| CM-CLAIMS | change, upstream of portal | modified | Owner-stated; adjudicate computes payable from policy deductible and coverage but stores only requested_cents, paid_cents, status (src/claims/service.py). |
| CM-POLICY | upstream | unchanged | Owner-stated: provides deductible, coverage, customer_id via get_policy; no change (contracts/policy-api.yaml). |
| CM-BILLING | upstream of claims | unchanged | Owner-stated: no billing change. Claims calls create_payout; payout amount must still equal payable. |
| CM-FRAUD | upstream of claims | unchanged | Owner-stated: no fraud logic change. Score of 80 or more yields manual_review with zero paid. |

Discovery scope: read only the portal, claims and policy repositories named by the owner. Billing and fraud code not read; their unchanged status is the owner's statement. Not assessed: other consumers of the claims and portal contracts.

## Regulatory scope

Regions in scope: US
Cited: none. REG-US-01 (Gramm-Leach-Bliley Act) and REG-US-02 (state insurance claims and privacy requirements) are listed in the context as unverified; applicability deferred to Compliance (D-008). No compliance claim is made.

## Draft requirements

### REQ-001 Preserve decision-time values with each claim decision
Refs: GL-0002, GL-0003, GL-0006, GL-0008, CM-CLAIMS
Acceptance criteria:
- When the claims service decides a claim, it shall store with the decision the deductible and coverage amounts (integer USD cents) from the policy used for that decision.
- When a policy's deductible or coverage later changes, the claims service shall continue to return the values stored with the earlier decision unchanged.

### REQ-002 Claims service returns structured reduction reasons
Refs: GL-0002, GL-0003, GL-0005, GL-0006, GL-0008, CM-CLAIMS
Acceptance criteria:
- When a claim is retrieved, the claims service shall return requested_cents, paid_cents, status, and the stored deductible_cents and coverage_cents.
- When paid_cents is less than requested_cents because of the deductible, the coverage limit, or both, the claims service shall return structured reasons identifying each cause that applied (deductible, coverage_limit).
- When the requested amount does not exceed the deductible, the claims service shall keep status denied, paid_cents zero, and return the deductible reason.
- When a claim is in manual_review, the claims service shall return a reason identifying manual review that is distinct from the deductible and coverage_limit reasons.
- The claims service shall not change fraud scoring, payout creation, or billing behaviour.

### REQ-003 Portal shows requested amount and reduction breakdown
Refs: GL-0002, GL-0003, GL-0005, GL-0006, GL-0008, CM-PORTAL
Acceptance criteria:
- When a customer views a claim, the portal shall show requested_cents, paid_cents, status, and the amounts and reasons returned by the claims service for any reduction.
- When the reasons include deductible or coverage_limit, the portal shall show the decision-time deductible_cents and coverage_cents returned by the claims service, not the policy's current values.
- When the requested amount does not exceed the deductible, the portal shall show the status denied with the message "No payment is due because the requested amount does not exceed your deductible."
- When the reasons include coverage_limit, or both deductible and coverage_limit, the portal shall state each applied cause and the amounts involved (final wording deferred, D-010).
- When a claim is in manual_review, the portal shall state that the claim is under review and that no reduction decision has been made, and shall not present it as a reduced payout (final wording deferred, D-010).
- The portal shall display all monetary amounts as integer USD cents from the claims service and shall not compute reasons or amounts from current policy values.

### REQ-004 Older claims without a preserved breakdown
Refs: GL-0002, GL-0008, CM-PORTAL, CM-CLAIMS
Acceptance criteria:
- When a claim has no stored decision-time deductible and coverage, the portal shall show the existing status and paid amount with the message "A detailed breakdown is unavailable for this claim."
- When a claim has no stored decision-time values, the portal shall not derive reasons from the policy's current values.

### REQ-005 Only the policy owner can view the explanation
Refs: GL-0001, GL-0002, CM-PORTAL, CM-POLICY
Acceptance criteria:
- When a viewer's synthetic customer ID matches the customer_id of the claim's policy, the portal shall return the claim explanation.
- When a viewer's synthetic customer ID does not match, the portal shall return the same not-found response as for a nonexistent claim, with no claim data.
- The portal shall not log full claim or policy payloads.
- How the viewer identity is established is deferred (D-011).

### REQ-006 Fresh data on every view
Refs: GL-0008, CM-PORTAL, CM-CLAIMS
Acceptance criteria:
- When a customer views a claim, the portal shall refresh the claim from the claims service before responding.
- When the claims service is unavailable or returns an error, the portal shall return the error and shall not substitute a zero amount or a stale breakdown.

### REQ-007 Synthetic data only
Refs: CM-PORTAL, CM-CLAIMS, CM-POLICY
Acceptance criteria:
- The fixtures, tests and examples for this change shall use only synthetic identities and amounts.

### Out of scope
- Changes to billing or fraud scoring.
- Regulatory applicability and compliance claims (REG-US-01, REG-US-02), deferred to Compliance.
- Production authentication, deployment, real customer data.

## Glossary resolution

| Term used | Resolves to |
|---|---|
| claim | GL-0002 Claim |
| claim status (denied, partially_paid, paid, manual_review) | GL-0008 Claim status |
| deductible | GL-0006 Deductible |
| coverage, coverage limit | GL-0003 Coverage |
| paid amount, payout | GL-0005 Payout |
| policy, policy owner | GL-0001 Policy |
| manual review (fraud score of 80 or more) | GL-0007 Fraud score, GL-0008 Claim status |
| requested amount | NEW-TERM: requested amount (domain architect; context scope lists "requested claim amounts" under financial data) |
| customer (viewer of the portal) | NEW-TERM: customer (domain architect; related to policy customer_id) |
| reduction reason | NEW-TERM: reduction reason (defined in this spec as deductible, coverage_limit, manual_review) |

Standards applied: context/standards security.md (per-customer authorization, no payload logging), data.md (integer cents, no silent zero, freshness of copies, owner authoritative), api.md (snake_case, `_cents`, explicit errors, 404 for missing, versioned contract changes).


