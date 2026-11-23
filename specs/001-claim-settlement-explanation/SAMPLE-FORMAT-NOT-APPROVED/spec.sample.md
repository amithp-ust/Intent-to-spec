# SAMPLE FORMAT ONLY. NOT APPROVED. NOT FOR BUILD.
# Written to show the shape of a spec. The clarity gate did not pass (latest genuine run 7 = 28/35).

# Spec: claim-settlement-explanation

## Intent

> I want customers to understand why their claim was settled the way it was.

## Requirements

### REQ-001 Claims service produces an explanation
Refs: GL-0002, GL-0008, GL-0009, GL-0005, CM-CLAIMS, standards/api.md, standards/data.md
Acceptance criteria:
- When a claim is newly adjudicated, the claims service shall return the Claim with a non-empty `explanation` string whose content is defined in REQ-002.
- When a claim is newly adjudicated, the claims service shall store the explanation with the claim record in the same operation that stores status and paid_cents.
- When get_claim, or an idempotent retry of adjudicate, returns a claim decided after this change, the claims service shall return an explanation identical, character for character, to the one adjudication returned.
- When a claim is adjudicated to manual_review, the claims service shall make zero payout requests and return paid_cents 0.
- When a claim is adjudicated, the claims service shall assign status, paid_cents and the payout request exactly as before this change (D23).

### REQ-002 Explanation content
Refs: GL-0002, GL-0003, GL-0005, GL-0006, CM-CLAIMS, standards/data.md, standards/security.md
Acceptance criteria:
- When the claim status is paid, partially_paid or denied, the claims service shall state the requested amount, the payout amount and the deductible or coverage limit applied, in USD from integer cents.
- When the claim status is partially_paid or denied, the claims service shall state each reason, the policy provision it rests on, and the California Department of Insurance review statement and contact (D16, D19).
- When the claim status is manual_review, the claims service shall state that the claim needs review and the requested amount only (D13).
- When the claims service returns any explanation, the explanation shall not contain the fraud score or any fraud indicator (D3).

### REQ-003 Portal displays the explanation
Refs: GL-0008, CM-PORTAL, standards/data.md
Acceptance criteria:
- When a customer opens a claim, the portal shall fetch status, amounts and explanation together and update its cached copy of all three in one operation (D11).
- If that fetch fails, then the portal shall report the error and shall not show cached and fresh claim information together.
- When a claim was decided before this change, the portal shall display "Explanation unavailable." (D6).

### REQ-004 Unchanged behaviour and channel scope
Refs: GL-0001, GL-0002, GL-0008, CM-CLAIMS, CM-PORTAL
Acceptance criteria:
- When a claim is submitted against a cancelled policy, the claims service shall reject it with the same error as before this change (409 in the intended contract), record no claim and return no explanation (D5).
- When a claim is decided, the system shall expose the explanation through the portal only and send no email, letter or other outbound message containing it (D10).

## Dependency impact

| Component | Direction | Verdict | Evidence |
|---|---|---|---|
| CM-POLICY | upstream | compatible | contracts/policy-api.yaml; read only |
| CM-FRAUD | upstream | compatible | score must not reach the customer (D3) |
| CM-BILLING | upstream | compatible | contracts/billing-api.yaml unchanged |
| CM-UW-RULES | second hop | no-impact | no contract touched |
| CM-PORTAL | downstream | impacted-handled | shows the explanation; REQ-003 |

## Regulatory scope

Regions in scope: US
Cited: REG-US-01, REG-US-02, RES-003, RES-004, RES-005, RES-006, RES-007, RES-008
Deferred regions: none

## Deferred decisions

- D20: notice for claims still in manual review beyond the decision period. Out of scope here; Compliance decides.

## Traceability

| Requirement | Glossary | Component |
|---|---|---|
| REQ-001 | GL-0002, GL-0008, GL-0009, GL-0005 | CM-CLAIMS |
| REQ-002 | GL-0003, GL-0005, GL-0006 | CM-CLAIMS |
| REQ-003 | GL-0008 | CM-PORTAL |
| REQ-004 | GL-0001, GL-0002, GL-0008 | CM-CLAIMS, CM-PORTAL |

## Gate

Scorecard: not included in this sample; the genuine result is 28/35, failed. See ../TEST-ONLY-NOT-FOR-BUILD.md.
