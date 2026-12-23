# Spec: Partial Claim Payment Reason

## Intent

> Customers should see in the customer portal why a claim was partly paid, using the reason recorded by the claims service.

## Requirements

### REQ-001 Record partial-payment explanation
Refs: GL-0002, GL-0003, GL-0005, GL-0006, GL-0008, GL-0009, GL-0010, GL-0012, GL-0013, GL-0015, CM-CLAIMS, STD-API-01, STD-API-03, STD-DATA-01, STD-DATA-02, STD-NAM-04
Acceptance criteria:
- When a claim decision pays less than the claimed amount, the claims service shall include a non-empty `claim_explanation` string in the claim response identifying whether the deductible, coverage limit, or both contributed to the partial payment.

### REQ-002 Display partial-payment explanation
Refs: GL-0002, GL-0008, GL-0009, GL-0010, GL-0011, GL-0012, GL-0015, CM-CLAIMS, CM-PORTAL, STD-API-01, STD-API-03, STD-DATA-01, STD-DATA-03, STD-DATA-04, STD-NAM-04, STD-SEC-02
Acceptance criteria:
- When a claim decision pays less than the claimed amount and the claims service provides `claim_explanation`, the customer portal shall return and display the same string to the policy owner without modifying or rephrasing it.
- When refreshing a claim, the customer portal shall copy `claim_explanation` alongside claim status and paid amount.

### REQ-003 Explain older claims without an available explanation
Refs: GL-0002, GL-0008, GL-0009, GL-0011, GL-0013, GL-0015, CM-CLAIMS, CM-PORTAL, STD-API-07, STD-DATA-01, STD-SEC-02
Acceptance criteria:
- When the claims service successfully returns an older claim without `claim_explanation`, the customer portal shall display exactly "Explanation not available for this claim." to the policy owner and shall not create or infer an explanation.
- When the claims service request fails, the customer portal shall propagate the dependency failure rather than display the unavailable-explanation message.

## Dependency impact

| Component | Direction | Verdict | Evidence |
|---|---|---|---|
| CM-CLAIMS | upstream to CM-PORTAL | impacted-handled | REQ-001 and REQ-002; `contracts/claims-api.yaml` and `src/claims/service.py` at `ebd51a09c42753b4ca79ee46fcb9fa61295823b3` currently expose no explanation or reason code |
| CM-PORTAL | downstream of CM-CLAIMS | impacted-handled | REQ-002 and REQ-003; `contracts/portal-api.yaml`, `src/portal/dashboard.py`, and `src/portal/schema.sql` at `e336c199fdf2a5ca91415b640ad8f90b51f2b803` currently return/cache status and paid amount but no explanation |
| CM-POLICY | shared upstream | no-impact | Existing claims code already reads deductible and coverage values; this change does not alter policy inputs or contract |
| CM-FRAUD | upstream of CM-CLAIMS | no-impact | Existing claims code continues to use fraud score for review status; this change concerns explanations for decided partial payments |
| CM-BILLING | shared upstream | no-impact | Existing claims code continues to create and validate payouts; this change does not alter payout creation |
| CM-UW-RULES | two-hop upstream via CM-POLICY | no-impact | This change does not alter underwriting or policy issuance inputs |

## Regulatory scope

Regions in scope: US
Cited: REG-US-01, REG-US-02

## Deferred decisions

- D-005: Exact customer-facing wording for deductible, coverage-limit, and combined partial-payment reasons is deferred to the Claims Business Owner. Do not invent wording; settle it before final message copy is implemented.

## Traceability

| Requirement | Glossary | Component |
|---|---|---|
| REQ-001 | GL-0002, GL-0003, GL-0005, GL-0006, GL-0008, GL-0009, GL-0010, GL-0012, GL-0013, GL-0015 | CM-CLAIMS |
| REQ-002 | GL-0002, GL-0008, GL-0009, GL-0010, GL-0011, GL-0012, GL-0015 | CM-CLAIMS, CM-PORTAL |
| REQ-003 | GL-0002, GL-0008, GL-0009, GL-0011, GL-0013, GL-0015 | CM-CLAIMS, CM-PORTAL |

## Gate

Scorecard: [scorecard.json](scorecard.json)
