# Interview: claim-settlement-explanation

## Intent

> I want customers to understand why their claim was settled the way it was.

## Decisions

```yaml
decisions:
  - id: D1
    parent: null
    question: "Which component(s) should explain why a claim was settled?"
    status: settled
    answer: "Both: the claims service (CM-CLAIMS) provides the explanation and the customer portal (CM-PORTAL) shows it."
    provenance: owner-stated
    evidence: []
    round: 1
  - id: OPT-DISCOVERY
    parent: D1
    question: "Please check dependencies to determine whether other repos are affected."
    status: settled
    answer: requested
    provenance: owner-stated
    evidence: []
    round: 1
  - id: D2
    parent: null
    question: "What does 'settled' mean?"
    status: settled
    answer: "The claim's outcome: paid, partially paid, denied, or awaiting manual review. Manual review is not a final settlement."
    provenance: owner-stated
    evidence: []
    round: 1
  - id: D3
    parent: D2
    question: "What must the customer see, and what must not be shown?"
    status: settled
    answer: "Show requested amount, payout amount, and how the deductible or coverage limit affected the outcome. For manual review, say the claim needs review. Do not show the fraud score or detailed fraud indicators."
    provenance: owner-stated
    evidence: []
    round: 1
  - id: OPT-RESEARCH
    parent: D1
    question: "Please research relevant US requirements and cite your sources. Don't claim compliance approval; defer any unverified applicability to Compliance."
    status: settled
    answer: requested
    provenance: owner-stated
    evidence: []
    round: 2
  - id: D5
    parent: D2
    question: "A claim on an inactive policy is rejected with an error and no claim is recorded today. Should the customer get an explanation for that case?"
    status: settled
    answer: "No. Keep inactive-policy rejection unchanged for this test."
    provenance: owner-stated
    evidence: []
    round: 2
  - id: D6
    parent: D2
    question: "Do claims already adjudicated before this change need an explanation, or only new claims?"
    status: settled
    answer: "Only newly decided claims need explanations. For older claims without one, show 'Explanation unavailable.'"
    provenance: owner-stated
    evidence: []
    round: 2
  - id: D7
    parent: OPT-RESEARCH
    question: "Is RES-001 and RES-002 the right material, read correctly, and who signs it off?"
    status: settled
    answer: "Owner reports that their domain expert confirmed the interpretation of RES-001 and RES-002. This confirms the reading only; it does not establish Shield's legal compliance or the applicability of the NAIC models (see D8). Confirmer recorded by role only: domain expert (no name provided)."
    provenance: researched-and-confirmed
    evidence: [RES-001, RES-002]
    round: 3
  - id: D8
    parent: OPT-RESEARCH
    question: "Which states' rules apply to Shield, whether the NAIC models apply to Shield products, and whether GLBA (REG-US-01) imposes anything on this change."
    status: deferred
    answer: "Owner states (issue shield-context#4 comment, 2026-11-23): state is California, homeowners insurance; NAIC models do not apply; GLBA imposes nothing on this change. These are the owner's statements, not a Compliance determination."
    provenance: owner-stated
    evidence: [RES-001, RES-002]
    reason: "Applicability remained unverified in the register when this was recorded (snapshot f51405fd); no compliance approval is claimed. Superseded in part by D22: the approver confirmed applicability of REG-US-01 and REG-US-02 and both are verified in the merged register (snapshot 7a0d6dea). Original answer retained as history."
    round: 6
  - id: D9
    parent: D3
    question: "How is the explanation worded?"
    status: settled
    answer: "Fixed, plain-language templates including the relevant amounts and, where applicable, the deductible and coverage limit. For manual review, say the claim needs review without showing the fraud score."
    provenance: owner-stated
    evidence: []
    round: 4
  - id: D10
    parent: D1
    question: "Through which channels is the explanation delivered?"
    status: settled
    answer: "Portal only for now. Email and letters are out of current scope."
    provenance: owner-stated
    evidence: []
    round: 4
  - id: D11
    parent: D10
    question: "Must the portal explanation stay current with the claims service, given the portal keeps a local copy of claim status? Proposed default: the portal shows the explanation returned by the claims service on each dashboard load and stores it with the claim status copy, so status, amounts and explanation never disagree."
    status: settled
    answer: "Accepted, with detail: when a claim is opened, fetch status, amounts and explanation together and update the portal's cached copy together. If the fetch fails, report the error rather than mixing old and new information."
    provenance: owner-confirmed-proposal
    evidence: []
    round: 4
  - id: D13
    parent: D9
    question: "Should the manual-review explanation show the requested amount?"
    status: settled
    answer: "Yes, show the requested amount for manual-review claims, without showing the fraud score."
    provenance: owner-stated
    evidence: []
    round: 5
  - id: D14
    parent: D8
    question: "Is California homeowners insurance the regulatory scope for this implementation?"
    status: settled
    answer: "Yes, California homeowners insurance is the regulatory scope for this implementation, and the owner asked for research of applicable California claims and privacy rules from primary sources."
    provenance: owner-stated
    evidence: []
    round: 7
  - id: D15
    parent: D14
    question: "Are RES-003, RES-004 and RES-005 the right California sources, read correctly, and who signs them off?"
    status: settled
    answer: "Owner reviewed the cited sources for this test. Owner corrected RES-003: the 30-day notices under 2695.7(c)(1) apply when more time is needed beyond the applicable decision period, not automatically to every manual-review claim. Compliance is the role responsible for legal applicability and sign-off; Compliance has not itself recorded a decision."
    provenance: researched-and-confirmed
    evidence: [RES-003, RES-004, RES-005]
    round: 8
  - id: D16
    parent: D15
    question: "Which of the 2695.7(b)(1)/(b)(3) denial elements must the denied and partially paid explanations carry?"
    status: settled
    answer: "For a full or partial denial, include the applicable reasons, policy provisions and CDI review information."
    provenance: owner-stated
    evidence: [RES-003]
    round: 8
  - id: D19
    parent: D16
    question: "What exact CDI review statement, address and telephone number of the reviewing unit must appear in denial explanations, and who supplies and maintains them?"
    status: settled
    answer: "Statement: \"If you believe your claim was wrongly denied, you may request a review by the California Department of Insurance.\" Contact: California Department of Insurance, Consumer Services Division, 300 South Spring Street, Los Angeles, CA 90013. Phone: 800-927-4357. Claims platform maintains these contact details."
    provenance: owner-stated
    evidence: [RES-003]
    round: 9
  - id: D17
    parent: D15
    question: "Must the manual-review explanation carry the 2695.7(c)(1) more-time notice?"
    status: settled
    answer: "No automatic requirement: the 30-day notices apply when more time is needed beyond the applicable decision period, not to every manual-review claim. The manual-review explanation stays as in D3, D9, D13."
    provenance: owner-stated
    evidence: [RES-003]
    round: 8
  - id: D20
    parent: D17
    question: "How are claims that stay in manual review beyond the decision period notified (content, timing, every 30 days)?"
    status: deferred
    answer: ""
    provenance: ""
    evidence: [RES-003]
    reason: "Outside this change's scope as stated by the owner; no behaviour is specified here. Compliance decides whether and how the beyond-period notice applies; the claims service has no decision-period tracking today."
    round: 8
  - id: D18
    parent: D15
    question: "Does a portal display count as the written notice for denials, or is a separate written notice a later deliverable?"
    status: settled
    answer: "Keep portal-only behavior for now (see D10). Whether a portal display meets the writing requirement in 2695.7(b)(1) is not decided here and is deferred to Compliance (D12). [Revised by D22, 2026-11-23: the register approver approved portal-only denial notices as sufficient for this scope; the original wording is retained as history.]"
    provenance: owner-stated
    evidence: [RES-003]
    round: 8
  - id: D12
    parent: D8
    question: "Wording of templates and whether they satisfy any state requirement for written denials."
    status: deferred
    answer: "Owner states the fixed templates are sufficient (issue shield-context#4 comment). Not a Compliance determination."
    provenance: owner-stated
    evidence: [RES-001, RES-002]
    reason: "Template wording is not reviewed by Compliance; legal sufficiency is not claimed. Owner: Compliance. Superseded in part by D22 (approver decision of 2026-11-23 that portal-only denial notices are sufficient for this scope); original answer retained as history."
    round: 6
  - id: D21
    parent: OPT-RESEARCH
    question: "Are the corrected RES-006, RES-007 and RES-008 summaries (GLBA; California Financial Information Privacy Act definitions, consent rule and exceptions) an accurate summary of the sources cited?"
    status: settled
    answer: "The authorized owner approved the corrected RES-006, RES-007 and RES-008 summaries as written in research.md, as a confirmation of the source reading only. It is not a new legal determination and not a compliance certification. The record does not assert that the owner personally reviewed source text they did not see. Unread-source limits stay: 15 USC 6802(e) after paragraph (6); Fin. Code 4052(e) onward, 4053, 4053.5, 4054, 4054.6; Ins. Code 791 beyond 791.13; official leginfo text (mirrors used)."
    provenance: researched-and-confirmed
    evidence: [RES-006, RES-007, RES-008]
    round: 10
  - id: D22
    parent: D8
    question: "Do REG-US-01 and REG-US-02 apply to this change, and are portal-only denial notices sufficient for this scope?"
    status: settled
    answer: "The register approver, stating they hold sign-off authority for the register, confirmed on 2026-11-23 that REG-US-01 and REG-US-02 are applicable and approved portal-only denial notices as sufficient for this scope, based on confidential evidence that is not recorded here. This is the approver's decision, not an independent legal determination and not a compliance certification. The register entries were set to verified in shield-context#6 (merged, snapshot 7a0d6dea). It supersedes in part the deferrals in D8, D12 and D18 for this feature's scope; their original answers are retained as history. The earlier owner statement that GLBA imposes nothing on this change (D8) is not carried forward as a current conclusion. D20 is unaffected and remains deferred."
    provenance: owner-stated
    evidence: [RES-003, RES-006, RES-007, RES-008]
    round: 10
  - id: D23
    parent: D2
    question: "How are the claim statuses paid, partially_paid and denied assigned for this feature?"
    status: settled
    answer: "Existing adjudication behaviour is preserved and not changed: a positive payout equal to the requested amount is paid; a positive payout below the requested amount is partially_paid; a zero payout is denied. A coverage limit can also cause partially_paid even when the deductible is zero. Whether the status definitions themselves should change is a separate, broader review and is out of scope here."
    provenance: owner-stated
    evidence: []
    round: 10
```

