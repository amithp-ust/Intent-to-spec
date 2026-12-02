# Spec: claim-settlement-explanation

## Intent

> I want the claim explanation in the customer portal to tell the person who made a claim why the payout is lower than the amount they claimed. Use synthetic data only.

## Scope and formatting

These requirements apply only to synthetic California homeowners insurance claims (D-003, D-019). In the exact message templates, `{claimed}` and `{paid}` are the claim's requested and paid amounts; `{deductible}` and `{coverage}` are the deductible and coverage in force at the claim decision. Render each from integer cents as US dollars with two decimals (D-006, D-009). Payout classifications use the claimed amount minus the decision-time deductible as the remainder and apply only after excluding manual review; the explanation for pre-release decisions follows `REQ-006` or `REQ-010`.

Out of scope (owner-stated):
- Any channel other than the portal: emails, notifications (D-010).
- What the explanation shows after a reviewer decides a manual-review claim; the claims service has no operation to leave manual review (D-011).
- All states other than California and all insurance lines other than homeowners (D-003).

## Requirements

### REQ-001 Explain a deductible reduction
Refs: GL-0005, GL-0006, GL-0009, GL-0010, GL-0011, GL-0013, CM-CLAIMS, CM-PORTAL
Acceptance criteria:
- When a claim has decision-time values, a positive deductible and a remainder greater than zero and at or below coverage, the claims service shall use the reason code `deductible`, and the portal shall show: "Your claim was paid less than the amount you claimed because a deductible of {deductible} applied. Claimed: {claimed}. Deductible: {deductible}. Paid: {paid}."
- When the claim is decided with the claimed amount one cent above a positive deductible and coverage of at least one cent, the claims service shall record a one-cent payout and `deductible`, and the portal shall show the deductible-only message with `$0.01` paid.
- When a claim is decided with a positive deductible and the remainder equals the coverage limit, the claims service shall use `deductible`, and the portal shall show the deductible-only message.

### REQ-002 Explain a coverage-limit reduction
Refs: GL-0003, GL-0005, GL-0009, GL-0010, GL-0011, GL-0013, CM-CLAIMS, CM-PORTAL
Acceptance criteria:
- When a claim has decision-time values, a zero deductible and a claimed amount strictly above coverage, the claims service shall use `coverage_limit` with a payout equal to coverage, and the portal shall show: "Your claim was paid less than the amount you claimed because it exceeds your coverage limit of {coverage}. Claimed: {claimed}. Coverage limit: {coverage}. Paid: {paid}."
- When the deductible is zero and the claimed amount equals coverage at the decision, the claims service shall record full payment without a reason code, and the portal shall show no explanation.

### REQ-003 Explain both reductions together
Refs: GL-0003, GL-0005, GL-0006, GL-0009, GL-0010, GL-0011, GL-0013, CM-CLAIMS, CM-PORTAL
Acceptance criteria:
- When a claim has decision-time values, a positive deductible and a remainder strictly above coverage, the claims service shall use `deductible_and_coverage_limit` with a payout equal to coverage, and the portal shall show: "Your claim was paid less than the amount you claimed because a deductible of {deductible} applied and the remaining amount exceeds your coverage limit of {coverage}. Claimed: {claimed}. Deductible: {deductible}. Coverage limit: {coverage}. Paid: {paid}."
- When a positive deductible leaves a remainder equal to coverage, the claims service shall use `deductible` rather than `deductible_and_coverage_limit`, and the portal shall show the deductible-only message.

### REQ-004 Explain a zero payout
Refs: GL-0006, GL-0008, GL-0009, GL-0010, GL-0011, GL-0013, CM-CLAIMS, CM-PORTAL, REG-US-02
Acceptance criteria:
- When a claim is decided and the claimed amount is below the decision-time deductible, the claims service shall set the status to `denied`, record zero paid cents, and use `deductible_exceeds_claim` (D-001, D-012, D-013).
- When a claim is decided and the claimed amount equals the decision-time deductible, the claims service shall set the status to `denied`, record zero paid cents, and use `deductible_exceeds_claim` (D-015).
- When the authorized owner opens a claim with `deductible_exceeds_claim`, the portal shall show the claimed amount, `$0.00` paid, status `denied` and the portal-only denial message: "No payment is due because the amount you claimed does not exceed your deductible of {deductible}."

