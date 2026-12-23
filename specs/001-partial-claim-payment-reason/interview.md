# Interview: partial-claim-payment-reason

## Intent

> Customers should see in the customer portal why a claim was partly paid, using the reason recorded by the claims service.

## Decisions

```yaml
decisions:
  - id: D-001
    parent: null
    question: May I inspect the mapped claims-service and customer-portal paths to confirm the existing contract and flow for claim explanations?
    status: settled
    answer: requested
    provenance: owner-stated
    evidence: []
    round: 1
  - id: D-002
    parent: D-001
    question: "Which representation should the portal show customers: the customer-facing claim explanation (GL-0009), the machine-readable reason code (GL-0013), or both?"
    status: settled
    answer: customer-facing claim explanation
    provenance: owner-stated
    evidence: []
    round: 2
  - id: D-003
    parent: D-002
    question: Should the portal display the customer-facing claim explanation exactly as returned by the claims service, or may it rephrase it?
    status: settled
    answer: Display the explanation exactly as returned by the claims service, without modifying or rephrasing it.
    provenance: owner-stated
    evidence: []
    round: 3
  - id: D-004
    parent: D-002
    question: What should the portal show for an older claim when the claims service has no explanation available?
    status: settled
    answer: Display exactly "Explanation not available for this claim." Do not create an explanation when none is available.
    provenance: owner-stated
    evidence: []
    round: 3
  - id: D-005
    parent: D-003
    question: What customer-facing explanation should the claims service record for partial payouts caused by a deductible, coverage limit, or both? If the wording is not decided, who should define it?
    status: deferred
    answer: Both deductible and coverage limit may contribute; exact customer-facing wording has not been provided.
    provenance: owner-stated
    evidence: []
    round: 4
    reason: The Claims Business Owner must define the exact customer-facing wording.
  - id: D-006
    parent: D-001
    question: The context assigns CM-CLAIMS to Claims platform but has no glossary entry for Claims Business Owner. Does that role mean Claims platform, or should the domain architect add it as a distinct term?
    status: settled
    answer: Claims Business Owner is a distinct business role, separate from the Claims platform owner team.
    provenance: owner-stated
    evidence: []
    round: 5
  - id: D-007
    parent: D-001
    question: "For a testable contract, proposed default: add a claim_explanation string to the claims and portal claim objects, require it for new partial decisions, and copy it to the portal with status and amounts. Do you approve this technical default?"
    status: settled
    answer: Approved; add a claim_explanation string to claims and portal claim objects, require it for new partial decisions, and copy it to the portal with status and amounts.
    provenance: owner-confirmed-proposal
    evidence: []
    round: 5
```

## Dependency impact

| Component | Direction | Verdict | Evidence |
|---|---|---|---|
| CM-CLAIMS | upstream to CM-PORTAL | impacted-handled | REQ-001 and REQ-002; `contracts/claims-api.yaml` and `src/claims/service.py` at `ebd51a09c42753b4ca79ee46fcb9fa61295823b3` currently expose no explanation or reason code |
| CM-PORTAL | downstream of CM-CLAIMS | impacted-handled | REQ-002 and REQ-003; `contracts/portal-api.yaml`, `src/portal/dashboard.py`, and `src/portal/schema.sql` at `e336c199fdf2a5ca91415b640ad8f90b51f2b803` currently return/cache status and paid amount but no explanation |
| CM-POLICY | shared upstream | no-impact | Existing claims code already reads deductible and coverage values; REQ-001 does not change policy inputs or contract |
| CM-FRAUD | upstream of CM-CLAIMS | no-impact | Existing claims code continues to use fraud score for review status; REQ-001 concerns the explanation for decided partial payments |
| CM-BILLING | shared upstream | no-impact | Existing claims code continues to create and validate payouts; REQ-001 does not change payout creation |
| CM-UW-RULES | two-hop upstream via CM-POLICY | no-impact | REQ-001 does not change underwriting or policy issuance inputs |

## Regulatory scope

Regions in scope: US
Cited: REG-US-01, REG-US-02
Data classes: pii, financial
Standards: `context/standards/api.md`, `context/standards/data.md`, `context/standards/security.md`, `context/standards/naming.md`

## Glossary resolution

| Term | Resolution |
|---|---|
| Policy, claim, partial payment/payout, claim status, claimed amount, claim decision | GL-0001, GL-0002, GL-0005, GL-0008, GL-0010, GL-0012 |
| Claim explanation, reason code, older claim without an explanation | GL-0009, GL-0013 |
| Policy owner, customer | GL-0011 |
| Deductible, coverage limit | GL-0006, GL-0003 |
| Fraud score | GL-0007 |
| Customer portal, claims service | CM-PORTAL, CM-CLAIMS |
| Claims Business Owner | GL-0015 |

## Applicable standards

| Standard source | Constraint relevant to these requirements |
|---|---|
| `context/standards/api.md` | OpenAPI contract and response shape (STD-API-01, STD-API-03, STD-API-05, STD-API-07, STD-API-09). |
| `context/standards/data.md` | Component authority and replicated-data freshness/reconciliation (STD-DATA-01, STD-DATA-02, STD-DATA-03, STD-DATA-04). |
| `context/standards/security.md` | Per-customer authorization (STD-SEC-02). |
| `context/standards/naming.md` | Stable glossary IDs, snake_case fields, and traceable requirement IDs (STD-NAM-02, STD-NAM-04, STD-NAM-07). |

## Context follow-up

- The Claims Business Owner term and numbered standard IDs were added by [amithp-ust/shield-context#14](https://github.com/amithp-ust/shield-context/pull/14), merged at context commit `023ff56d5f4102de9f5bd5db710a7d8e9e8b07db`.

## Draft requirements

### REQ-001 Record partial-payment explanation
Refs: GL-0002, GL-0003, GL-0005, GL-0006, GL-0008, GL-0009, GL-0010, GL-0012, GL-0013, GL-0015, CM-CLAIMS, CM-PORTAL, STD-API-01, STD-API-03, STD-DATA-01, STD-NAM-04
Acceptance criteria:
- When a claim decision pays less than the claimed amount, the claims service response shall include a non-empty `claim_explanation` string identifying whether the deductible, coverage limit, or both contributed to the partial payment.

### REQ-002 Display partial-payment explanation
Refs: GL-0002, GL-0008, GL-0009, GL-0010, GL-0011, GL-0012, GL-0015, CM-CLAIMS, CM-PORTAL, STD-API-01, STD-API-03, STD-DATA-01, STD-DATA-03, STD-DATA-04, STD-NAM-04, STD-SEC-02
Acceptance criteria:
- When a claim decision pays less than the claimed amount and the claims service provides `claim_explanation`, the customer portal shall return and display the same string to the policy owner, without modifying or rephrasing it, and shall copy it alongside claim status and paid amount when refreshing the claim.

### REQ-003 Explain older claims without an available explanation
Refs: GL-0002, GL-0008, GL-0009, GL-0011, GL-0013, GL-0015, CM-CLAIMS, CM-PORTAL, STD-API-07, STD-DATA-01, STD-SEC-02
Acceptance criteria:
- When the claims service successfully returns an older claim without `claim_explanation`, the customer portal shall display exactly "Explanation not available for this claim." to the policy owner and shall not create or infer an explanation.
- When the claims service request fails, the customer portal shall propagate the dependency failure rather than display the unavailable-explanation message.
