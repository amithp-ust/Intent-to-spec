# Interview: claim-payout-shortfall-explanation

## Intent

> I want the claim explanation in the customer portal to tell the person who made a claim why the payout is lower than the amount they claimed. Use synthetic data only.

## Decisions

```yaml
decisions:
  - id: OPT-DISCOVERY
    parent: null
    question: "Owner asked: 'Yes, please check what else depends on this change, upstream and downstream.'"
    status: settled
    answer: requested
    provenance: owner-stated
    evidence: []
    round: 1
  - id: D1
    parent: null
    question: Which application components change, and which are only read?
    status: settled
    answer: "CM-PORTAL and CM-CLAIMS change. CM-POLICY is read only (policy owner and coverage). CM-BILLING, CM-FRAUD and CM-UW-RULES do not change."
    provenance: owner-stated
    evidence: []
    round: 1
  - id: D2
    parent: D1
    question: "Which claim outcomes does the explanation cover? (D2a looked-up: today the claims service sets status partially_paid when payable < requested, where payable = min(max(0, requested - deductible), coverage); denied when requested <= deductible; manual_review when fraud score >= 80, with paid_cents 0.)"
    status: settled
    answer: "Covered: (a) partially paid because of the deductible, the coverage limit, or both together; (b) zero payout where the amount claimed does not exceed the deductible (status stays 'denied', message explains the deductible); (c) manual review (fraud score 80 or more), which is not a reduced payout: the message says the claim is under review and no payout decision has been made. A claim paid in full needs no reduction explanation."
    provenance: owner-stated
    evidence: [EV-01]
    round: 1
  - id: D3
    parent: D1
    question: "What must the person see to understand why the payout is lower than claimed (reasons only, or also the amounts: claimed, deductible, coverage limit, paid)? Two causes exist in the code today: deductible and coverage limit, and both can apply to one claim."
    status: settled
    answer: |
      Reason and amounts, in US dollars with two decimals converted from cents. Exact messages:
      Deductible only: "Your claim was paid less than the amount you claimed because a deductible of {deductible} applied. Claimed: {claimed}. Deductible: {deductible}. Paid: {paid}."
      Coverage limit only: "Your claim was paid less than the amount you claimed because it exceeds your coverage limit of {coverage}. Claimed: {claimed}. Coverage limit: {coverage}. Paid: {paid}."
      Both: "Your claim was paid less than the amount you claimed because a deductible of {deductible} applied and the remaining amount exceeds your coverage limit of {coverage}. Claimed: {claimed}. Deductible: {deductible}. Coverage limit: {coverage}. Paid: {paid}."
      Zero payout: "No payment is due because the amount you claimed does not exceed your deductible of {deductible}."
      Manual review: "Your claim is under review. No decision on the payout has been made yet."
    provenance: owner-stated
    evidence: []
    round: 1
  - id: D4
    parent: D1
    question: "If the policy's deductible or coverage changes after a claim is adjudicated, should the explanation keep describing the reasons at the time of the decision, or follow the current policy?"
    status: settled
    answer: "Describe the policy at decision time: use the deductible and coverage in force when the claim was decided, stored with the claim decision so a later policy change cannot alter the explanation. Claims decided before this change have no stored values: show the status and paid amount with the message 'A detailed breakdown is unavailable for this claim.' and never rebuild reasons from current policy values."
    provenance: owner-stated
    evidence: []
    round: 1
  - id: D5
    parent: D4
    question: "Authorization (context note N3, looked-up: portal dashboard and claims get_claim have no customer check; CM-POLICY policy carries customer_id). Who may see the explanation, and how is the person who made the claim identified, or who decides?"
    status: settled
    answer: "Only the person who owns the policy can see the explanation. The caller supplies a synthetic customer id and the portal compares it with the customer id on the policy. Anyone else gets the same 'not found' response as for a claim that does not exist, with no claim data. Verifying this ownership is part of this change."
    provenance: owner-stated
    evidence: [EV-01, EV-02, EV-03]
    round: 2
  - id: D6
    parent: D1
    question: "Region/line scope (note N2, looked-up: REG-US-02 is verified for California homeowners insurance only). Does this change apply only to California homeowners claims, or to other states or lines?"
    status: settled
    answer: "California homeowners insurance claims only (region US). All other states and insurance lines are out of scope. Use the existing verified register entries REG-US-01 and REG-US-02 for the declared scope, with portal-only denial notices as described in REG-US-02. Fix round 3 supersedes the earlier all-US, all-lines answer and resolves the earlier Compliance deferral by narrowing scope. No additional regulatory claims or internet research."
    provenance: owner-stated
    evidence: []
    round: 3
  - id: OPT-RESEARCH
    parent: D6
    question: "Owner: 'I do not want internet research.'"
    status: settled
    answer: declined
    provenance: owner-stated
    evidence: []
    round: 2
  - id: D7
    parent: D4
    question: "For a claim in manual review that was recorded before this change (no stored policy values): show the under-review message (D3 manual-review text), or 'A detailed breakdown is unavailable for this claim.'?"
    status: settled
    answer: "A claim in manual review shows the under-review message whenever it was recorded: 'Your claim is under review. No decision on the payout has been made yet.' That message needs no stored deductible or coverage. 'A detailed breakdown is unavailable for this claim.' is only for older claims that were already decided."
    provenance: owner-stated
    evidence: []
    round: 2
  - id: D8
    parent: D5
    question: "How does the portal learn the caller's customer id? (Owner, fix round 2: this is not a deferral; it replaces the earlier DEF-2 and the 'Customer experience decides' sentence in D5.)"
    status: settled
    answer: "The caller supplies a synthetic customer id with each request, and the portal compares it with the policy's customer id. The owner reconfirmed this settled decision on 2026-12-02."
    provenance: owner-stated
    evidence: []
    round: 4
  - id: P1
    parent: D4
    question: "Proposed default (claims side): CM-CLAIMS stores, with each decided claim, deductible_cents and coverage_cents as read from CM-POLICY at decision, and returns an 'explanation' object {reason_code, message} built from integer cents, rendered with the exact D3 messages. Reason codes: deductible, coverage_limit, deductible_and_coverage_limit, deductible_exceeds_claim, under_review, breakdown_unavailable. Rules: manual_review -> under_review (any claim, any time); status denied -> deductible_exceeds_claim; partially_paid with deductible > 0 and requested - deductible > coverage -> deductible_and_coverage_limit; partially_paid with deductible > 0 otherwise -> deductible; partially_paid with deductible = 0 -> coverage_limit; paid in full -> explanation null; a decided claim with no stored values -> breakdown_unavailable (never recomputed from current policy). Money shown as $1,234.56 (thousands separators, two decimals) using integer arithmetic only. Idempotent retry returns the stored explanation unchanged. Claims also returns requested_cents (already stored) unchanged."
    status: settled
    answer: "Accepted as proposed, except that context snapshot 4 corrects the manual-review classification: manual review has no claim decision and no reason code. Display only the existing manual-review message, at any age. The original proposal above is retained for decision history."
    provenance: owner-confirmed-proposal
    evidence: []
    round: 3
  - id: P2
    parent: P1
    question: "Proposed default (portal side): CM-PORTAL adds requested_cents, explanation reason_code and explanation message (nullable) to its claim_status copy through an explicit migration; every dashboard open refreshes the copy from CM-CLAIMS (claims remains authoritative; overwrite reconciles; copies from before the change are overwritten on next open). The portal shows the claims message verbatim and never builds or rebuilds reasons itself. If CM-CLAIMS is unavailable the error propagates and the cached copy is not served (existing behaviour). The dashboard takes a customer_id, reads the policy through CM-POLICY, and when the policy's customer_id differs it raises the same not-found error as an unknown claim, with no claim, policy or explanation data and no indication that the claim exists. Messages and amounts are not written to logs."
    status: settled
    answer: "Accepted as proposed except for claims-service failure handling, which D9 supersedes."
    provenance: owner-confirmed-proposal
    evidence: []
    round: 3
  - id: P3
    parent: P2
    question: "Proposed default (contracts): claims-api.yaml Claim gains optional explanation and the stored deductible_cents and coverage_cents as additive fields (minor version bump, compatible); portal-api.yaml dashboard gains required customer_id input, requested_cents and explanation in the claim object, and a 404 for a non-owner, which is a breaking change to the portal contract and is versioned explicitly (0.2.0 with the change recorded). CM-POLICY, CM-BILLING, CM-FRAUD and CM-UW-RULES contracts stay unchanged. Out of scope: any transition from manual_review to a decided outcome (claims has none today)."
    status: settled
    answer: "Accepted as proposed."
    provenance: owner-confirmed-proposal
    evidence: []
    round: 3
  - id: D9
    parent: P2
    question: "What happens when CM-CLAIMS fails, and does CM-BILLING participate in the claim-explanation dependency rule?"
    status: settled
    answer: "For claim explanation, CM-BILLING does not change and is not called. If CM-CLAIMS is unavailable or returns an error, the portal returns exactly 'The claim explanation is not available right now.' and never a zero amount or an old breakdown."
    provenance: owner-stated
    evidence: []
    round: 3
  - id: D10
    parent: D6
    question: How is the California homeowners scope enforced?
    status: settled
    answer: "All fixtures and test claims are synthetic California homeowners claims. Fixture selection guarantees scope; no runtime state or insurance-line check and no policy service change."
    provenance: owner-stated
    evidence: [EV-03]
    round: 4
  - id: D11
    parent: D4
    question: How are incomplete decision-time values handled?
    status: settled
    answer: "Pre-release decisions have no stored values. A decided claim missing either value is treated as an older claim and gets the exact unavailable-breakdown message. New decisions store both values. This supersedes the earlier fallback trigger that required both values to be missing and the earlier full-payment suppression for incomplete older records; manual review is not a decision."
    provenance: owner-stated
    evidence: [EV-01]
    round: 4
  - id: D12
    parent: D5
    question: Which outcomes share a not-found response?
    status: settled
    answer: "A missing claim, a claim of another person, and a claim whose policy has no customer ID share one identical not-found response containing no claim data: HTTP 404 with JSON body {\"error\": \"claim_not_found\"}."
    provenance: owner-stated
    evidence: [EV-02, EV-03, EV-04]
    round: 5
  - id: D13
    parent: D9
    question: What distinguishes a dependency failure from not found?
    status: settled
    answer: "A failed or unavailable claims service or policy lookup is distinct from a missing claim. Return HTTP 503 with exactly 'The claim explanation is not available right now.' and no substituted zero amount or old breakdown."
    provenance: owner-stated
    evidence: [EV-04]
    round: 5
  - id: D14
    parent: D13
    question: What numeric HTTP status applies to dependency failures?
    status: settled
    answer: "HTTP 503 with exactly the message 'The claim explanation is not available right now.'"
    provenance: owner-stated
    evidence: [EV-04]
    round: 5
  - id: D15
    parent: P1
    question: How are optional fields with no value serialized?
    status: settled
    answer: "Omit optional response fields that have no value; never serialize them as null. This supersedes the original null representation."
    provenance: owner-stated
    evidence: []
    round: 4
  - id: D16
    parent: D9
    question: Which portal paths use billing?
    status: settled
    answer: "The explanation path does not call billing. The dashboard retains its existing billing call unchanged."
    provenance: owner-stated
    evidence: [EV-02, EV-05]
    round: 4
  - id: D17
    parent: P3
    question: What are the contract baselines and targets?
    status: settled
    answer: "Both OpenAPI files declare baseline 0.1.0. Apply the approved claims minor bump to 0.2.0 and the explicitly approved portal target 0.2.0. The targets are changes, not versions already declared by the baseline files."
    provenance: looked-up
    evidence: [EV-01, EV-02]
    round: 4
  - id: D18
    parent: OPT-DISCOVERY
    question: Did the owner confirm the source findings separately from proposed behavior?
    status: settled
    answer: "The owner confirmed all findings in EV-01 through EV-06 in fix round 4. Confirmation of existing facts is separate from approval of feature behavior. No external research was performed."
    provenance: owner-stated
    evidence: [EV-01, EV-02, EV-03, EV-04, EV-05, EV-06]
    round: 4
```