### REQ-005 Manual review is not a reduction
Refs: GL-0007, GL-0008, GL-0009, GL-0011, GL-0014, CM-CLAIMS, CM-PORTAL
Acceptance criteria:
- When a new claim has a fraud score of 80 or more, including exactly 80, the claims service shall put the claim in manual review without making a payout decision.
- When the authorized owner opens a claim in manual review, regardless of age or amounts, the portal shall show only "Your claim is under review. No decision on the payout has been made yet.", with no paid amount or reduction explanation, and shall omit the reason-code field from the response.

### REQ-006 No explanation when paid in full
Refs: GL-0005, GL-0009, GL-0010, GL-0011, CM-PORTAL
Acceptance criteria:
- When the authorized owner opens a claim decided with a payout equal to the claimed amount, before or after release, the portal shall show no explanation, including no older-claim fallback, and shall omit the reason-code field from the response.

### REQ-007 Policy owner only
Refs: GL-0001, GL-0002, GL-0011, CM-PORTAL, CM-POLICY
Acceptance criteria:
- When the caller supplies a synthetic customer id matching the policy owner for an existing claim, the portal shall return the applicable result defined in REQ-001 through REQ-006 or REQ-010 (D-002).
- When Claims confirms that the claim is missing, the portal shall return HTTP 404 with the body `{"error": "claim_not_found"}` and no claim, policy or explanation data (D-014, D-021, D-024).
- When the caller's customer id is missing or does not match the policy owner, the portal shall return HTTP 404 with the identical body `{"error": "claim_not_found"}` and no claim, policy or explanation data (D-002, D-021, D-024).
- When a successful policy lookup returns a policy with no customer id on record, the portal shall return HTTP 404 with the identical body `{"error": "claim_not_found"}` and no claim, policy or explanation data (D-014, D-021, D-024).

### REQ-008 Explanation stays current
Refs: GL-0008, GL-0009, GL-0012, GL-0013, CM-CLAIMS, CM-PORTAL
Acceptance criteria:
- When the claims service makes a claim decision, the claims service shall store the explanation values and any applicable reason code with that decision.
- When `dashboard` opens a claim for its authorized policy owner, the portal shall reconcile `claim_status` by replacing the claim ID, policy ID, status, claimed and paid amounts, explanation text and any reason code together in one cache update from one current `get_claim` response. The portal shall clear prior copied values absent from the source rather than combining old and new values.
- When the claims service is unavailable or returns an error other than a confirmed missing claim, the portal shall return HTTP 503 with the exact message "The claim explanation is not available right now." and shall not show a substitute zero amount or an old breakdown (D-018, D-021, D-024).
- When the policy lookup fails or is unavailable, the portal shall return HTTP 503 distinct from not found with the exact message "The claim explanation is not available right now." and shall not show a substitute zero amount or an old breakdown (D-021, D-024).
- When an optional response field has no value, the portal shall omit the field rather than return null (D-022).
- When the portal obtains the claim explanation, the portal shall not call Billing for that explanation (D-022).
- When the dashboard obtains the existing premium schedule, the portal shall retain its existing Billing call unchanged (D-022).

### REQ-009 Decision-time values
Refs: GL-0003, GL-0006, GL-0009, GL-0012, CM-CLAIMS
Acceptance criteria:
- When the claims service makes a claim decision, the claims service shall store the deductible and coverage in force at that time with the claim decision.
- When the policy's deductible or coverage later changes, the claims service shall keep the explanation of an already decided claim unchanged.

### REQ-010 Older claims
Refs: GL-0008, GL-0009, GL-0012, GL-0013, CM-CLAIMS, CM-PORTAL
Acceptance criteria:
- When the authorized owner opens an already decided claim that was not paid in full and lacks either stored decision-time value or both, the portal shall return `breakdown_unavailable` and show the stored status and paid amount with "A detailed breakdown is unavailable for this claim.", without rebuilding reasons from current policy values (D-009, D-016, D-020).