## Dependency impact

Findings (looked-up, `OPT-DISCOVERY`): CM-CLAIMS `adjudicate` (src/claims/service.py) decides `manual_review` when the fraud score is 80 or more, otherwise payable = min(max(0, requested - deductible), coverage). Payable of 0 gives `denied`; paid below requested gives `partially_paid`. The claim record holds only status and amounts, so no reason is stored or returned today. CM-PORTAL keeps a local copy of status and `paid_cents` (`src/portal/schema.sql`) and already reads `coverage_cents` and `deductible_cents` from CM-POLICY.

| Component | Direction | Verdict | Evidence |
|---|---|---|---|
| CM-POLICY | upstream of CM-CLAIMS and CM-PORTAL | compatible | contracts/policy-api.yaml: `get_policy` already returns coverage_cents, deductible_cents; read only |
| CM-FRAUD | upstream of CM-CLAIMS | compatible | contracts/fraud-api.yaml unchanged; score must not reach the customer (D3) |
| CM-BILLING | upstream of CM-CLAIMS and CM-PORTAL | compatible | contracts/billing-api.yaml `create_payout` and `premium_schedule` unchanged |
| CM-UW-RULES | second hop, upstream of CM-POLICY | no-impact | no contract touched; policy-api.yaml unchanged |
| CM-PORTAL | downstream of CM-CLAIMS | impacted-handled | displays the explanation; requirement IDs pending |