## Evidence

Source paths below are relative to the read-only app root (`C:\POC\Intent to spec\Shield-demo\_runs\apps`) or the pinned context root (`.tools\i2s-context-5`). The owner confirmed each finding in D18, separately from approving proposed behavior.

| Evidence | Source | Confirmed finding | Owner confirmation |
|---|---|---|---|
| EV-01 | `shield-claims-service\src\claims\service.py`, `shield-claims-service\contracts\claims-api.yaml`, `shield-claims-service\tests\test_claims.py` | D2 status and amount rules, `get_claim` lookup, retry behavior, and the 0.1.0 claims contract without explanation or decision-time fields. | Confirmed by owner (D18) |
| EV-02 | `shield-customer-portal\src\portal\dashboard.py`, `shield-customer-portal\src\portal\schema.sql`, `shield-customer-portal\contracts\portal-api.yaml`, `shield-customer-portal\tests\test_dashboard.py`, `shield-customer-portal\README.md` | D5 baseline has no ownership check; dashboard calls `premium_schedule`; cache copies claim status and paid amount; dependency failure is not masked. Portal contract baseline 0.1.0 documents 404. | Confirmed by owner (D18) |
| EV-03 | `shield-policy-service\src\policy\service.py`, `shield-policy-service\contracts\policy-api.yaml` | Policy lookup exposes customer ID, coverage, and deductible, but no state or insurance line. | Confirmed by owner (D18) |
| EV-04 | `context\standards\api.md`, `context\standards\data.md`, `context\standards\security.md`, `context\standards\naming.md` | Missing resources map to 404. Dependency errors must not be successful. | Confirmed by owner (D18) |
| EV-05 | `shield-billing-service\src\billing\service.py`, `shield-billing-service\contracts\billing-api.yaml`, `shield-fraud-scoring\src\fraud\scoring.py`, `shield-fraud-scoring\contracts\fraud-api.yaml`, `shield-underwriting-rules\contracts\underwriting-api.yaml`, `shield-policy-service\db\migrations\001_policy.sql` | Billing returns payout and premium data, not explanation reasons; fraud uses `policy_risk_view`; underwriting is an upstream policy dependency. | Confirmed by owner (D18) |
| EV-06 | `context\component-map.yaml`, `context\glossary.yaml`, `context\scope.yaml` | Component dependencies, proposed portal cache and ownership, no decision or reason code during manual review, and verified register entries for the narrowed scope. | Confirmed by owner (D18) |