### REQ-011 Keep California homeowners scope in synthetic fixtures
Refs: GL-0001, GL-0002, CM-POLICY, CM-CLAIMS, CM-PORTAL, REG-US-01, REG-US-02
Acceptance criteria:
- When a fixture or test claim is used for this change, the synthetic test setup shall supply only California homeowners claims.
- When the portal or claims service handles a fixture claim in this change, the portal and claims service shall rely on that fixture scope without a runtime state or insurance-line check or a Policy service change.

### REQ-012 Version claims and portal contracts
Refs: GL-0002, GL-0009, CM-CLAIMS, CM-PORTAL
Acceptance criteria:
- When the claims service contract is updated for this change, the claims service shall increment its OpenAPI contract version in `shield-claims-service/contracts/claims-api.yaml` from `0.1.0` to `0.2.0` (D-023, D-025).
- When the customer portal contract is updated for this change, the customer portal shall increment its OpenAPI contract version in `shield-customer-portal/contracts/portal-api.yaml` from `0.1.0` to `0.2.0` (D-023, D-025).

## Dependency impact

| Component | Direction | Verdict | Evidence |
|---|---|---|---|
| CM-CLAIMS | upstream | impacted-handled | Adds the explanation to the Claim returned by adjudicate and get_claim, and to contracts/claims-api.yaml (service.py, claims-api.yaml) |
| CM-PORTAL | downstream | impacted-handled | Only consumer of get_claim found; adds ownership check, explanation, and a claim_status cache copy that existing rows lack and must be handled (dashboard.py, schema.sql, portal-api.yaml; grep across all six repos) |
| CM-POLICY | upstream | compatible | Read only; get_policy already supplies customer_id, coverage_cents and deductible_cents (policy-api.yaml) |
| CM-BILLING | upstream | no-impact | No change; payout amounts unchanged (billing-api.yaml) |
| CM-FRAUD | upstream | no-impact | No change; the score threshold of 80 is reused (service.py) |
| CM-UW-RULES | upstream | no-impact | No change; no reference to claims or explanations found (grep across all six repos) |

## Regulatory scope

Regions in scope: US
Cited: REG-US-01, REG-US-02

California homeowners insurance claims only, confirmed by the owner (D-003) against the verified entries in the context register. Uses the portal-only denial notices described by REG-US-02. No other regulatory applicability or compliance certification is claimed.

## Deferred decisions

None. All interview decisions (`D-001` through `D-026`, with `D-008` superseded by `D-003`) are settled.

## Traceability

| Requirement | Glossary | Component |
|---|---|---|
| REQ-001 | GL-0005, GL-0006, GL-0009, GL-0010, GL-0011, GL-0013 | CM-CLAIMS, CM-PORTAL |
| REQ-002 | GL-0003, GL-0005, GL-0009, GL-0010, GL-0011, GL-0013 | CM-CLAIMS, CM-PORTAL |
| REQ-003 | GL-0003, GL-0005, GL-0006, GL-0009, GL-0010, GL-0011, GL-0013 | CM-CLAIMS, CM-PORTAL |
| REQ-004 | GL-0006, GL-0008, GL-0009, GL-0010, GL-0011, GL-0013 | CM-CLAIMS, CM-PORTAL |
| REQ-005 | GL-0007, GL-0008, GL-0009, GL-0011, GL-0014 | CM-CLAIMS, CM-PORTAL |
| REQ-006 | GL-0005, GL-0009, GL-0010, GL-0011 | CM-PORTAL |
| REQ-007 | GL-0001, GL-0002, GL-0011 | CM-PORTAL, CM-POLICY |
| REQ-008 | GL-0008, GL-0009, GL-0012, GL-0013 | CM-CLAIMS, CM-PORTAL |
| REQ-009 | GL-0003, GL-0006, GL-0009, GL-0012 | CM-CLAIMS |
| REQ-010 | GL-0008, GL-0009, GL-0012, GL-0013 | CM-CLAIMS, CM-PORTAL |
| REQ-011 | GL-0001, GL-0002 | CM-POLICY, CM-CLAIMS, CM-PORTAL |
| REQ-012 | GL-0002, GL-0009 | CM-CLAIMS, CM-PORTAL |

## Gate

Scorecard: [scorecard.json](scorecard.json)