Context gap for the domain architect: CM-PORTAL keeps a replicated `claim_status` table that is not named in the component map, and the data standard requires freshness and reconciliation rules for copies. The explanation must be added to that copy or read live, which is a design choice to settle later.

## Glossary resolution

| Term used | Resolution |
|---|---|
| Claim | GL-0002 |
| Claim status (paid, partially paid, denied, manual review) | GL-0008 |
| Coverage / coverage limit | GL-0003 |
| Deductible | GL-0006 |
| Payout / payout amount | GL-0005 |
| Fraud score | GL-0007 (excluded from customer view) |
| Policy | GL-0001 |
| Claim explanation | GL-0009 (merged in shield-context#5, snapshot f51405fd) |
| Settled / outcome | owner-defined as paid, partially paid, denied or awaiting manual review; maps to GL-0008 values |

Findings that need other owners (see `context-change-proposals.md`):
- Glossary: "Claim explanation" added as GL-0009 and the portal `claim_status` cache noted in the component map; both merged in shield-context#5 and approved by the owner.
- Regulation register: REG-US-01 and REG-US-02 are `verified` in the merged register (shield-context#6, snapshot 7a0d6dea) on the register approver's decision (D22). This is not a compliance certification.

## Regulatory scope

Regions in scope: US
Jurisdiction and line of business: California homeowners insurance (owner-stated, D14).
Cited: REG-US-01 and REG-US-02 (verified in the merged register, snapshot 7a0d6dea, on the approver's decision D22; not a compliance certification), RES-003, RES-004, RES-005 (California insurance research; reading confirmed, D15), RES-006, RES-007, RES-008 (GLBA and California Financial Information Privacy Act; reading confirmed, D21). RES-001 and RES-002 (NAIC models) are context only; the owner stated they do not apply (D8). Portal-only denial notices are approved as sufficient for this scope (D22). Beyond-period review notices (D20) are deferred and not specified here. Unread sources are listed in D21.

## Draft requirements

### REQ-001 Claims service produces an explanation
Refs: GL-0002, GL-0008, GL-0009, GL-0005, CM-CLAIMS, standards/api.md, standards/data.md
Acceptance criteria:
- When a claim is newly adjudicated, the claims service shall return the Claim with a non-empty `explanation` string whose required content is defined in REQ-002 (D2, D9).
- When a claim is newly adjudicated, the claims service shall store the explanation with the claim record in the same operation that stores status and paid_cents, so a failure to store any of the three stores none (D2).
- When get_claim, or an idempotent retry of adjudicate with the same claim_id, policy_id and requested_cents, returns a claim decided after this change, the claims service shall return an explanation string identical, character for character, to the one adjudication returned (D2).
- When a claim is adjudicated to manual_review, the claims service shall make zero payout requests and shall return paid_cents 0 (D3).
- When a claim is adjudicated, the claims service shall assign status, paid_cents and the payout request exactly as before this change, so the explanation never changes an outcome (D2).

Examples (synthetic; amounts in USD cents; the fraud score is below 80 unless stated; the "must contain" facts are the test oracle, not final template wording):

| # | Policy (deductible / coverage) | requested_cents | Outcome | Must contain | Must not contain |
|---|---|---:|---|---|---|
| E1 | 0 / 1000000 | 200000 | paid, paid_cents 200000 | requested $2,000.00, payout $2,000.00, deductible $0.00 | fraud score, CDI statement |
| E2 | 50000 / 1000000 | 300000 | partially_paid, paid_cents 250000 | requested $3,000.00, payout $2,500.00, deductible $500.00 as the reason, CDI statement | fraud score, "coverage limit" |
| E3 | 50000 / 1000000 | 1200000 | partially_paid, paid_cents 1000000 | requested $12,000.00, payout $10,000.00, deductible $500.00 and coverage limit $10,000.00 as reasons, CDI statement | fraud score |
| E4 | 50000 / 1000000 | 40000 | denied, paid_cents 0 | requested $400.00, deductible $500.00 left nothing payable, CDI statement | fraud score |
| E5 | any, fraud score 85 | 300000 | manual_review, paid_cents 0, zero payout requests | requested $3,000.00, statement that the claim needs review | fraud score, the number 85, "fraud", payout amount, CDI statement |
| E6 | any, a second adjudicate or get_claim of E2 | 300000 | same as E2 | explanation text identical to the E2 text | |
| E7 | 0 / 1000000 | 1200000 | partially_paid, paid_cents 1000000 (coverage limit with zero deductible, D23) | requested $12,000.00, payout $10,000.00, coverage limit $10,000.00 as the reason, CDI statement | fraud score, a deductible reason |

Status semantics (D23, unchanged adjudication): positive payout equal to requested is paid; positive payout below requested is partially_paid; zero payout is denied. A broader review of the status definitions is flagged separately and is out of scope.

### REQ-002 Explanation content
Refs: GL-0002, GL-0003, GL-0005, GL-0006, CM-CLAIMS, standards/data.md, standards/security.md
Acceptance criteria:
- When the claim status is paid, the claims service shall return an explanation that states the requested amount, the payout amount and the deductible applied, each in USD formatted from integer cents (D3, D9).
- When the claim status is partially_paid, the claims service shall return an explanation that states the requested amount, the payout amount, the deductible applied, and "coverage limit applied" only if the coverage limit reduced the payout (D3, D9).
- When the claim status is denied, the claims service shall return an explanation that states the requested amount and that the deductible left nothing payable (D3, D9).
- When the claim status is partially_paid or denied, the claims service shall return an explanation that also states each reason for the reduction or denial and names the policy provision it rests on (deductible, coverage limit), with the amount of each applied (D16).
- When the claim status is partially_paid or denied, the claims service shall return an explanation that ends with the statement "If you believe your claim was wrongly denied, you may request a review by the California Department of Insurance." followed by "California Department of Insurance, Consumer Services Division, 300 South Spring Street, Los Angeles, CA 90013. Phone: 800-927-4357", read from content maintained by the Claims platform (D16, D19).
- When the claim status is paid or manual_review, the claims service shall return an explanation without the CDI review statement (D16).
- When the claim status is manual_review, the claims service shall return an explanation that states the claim needs review and contains no amount other than the requested amount (D3, D9, D13).
- When the claims service returns any explanation, the explanation shall not contain the fraud score or any fraud indicator (D3).

### REQ-003 Portal displays the explanation
Refs: GL-0008, CM-PORTAL, standards/data.md
Acceptance criteria:
- When a customer opens a claim in the portal, the portal shall display the claim explanation supplied by the claims service (D1, D10).
- When a claim has no explanation because it was decided before this change, the portal shall display "Explanation unavailable." (D6).
- When the portal displays a claim, the portal shall not show the fraud score and shall not compose explanation text of its own (D3, D9).
- When a customer opens a claim, the portal shall fetch status, amounts and explanation together and update its cached copy of all of them in one operation (D11).
- If that fetch fails, the portal shall report the error and shall not display cached and fresh claim information together (D11).

### REQ-004 Unchanged behaviour and channel scope
Refs: GL-0001, GL-0002, GL-0008, CM-CLAIMS, CM-PORTAL
Acceptance criteria:
- When a claim is submitted against a policy whose status is cancelled, the claims service shall reject it with the same error as before this change, which maps to 409 in the intended API contract (contracts/claims-api.yaml; the Shield fixture has no deployed HTTP adapter, so the check is on the callable error), and a later get_claim for that claim_id shall return "Claim not found" (D5).
- When a claim is submitted against a cancelled policy, the claims service shall return no explanation field and shall make zero calls to the fraud scoring and payout services (D5).
- When a claim is adjudicated with inputs that produce a given status and paid_cents before this change, the claims service shall produce the identical status, paid_cents and payout request after this change; only the explanation field is added (D2).
- When a claim is decided, the system shall expose the explanation through the portal dashboard only and shall send zero emails, letters or other outbound messages containing explanation text (D10).