## Discovery findings (looked-up, read-only local copies)

- Intent term "claim explanation" is GL-0009, owned by Claims platform (CM-CLAIMS). "Payout" is GL-0005 (Billing platform), "Deductible" GL-0006 and "Coverage" GL-0003 (Policy platform), "Claim status" GL-0008, "Claim" GL-0002.
- CM-CLAIMS `src/claims/service.py` `adjudicate` computes deductible and coverage cap but returns only `claim_id, policy_id, requested_cents, paid_cents, status`. No explanation field exists in `contracts/claims-api.yaml` (Claim schema) or in the stored claim.
- CM-PORTAL `src/portal/dashboard.py` `refresh_claim` copies `claim_id, policy_id, status, paid_cents` into `claim_status` (`src/portal/schema.sql`) every time a claim is opened. `requested_cents` is not copied, so the portal cannot show the claimed amount today. README states the dashboard does not display payment-reason explanations. `contracts/portal-api.yaml` claim object has no requested amount or explanation.
- The component map records the proposed replicated data: the claim explanation is added to the portal's `claim_status` copy and refreshed with status and amounts on each open (reviewer: domain architect). Existing portal test `test_dependency_failure_is_not_masked_by_cache` shows a claims failure currently propagates rather than serving the cache.
- CM-POLICY `get_policy` returns coverage_cents, deductible_cents, status; the portal already reads it for the dashboard. CM-BILLING `create_payout` echoes the payable amount; billing holds no reason data. CM-FRAUD reads `policy_risk_view` from CM-POLICY (declared in map and both contracts); its score only triggers manual_review.
- Standards in play: data.md (money in integer cents; owning component authoritative; specify freshness and reconciliation for any copy; never substitute zero for missing data), api.md (snake_case, `_cents`, version breaking contract changes, propagate dependency errors), security.md (authorize per customer and operation; do not log full claim payloads; synthetic data only), naming.md.

