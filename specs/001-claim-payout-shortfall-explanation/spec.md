# Spec: claim-payout-shortfall-explanation

## Intent

> I want the claim explanation in the customer portal to tell the person who made a claim why the payout is lower than the amount they claimed. Use synthetic data only.

## Requirements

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

## Dependency impact

| Component | Direction | Verdict | Evidence |
|---|---|---|---|
| CM-CLAIMS | touched | impacted-handled | D1, D2, D3, D4, P1, P3; REQ-001, REQ-002, REQ-003, REQ-004, REQ-008 |
| CM-PORTAL | touched, downstream of CM-CLAIMS | impacted-handled | D1, D5, P2, P3; REQ-005, REQ-006, REQ-007, REQ-008 |
| CM-POLICY | upstream of CM-CLAIMS and CM-PORTAL | compatible | D1 read only; contracts/policy-api.yaml get_policy unchanged; REQ-003, REQ-006 read deductible_cents, coverage_cents and customer_id |
| CM-BILLING | existing upstream neighbour of CM-CLAIMS and CM-PORTAL | no-impact | D1, D9, D16; no billing call for claim explanation and no changes to existing billing flows or contracts |
| CM-FRAUD | upstream of CM-CLAIMS | no-impact | D1; contracts/fraud-api.yaml unchanged; fraud score only selects manual review (REQ-001) |
| CM-UW-RULES | two hops upstream via CM-POLICY | no-impact | D1; contracts/underwriting-api.yaml unchanged |

## Regulatory scope

Regions in scope: US
Cited: REG-US-01, REG-US-02

Scope detail: California homeowners insurance claims only (D6, D10). Synthetic fixture selection enforces this demo boundary, not runtime classification. Keep portal-only denial notices as described by REG-US-02. No other state or insurance line is covered. No external research or compliance certification (OPT-RESEARCH declined).

## Deferred decisions

- None. All decisions (OPT-DISCOVERY, OPT-RESEARCH, D1–D18, P1–P3) are settled in `interview.md`.

## Out of scope

- Claims in any state other than California or in any insurance line other than homeowners (D6).
- Changes to existing billing flows or contracts (D9, D16).
- Any transition of a claim from manual review to a decided outcome, because the claims service has none today (P3).

## Traceability

| Requirement | Glossary | Component |
|---|---|---|
| REQ-001 | GL-0002, GL-0003, GL-0005, GL-0006, GL-0007, GL-0008, GL-0009, GL-0010, GL-0012, GL-0013, GL-0014 | CM-CLAIMS, CM-POLICY, CM-FRAUD |
| REQ-002 | GL-0009, GL-0010, GL-0013, GL-0014 | CM-CLAIMS |
| REQ-003 | GL-0003, GL-0006, GL-0009, GL-0012 | CM-CLAIMS, CM-POLICY |
| REQ-004 | GL-0002, GL-0009, GL-0010, GL-0012, GL-0013 | CM-CLAIMS |
| REQ-005 | GL-0002, GL-0008, GL-0009, GL-0010, GL-0013 | CM-PORTAL, CM-CLAIMS |
| REQ-006 | GL-0001, GL-0002, GL-0009, GL-0011 | CM-PORTAL, CM-POLICY |
| REQ-007 | GL-0009 | CM-PORTAL, CM-CLAIMS, CM-POLICY, CM-BILLING |
| REQ-008 | GL-0009 | CM-CLAIMS, CM-PORTAL, CM-POLICY, CM-BILLING, CM-FRAUD, CM-UW-RULES |

## Gate

Scorecard: [scorecard.json](scorecard.json)