### Notes for the context owner (gaps, not decisions)
- N1: REG-US-01 references `specs/001-claim-settlement-explanation`; the current folder is `specs/001-claim-payout-shortfall-explanation`. D6 confirms use of the existing register for the narrowed scope without requesting register edits.
- N2: REG-US-02 states its scope as California homeowners insurance with portal-only denial notices, matching the owner's revised scope (D6).
- N3: No authorization check by customer exists in the portal `dashboard`, and `get_claim` in CM-CLAIMS has no customer identifier, so "the person who made the claim" cannot be verified from the current contracts (security.md requires per-customer authorization). Handled in REQ-006.
- N4: The portal declares no dependency on the claim explanation cache beyond the proposed note in the component map.
- N5: The merged context snapshot (df961ee1324e2a1a60a4e4c3c9d7222115c5e495) adds GL-0010 to GL-0014 and assigns GL-0011 to CM-POLICY and GL-0010, GL-0012, GL-0013, GL-0014 to CM-CLAIMS. CM-PORTAL still owns no glossary terms and keeps the replicated-data note.

## Dependency impact

| Component | Direction | Verdict | Evidence |
|---|---|---|---|
| CM-CLAIMS | touched | impacted-handled | D1, D2, D3, D4, P1, P3; REQ-001, REQ-002, REQ-003, REQ-004, REQ-008 |
| CM-PORTAL | touched, downstream of CM-CLAIMS | impacted-handled | D1, D5, P2, P3; REQ-005, REQ-006, REQ-007, REQ-008 |
| CM-POLICY | upstream of CM-CLAIMS and CM-PORTAL | compatible | D1 read only; contracts/policy-api.yaml get_policy unchanged; REQ-003, REQ-006 read deductible_cents, coverage_cents and customer_id |
| CM-BILLING | existing upstream neighbour of CM-CLAIMS and CM-PORTAL | no-impact | D1, D9; no billing call for claim explanation and no changes to existing billing flows or contracts |
| CM-FRAUD | upstream of CM-CLAIMS | no-impact | D1; contracts/fraud-api.yaml unchanged; fraud score only selects manual review (REQ-001) |
| CM-UW-RULES | two hops upstream via CM-POLICY | no-impact | D1; contracts/underwriting-api.yaml unchanged |

## Regulatory scope

Regions in scope: US

Cited: REG-US-01, REG-US-02

Scope detail: California homeowners insurance claims only (D6, D10). Synthetic fixture selection enforces this demo boundary, not runtime classification. Keep portal-only denial notices as described by REG-US-02. No other state or insurance line is covered. No external research or compliance certification.

## Glossary check

Verified against context snapshot `173c4ef6d4ac444558914cf1192837a4392f660d` (`.tools\i2s-context-5`), fetched at the operator's request on 2026-12-02. It supersedes `72e432364de20fb16df2ea396db2f61906576f05` for this session. GL-0012 and GL-0013 distinguish manual review from a claim decision and specify no reason code for manual review.

| Term used | Glossary ID |
|---|---|
| Policy | GL-0001 |
| Claim | GL-0002 |
| Coverage, coverage limit | GL-0003 |
| Deductible | GL-0006 |
| Payout, paid amount | GL-0005 |
| Fraud score | GL-0007 |
| Claim status (denied, partially_paid, paid, manual_review values) | GL-0008 |
| Claim explanation | GL-0009 |
| Claimed amount (requested amount, requested_cents) | GL-0010 |
| Policy owner (customer, the person who made the claim, customer_id) | GL-0011 |
| Claim decision (adjudication, decided claim) | GL-0012 |
| Reason code | GL-0013 |
| Manual review (manual_review, under review) | GL-0014 |

No unresolved terms remain.

## Draft requirements

### REQ-001 Select the explanation reason at the claim decision
Refs: GL-0002, GL-0003, GL-0005, GL-0006, GL-0007, GL-0008, GL-0009, GL-0010, GL-0012, GL-0013, GL-0014, CM-CLAIMS, CM-POLICY, CM-FRAUD, D2, P1, D11, D15, EV-01
Acceptance criteria:
- When a claim is in manual review, the claims service shall return no payout reason code.
- When a claim decision gives status `denied` because the claimed amount does not exceed the deductible, the claims service shall set reason code `deductible_exceeds_claim`.
- When a claim decision gives status `partially_paid`, the deductible is greater than zero and the claimed amount minus the deductible exceeds the coverage limit, the claims service shall set reason code `deductible_and_coverage_limit`.
- When a claim decision gives status `partially_paid`, the deductible is greater than zero and the claimed amount minus the deductible does not exceed the coverage limit, the claims service shall set reason code `deductible`.
- When a claim decision gives status `partially_paid` and the deductible is zero, the claims service shall set reason code `coverage_limit`.
- When a fully paid claim has both decision-time values, the claims service shall omit `explanation`.

### REQ-002 Render the exact customer messages
Refs: GL-0009, GL-0010, GL-0013, GL-0014, CM-CLAIMS, D3, P1
Acceptance criteria:
- When the claims service builds an explanation, the claims service shall render each amount from integer USD cents in the form `$1,234.56` (dollar sign, thousands separators, two decimals) using integer arithmetic only.
- When the reason code is `deductible`, the claims service shall set the explanation message to: "Your claim was paid less than the amount you claimed because a deductible of {deductible} applied. Claimed: {claimed}. Deductible: {deductible}. Paid: {paid}."
- When the reason code is `coverage_limit`, the claims service shall set the explanation message to: "Your claim was paid less than the amount you claimed because it exceeds your coverage limit of {coverage}. Claimed: {claimed}. Coverage limit: {coverage}. Paid: {paid}."
- When the reason code is `deductible_and_coverage_limit`, the claims service shall set the explanation message to: "Your claim was paid less than the amount you claimed because a deductible of {deductible} applied and the remaining amount exceeds your coverage limit of {coverage}. Claimed: {claimed}. Deductible: {deductible}. Coverage limit: {coverage}. Paid: {paid}."
- When the reason code is `deductible_exceeds_claim`, the claims service shall set the explanation message to: "No payment is due because the amount you claimed does not exceed your deductible of {deductible}."
- When a claim is in manual review, the claims service shall return only the status message as its explanation, with no reason code or payout breakdown: "Your claim is under review. No decision on the payout has been made yet."
- When the reason code is `breakdown_unavailable`, the claims service shall set the explanation message to: "A detailed breakdown is unavailable for this claim."

### REQ-003 Store decision-time policy values; never rebuild from current policy
Refs: GL-0003, GL-0006, GL-0009, GL-0012, CM-CLAIMS, CM-POLICY, D4, D7, P1, D11
Acceptance criteria:
- When a new claim decision is made, the claims service shall store both `deductible_cents` and `coverage_cents` read from CM-POLICY at that moment.
- When the policy's deductible or coverage changes after a claim decision, the claims service shall return the unchanged stored explanation for that claim.
- When a decided claim lacks either the stored deductible or the stored coverage, the claims service shall return `breakdown_unavailable` and the exact message "A detailed breakdown is unavailable for this claim."
- When a decided claim lacks either decision-time value, the claims service shall not derive reasons from current policy values.
- When a claim recorded before or after this change is in manual review, the claims service shall return the manual-review message from REQ-002 without requiring or storing decision-time values for that state.
- When a decision-time value needed for the explanation is missing from the policy response, the claims service shall raise an error and shall not substitute zero.

### REQ-004 Claims contract and idempotent retry
Refs: GL-0002, GL-0009, GL-0010, GL-0012, GL-0013, CM-CLAIMS, P1, P3, D15, EV-01
Acceptance criteria:
- When a caller reads a claim from the claims service, the Claim response shall retain `requested_cents` and support the additive optional fields `explanation`, `deductible_cents` and `coverage_cents`, returning the stored decision-time values when present.
- When the claims service returns an `explanation` object, the claims service shall include `message` and include `reason_code` only when applicable under REQ-001 through REQ-003.
- When an adjudication request is retried with the same claim ID, policy ID and claimed amount, the claims service shall return the stored claim including the unchanged explanation.
- When an adjudication request reuses an existing claim ID with a different policy ID or claimed amount, the claims service shall reject it as a conflicting retry.
- When an optional claims response field has no value, the claims service shall omit that field instead of returning null.

### REQ-005 Portal copy and display of the explanation
Refs: GL-0002, GL-0008, GL-0009, GL-0010, GL-0013, CM-PORTAL, CM-CLAIMS, D3, P2, D11, D15, EV-02
Acceptance criteria:
- When a claim is opened in the portal, the portal shall refresh its claim copy from CM-CLAIMS, including requested_cents, explanation reason code and explanation message, which an explicit migration adds as nullable columns to `claim_status`.
- When the portal shows an explanation, the portal shall show the claims-service message verbatim.
- When the portal shows an explanation, the portal shall not build, change or rebuild reasons itself.
- When a claim has no explanation (paid in full), the portal shall show no reduction message.
- When an older decided claim has `breakdown_unavailable`, the portal shall show its status, paid amount, and the exact message from REQ-003.
- When an optional portal response field has no value, the portal shall omit that field instead of returning null.
- When the claims service is unavailable or fails, the portal shall apply the failure behavior in REQ-007 instead of serving the cached copy.
- When a cached claim row predates the migration, the portal shall overwrite it from CM-CLAIMS on the next open.

### REQ-006 Only the policy owner can see the claim and explanation
Refs: GL-0001, GL-0002, GL-0009, GL-0011, CM-PORTAL, CM-POLICY, D5, D8, D12, EV-02, EV-03, EV-04
Acceptance criteria:
- When a caller opens a claim in the portal, the portal shall require a synthetic customer id with each request and compare it with the customer_id on the claim's policy read from CM-POLICY.
- When CM-CLAIMS reports that the claim does not exist, the portal API shall return HTTP 404 with the exact JSON body `{"error": "claim_not_found"}`.
- When the claim belongs to another policy owner, the portal API shall return the identical HTTP 404 status and exact JSON body `{"error": "claim_not_found"}`.
- When a returned policy has no customer ID, the portal API shall return the identical HTTP 404 status and exact JSON body `{"error": "claim_not_found"}`.
- When the portal returns the common not-found response, the portal shall not include any claim, policy, or explanation data.
- When the customer id is missing, the portal shall treat the request as a non-match and return the identical HTTP 404 status and exact JSON body `{"error": "claim_not_found"}`.

### REQ-007 Failure handling, logging and synthetic data
Refs: GL-0009, CM-PORTAL, CM-CLAIMS, CM-POLICY, CM-BILLING, context/standards/api.md, context/standards/data.md, context/standards/security.md, D10, D12, D13, D14, D16, EV-02, EV-04
Acceptance criteria:
- When CM-CLAIMS is unavailable or fails for a reason other than claim not found, the portal callable shall report a dependency failure with the exact message "The claim explanation is not available right now."
- When the policy lookup fails or is unavailable, the portal callable shall report a dependency failure with the exact message "The claim explanation is not available right now."
- When the portal API represents either dependency failure, the portal API shall return HTTP 503 with the exact message "The claim explanation is not available right now."
- When the portal reports either dependency failure, the portal shall not include a substituted zero amount or cached breakdown.
- When the portal handles a claim explanation request, the portal shall not call CM-BILLING.
- When the portal handles the existing dashboard flow, the portal shall retain its existing CM-BILLING `premium_schedule` call unchanged.
- When the claims service handles a claim, the claims service shall not write explanation messages, amounts or claim payloads to logs.
- When the portal handles a claim, the portal shall not write explanation messages, amounts or claim payloads to logs.
- When a fixture or test claim is created for this change, the test suite shall use synthetic California homeowners claims only.
- When the explanation path handles an in-scope synthetic claim, the claims service and portal shall not add a runtime check of state or insurance line.

### REQ-008 Contract versioning and unchanged neighbours
Refs: GL-0009, CM-CLAIMS, CM-PORTAL, CM-POLICY, CM-BILLING, CM-FRAUD, CM-UW-RULES, P3, D10, D15, D16, D17, EV-01, EV-02, EV-03, EV-05
Acceptance criteria:
- When the claims contract is updated for this feature, the claims service shall bump contracts/claims-api.yaml from 0.1.0 to 0.2.0 with only the additive response fields in REQ-004.
- When the portal contract is updated for this feature, the portal shall bump contracts/portal-api.yaml from 0.1.0 to 0.2.0 and document the required `customer_id` input, `requested_cents` and `explanation` in the claim object, HTTP 404 `{"error": "claim_not_found"}` per REQ-006, and HTTP 503 per REQ-007.
- When this change is built, the policy service, billing service, fraud scoring, and underwriting rules shall keep their 0.1.0 contracts unchanged.

## Out of scope

- Claims in any state other than California or in any insurance line other than homeowners (D6).
- Changes to existing billing flows or contracts (D9).
- Any transition of a claim from manual review to a decided outcome, because the claims service has none today (P3).
