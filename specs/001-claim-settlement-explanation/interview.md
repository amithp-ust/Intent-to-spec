# Interview: claim-settlement-explanation

## Intent

> I want the claim explanation in the customer portal to tell the person who made a claim why the payout is lower than the amount they claimed. Use synthetic data only.

## Decisions

```yaml
decisions:
  - id: D-001
    parent: null
    question: Which reasons for a payout lower than the claimed amount must the explanation state?
    status: settled
    answer: "Deductible only, coverage limit only, or both together. Zero payout because the amount claimed does not exceed the deductible (status stays denied; message explains the deductible). Manual review (fraud score 80 or more) is not a reduced payout: the message says the claim is under review and no payout decision has been made. A claim paid in full needs no reduction explanation."
    provenance: owner-stated
    evidence: []
    round: 1
  - id: D-002
    parent: null
    question: Who sees the explanation?
    status: settled
    answer: "Only the person who owns the policy. The caller supplies a synthetic customer id and the portal compares it with the policy's customer id. Anyone else gets the same not-found response as for a claim that does not exist, with no claim data. Verifying ownership is part of this change."
    provenance: owner-stated
    evidence: []
    round: 1
  - id: D-003
    parent: null
    question: Which region and line of insurance?
    status: settled
    answer: "California homeowners insurance claims only, region US, with synthetic data only. All other states and insurance lines are out of scope. Use the existing verified entries REG-US-01 and REG-US-02 for this scope and the portal-only denial notices described in the register."
    provenance: owner-stated
    evidence: []
    round: 1
    revision: "Fix round 3 supersedes the earlier US-wide scope with no state or line specialization and resolves the former D-008 deferral."
  - id: D-004
    parent: D-001
    question: Which components change?
    status: settled
    answer: "CM-PORTAL and CM-CLAIMS change. CM-POLICY is only read (policy owner and coverage). Billing, fraud scoring and underwriting rules do not change."
    provenance: owner-stated
    evidence: []
    round: 1
  - id: D-005
    parent: D-004
    question: Check upstream and downstream dependencies?
    status: settled
    answer: "Yes, discovery requested; see Dependency impact."
    provenance: owner-stated
    evidence: []
    round: 1
  - id: D-006
    parent: D-001
    question: Should the message show amounts or words only, and what is the exact customer wording per case?
    status: settled
    answer: |
      Show reason and amounts in US dollars with two decimals, converted from cents. Exact messages:
      Deductible only: "Your claim was paid less than the amount you claimed because a deductible of {deductible} applied. Claimed: {claimed}. Deductible: {deductible}. Paid: {paid}."
      Coverage limit only: "Your claim was paid less than the amount you claimed because it exceeds your coverage limit of {coverage}. Claimed: {claimed}. Coverage limit: {coverage}. Paid: {paid}."
      Both: "Your claim was paid less than the amount you claimed because a deductible of {deductible} applied and the remaining amount exceeds your coverage limit of {coverage}. Claimed: {claimed}. Deductible: {deductible}. Coverage limit: {coverage}. Paid: {paid}."
      Zero payout: "No payment is due because the amount you claimed does not exceed your deductible of {deductible}."
      Manual review: "Your claim is under review. No decision on the payout has been made yet."
    provenance: owner-stated
    evidence: []
    round: 2
  - id: D-007
    parent: D-004
    question: "Proposed default (technical): CM-CLAIMS writes the explanation when it decides the claim; CM-PORTAL copies it into its claim_status cache each time a claim is opened. Accept?"
    status: settled
    answer: Accepted.
    provenance: owner-confirmed-proposal
    evidence: []
    round: 2
  - id: D-009
    parent: D-006
    question: Which deductible and coverage values does the explanation use, and what about older claims?
    status: settled
    answer: |
      Use the deductible and coverage in force when the claim was decided. Store them with the claim decision so a later policy change cannot alter the explanation.
      Claims decided before this change have no stored values: show the status and paid amount with "A detailed breakdown is unavailable for this claim." and never rebuild reasons from current policy values.
      A claim in manual review always shows the under-review message, whenever it was recorded.
    provenance: owner-stated
    evidence: []
    round: 2
  - id: D-010
    parent: D-006
    question: "Genome E-CLM-003 (Claims Payout Processing, flow ends with claimant notified): should the claimant also be told about the reduction outside the portal (for example email), or is the portal explanation the only channel?"
    status: settled
    answer: "The portal is the only channel for this change. Emails, notifications and any other channel are out of scope."
    provenance: owner-stated
    evidence: []
    round: 3
  - id: D-011
    parent: D-006
    question: "Genome D-CLM-008 (false-positive fraud flag, threshold exactly met, manual override allowed): the claims code has no way to resolve a manual_review claim. When a reviewer later decides it, should this change define what the explanation shows then, or is that out of scope and left for a later change?"
    status: settled
    answer: "Out of scope. The claims service has no operation to move a claim out of manual review; that is left to a later change."
    provenance: owner-stated
    evidence: []
    round: 3
  - id: D-012
    parent: D-006
    question: "Proposed default (technical): the GL-0013 examples are not a closed list; use the reason codes deductible, coverage_limit, deductible_and_coverage_limit, deductible_exceeds_claim, under_review and breakdown_unavailable. Accept?"
    status: settled
    answer: "Accepted. Reason codes: deductible; coverage_limit; deductible_and_coverage_limit; deductible_exceeds_claim (zero payout, claimed amount does not exceed the deductible); under_review; breakdown_unavailable (older decided claims with no stored values). A claim paid in full has no reason code."
    provenance: owner-confirmed-proposal
    evidence: []
    round: 4
    revision: "Revised by D-013: under_review is no longer a reason code; a manual-review claim carries no reason code. The other codes stand."
  - id: D-013
    parent: D-006
    question: What does the portal show for a zero payout and for a claim under review?
    status: settled
    answer: "Zero payout: the portal shows the claimed amount, a paid amount of $0.00, the status denied and the zero-payout message. Under review: no paid amount and no reason code, only the under-review message."
    provenance: owner-stated
    evidence: []
    round: 5
    reopens: D-012
  - id: D-014
    parent: D-002
    question: What is the not-found response?
    status: settled
    answer: "The same response for a missing claim, a claim of another person, and a claim whose policy has no customer id on record. It contains no claim data."
    provenance: owner-stated
    evidence: []
    round: 5
  - id: D-015
    parent: D-001
    question: How do the deductible, coverage and manual-review boundaries classify claims?
    status: settled
    answer: "Manual review takes precedence over every payout outcome and shows only the under-review message with no reason code. A claimed amount equal to the deductible is denied with zero payout. One cent above the deductible leaves one cent payable if within coverage. Coverage limits reduce a payout only when the post-deductible amount exceeds coverage; equality is deductible-only for a positive deductible and paid in full for zero deductible. Zero deductible with a claim above coverage is coverage-only."
    provenance: owner-stated
    evidence: []
    round: 6
  - id: D-016
    parent: D-009
    question: What identifies older claims and which outcome takes precedence?
    status: settled
    answer: "Older claims were decided before this change is released and have no stored decision-time values. Paid-in-full claims need no explanation regardless of age. Manual review has precedence regardless of age. These exceptions refine the earlier D-009 fallback."
    provenance: owner-stated
    evidence: []
    round: 6
  - id: D-017
    parent: D-007
    question: How are absent reason codes and the portal copy handled?
    status: settled
    answer: "Omit the reason-code field when there is no code. Technical default accepted: dashboard refresh copies the claim ID, policy ID, status, claimed and paid amounts, explanation text and reason code when present from one current Claims response in one cache update. Claims is authoritative; replace the prior copy, including clearing values no longer present, on each authorized open."
    provenance: owner-confirmed-proposal
    evidence: []
    round: 6
  - id: D-018
    parent: D-007
    question: What happens when the claims service is unavailable or returns an error?
    status: settled
    answer: "The portal returns exactly 'The claim explanation is not available right now.' and never a zero amount or an old breakdown. A confirmed missing claim still uses the D-014 not-found response."
    provenance: owner-stated
    evidence: []
    round: 6
  - id: D-019
    parent: D-003
    question: How is the scope enforced?
    status: settled
    answer: Synthetic fixtures and test claims guarantee California homeowners scope. No runtime state or insurance-line check and no Policy change.
    provenance: owner-stated
    evidence: []
    round: 7
  - id: D-020
    parent: D-016
    question: What identifies older claim decisions?
    status: settled
    answer: A pre-release decision has neither stored decision-time value. Use the absence of either stored deductible or stored coverage as the marker, not a timestamp. New decisions store both. The manual-review and full-payment exceptions stand.
    provenance: owner-stated
    evidence: []
    round: 7
  - id: D-021
    parent: D-014
    question: How are not-found and dependency failures distinguished?
    status: settled
    answer: Missing claim, wrong owner, and policy with no customer id return identical HTTP 404 responses without claim data. A failed or unavailable Claims or Policy lookup is not not-found and returns exactly "The claim explanation is not available right now." with no substitute zero or old breakdown.
    provenance: owner-stated
    evidence: [RES-003, RES-004]
    round: 7
  - id: D-022
    parent: D-017
    question: How are optional response fields and billing handled?
    status: settled
    answer: Omit all optional response fields that have no value. Do not call Billing on the explanation path. The existing dashboard billing call is unchanged.
    provenance: owner-stated
    evidence: []
    round: 7
  - id: D-023
    parent: D-004
    question: What versions do the Claims and Portal contract files declare?
    status: settled
    answer: Both baselines are 0.1.0 using OpenAPI 3.1.0. Neither file declares a target version.
    provenance: looked-up
    evidence: [RES-001, RES-003]
    round: 7
  - id: D-024
    parent: D-021
    question: What exact 404 body and dependency-error HTTP status are specified?
    status: settled
    answer: 'HTTP 404 with body {"error": "claim_not_found"} for missing claim, claim of another person, and policy with no customer id. Failing or unavailable claims service or policy lookup returns HTTP 503 with exact message "The claim explanation is not available right now.".'
    provenance: owner-stated
    evidence: [RES-003, RES-004]
    round: 8
  - id: D-025
    parent: D-023
    question: What are the target Claims and Portal contract versions?
    status: settled
    answer: Both contracts (claims and portal) move from 0.1.0 to 0.2.0 for this change.
    provenance: owner-stated
    evidence: [RES-001, RES-003, RES-004]
    round: 8
  - id: D-026
    parent: D-005
    question: Has the owner confirmed the findings, separately from the proposed behavior?
    status: settled
    answer: The owner confirmed every research finding. This confirms the evidence, not implementation or contract changes.
    provenance: owner-stated
    evidence: [RES-001, RES-002, RES-003, RES-004, RES-005, RES-006, RES-007]
    round: 7
```

## Session notes

- Context snapshot fetched from amithp-ust/shield-context; `i2s doctor --scope full --live-judge` passed.
- Baseline from context (looked-up): GL-0002 Claim, GL-0005 Payout, GL-0006 Deductible, GL-0003 Coverage, GL-0008 Claim status, GL-0009 Claim explanation (owned by CM-CLAIMS).
- Components involved per component map: CM-PORTAL (shows the explanation; holds a proposed claim_status cache copy) and CM-CLAIMS (owns the explanation and amounts). Data classes pii and financial; amounts are integer USD cents.
- Discovery was requested by the owner and done read-only on local copies of the application repositories. External research was not requested and not done.
- Active context: amithp-ust/shield-context snapshot 173c4ef6d4ac444558914cf1192837a4392f660d in `.tools\i2s-context-5`. Profile names `gemini-4-hydrogen` as judge and session model; GL-0010 through GL-0014 are present.
- Fix round 3: D-003 narrows the scope to the verified register entries and supersedes the former deferral. Fix round 4: D-019 through D-026 record the owner decisions, source limits and separate confirmation of findings. Round 8 settles D-024 (HTTP 404 body and HTTP 503 status) and D-025 (0.2.0 contract versions). No decision is open.
- Owner confirmation of findings used: D-003 confirms the register applies to this narrowed scope; D-015 confirms the payout boundary behavior discovered in Claims; D-007 and D-017 confirm the portal copy behavior based on repository discovery. D-010 and D-011 record the owner's disposition of the relevant Genome leads. No external research findings were used.
- Facts looked up in code (provenance looked-up):
  - `shield-claims-service/src/claims/service.py`: payable = min(max(0, requested - deductible), coverage); score >= 80 gives manual_review; payable 0 gives denied; paid < requested gives partially_paid. No explanation exists today. Claim fields: claim_id, policy_id, requested_cents, paid_cents, status.
  - `shield-customer-portal/src/portal/dashboard.py`: `dashboard(claim_id)` takes no caller identity and returns the policy, including `customer_id`, to anyone. The claim_status cache holds claim_id, policy_id, status, paid_cents only, not the requested amount.
  - `shield-policy-service` already returns `customer_id`, coverage_cents and deductible_cents; no change needed.
  - Existing portal tests stub the policy without `customer_id`, so they will need updating.
- Dependency note for the context owner: the component map lists CM-CLAIMS depending on CM-POLICY, CM-FRAUD and CM-BILLING; the code confirms this. The portal cache replication comment on CM-PORTAL is still marked "proposed".
- Genome: server reachable on retry. Searched the intent, then the Insurance domain (461a0fac...), node 4.3 "Claims Settlement and Payment". No Genome entry covers explaining a reduced payout; the items below are leads only.

## Genome items considered

Used (turned into owner questions, not decisions):
- E-CLM-003 Claims Payout Processing (flow ends with "claimant notified") -> D-010.
- D-CLM-008 False-positive fraud flag, threshold exactly met, manual override -> D-011. The threshold edge (score exactly 80) is already covered by the owner's "80 or more".

Considered, not used:
- D-CLM-007 Partial payment posted for full claim settlement (truncated payment callback): the claims code already rejects a payout whose amount does not match; payment reconciliation is outside this change.
- E-CLM-001, E-CLM-002, A-CLM-001, D-CLM-005, CN-CLM-001, D-FIN-005, D-REN-001 (Insurance): intake, investigation, triage, duplicates, high-value approval, reserves, renewal; not about explaining payout.
- Insurance_v2 4.2 entries (A--033, A--066, A--085, CN--034, CN--223, CN--224, CN--230 to CN--233): TPA adjudication; CN--233 (region-specific regulation) is a lead only and the context register stays authoritative.
- Insurance_Products D--029 (healthcare liability trigger) and generic hits in unrelated domains (healthcare, retail, finance): not relevant.

## Glossary resolution

Context snapshot 173c4ef6d4ac444558914cf1192837a4392f660d. Every business term resolves to a glossary ID:
- Claim GL-0002; Payout GL-0005; Deductible GL-0006; Coverage and "coverage limit" GL-0003; Fraud score GL-0007; Claim status GL-0008; Claim explanation GL-0009; Policy GL-0001.
- Claimed amount GL-0010 (the amount claimed, requested_cents).
- Policy owner GL-0011 (the person who made the claim; customer id).
- Claim decision GL-0012 (decision-time deductible and coverage stored with the claim; manual review has no decision yet).
- Reason code GL-0013 (machine-readable reason, including an unavailable breakdown for older claims; manual review has no code).
- Manual review GL-0014 (shown to the customer as "under review").

## Evidence

Every researched finding from local discovery and context inspection, with its source file(s) and owner confirmation (recorded separately from approval of proposed behaviour in D-026):

| Finding ID | Topic | Source file(s) | Owner confirmation |
|---|---|---|---|
| RES-001 | Claims baseline and adjudication | `shield-claims-service/contracts/claims-api.yaml`, `shield-claims-service/src/claims/service.py` | Confirmed by owner in D-026 (`research.md` `confirmed_by: D-026`) |
| RES-002 | Portal ownership, cache and Billing baseline | `shield-customer-portal/src/portal/dashboard.py`, `shield-customer-portal/src/portal/schema.sql`, `shield-customer-portal/tests/test_dashboard.py` | Confirmed by owner in D-026 (`research.md` `confirmed_by: D-026`) |
| RES-003 | Portal contract baseline and missing resources | `shield-customer-portal/contracts/portal-api.yaml` | Confirmed by owner in D-026 (`research.md` `confirmed_by: D-026`) |
| RES-004 | HTTP response and contract standards | `context/standards/api.md`, `context/standards/data.md` | Confirmed by owner in D-026 (`research.md` `confirmed_by: D-026`) |
| RES-005 | Policy lookup and adjacent components | `context/component-map.yaml`, `shield-policy-service/contracts/policy-api.yaml`, `shield-policy-service/src/policy/service.py`, `shield-billing-service/contracts/billing-api.yaml`, `shield-fraud-scoring/contracts/fraud-api.yaml`, `shield-underwriting-rules/contracts/underwriting-api.yaml` | Confirmed by owner in D-026 (`research.md` `confirmed_by: D-026`) |
| RES-006 | Scope and notice register | `context/scope.yaml` | Confirmed by owner in D-026 (`research.md` `confirmed_by: D-026`) |
| RES-007 | Relevant terminology | `context/glossary.yaml` | Confirmed by owner in D-026 (`research.md` `confirmed_by: D-026`) |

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

Scope: California homeowners insurance claims only, confirmed by the owner (D-003) against the verified entries in the context register. Use the portal-only denial notices described by REG-US-02. No other regulatory applicability or compliance certification is claimed.

## Draft requirements

These requirements apply only to synthetic California homeowners insurance claims (D-003). In the exact message templates, `{claimed}` and `{paid}` are the claim's requested and paid amounts; `{deductible}` and `{coverage}` are the deductible and coverage in force at the claim decision. Render each from integer cents as US dollars with two decimals (D-006, D-009). Payout classifications use the claimed amount minus the decision-time deductible as the remainder and apply only after excluding manual review; the explanation for pre-release decisions follows REQ-006 or REQ-010.

### REQ-001 Explain a deductible reduction
Refs: GL-0005, GL-0006, GL-0009, GL-0010, GL-0011, GL-0013, CM-CLAIMS, CM-PORTAL
Decisions: D-001, D-006, D-012, D-015. Related outcome criteria: REQ-007, REQ-008, REQ-010.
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

Pre-release cases can be exercised with synthetic Claims fixture records lacking one or both fields; field presence, not a new timestamp or a stored financial zero, determines whether the breakdown is available (D-020).

### REQ-011 Keep California homeowners scope in synthetic fixtures
Refs: GL-0001, GL-0002, CM-POLICY, CM-CLAIMS, CM-PORTAL, REG-US-01, REG-US-02
Decisions: D-003, D-019.
Acceptance criteria:
- When a fixture or test claim is used for this change, the synthetic test setup shall supply only California homeowners claims.
- When the portal or claims service handles a fixture claim in this change, the portal and claims service shall rely on that fixture scope without a runtime state or insurance-line check or a Policy service change.

### REQ-012 Version claims and portal contracts
Refs: GL-0002, GL-0009, CM-CLAIMS, CM-PORTAL
Decisions: D-023, D-025.
Acceptance criteria:
- When the claims service contract is updated for this change, the claims service shall increment its OpenAPI contract version in `shield-claims-service/contracts/claims-api.yaml` from `0.1.0` to `0.2.0` (D-023, D-025).
- When the customer portal contract is updated for this change, the customer portal shall increment its OpenAPI contract version in `shield-customer-portal/contracts/portal-api.yaml` from `0.1.0` to `0.2.0` (D-023, D-025).

### Contract versions and decision trace

| Component | Contract file | Baseline | Target |
|---|---|---|---|
| CM-CLAIMS | shield-claims-service/contracts/claims-api.yaml | 0.1.0 (OpenAPI 3.1.0; RES-001) | 0.2.0 (D-025) |
| CM-PORTAL | shield-customer-portal/contracts/portal-api.yaml | 0.1.0 (OpenAPI 3.1.0; RES-003) | 0.2.0 (D-025) |

| Requirement | Settled decisions |
|---|---|
| REQ-001 | D-001, D-006, D-012, D-015 |
| REQ-002 | D-001, D-006, D-012, D-015, D-019 |
| REQ-003 | D-001, D-006, D-012, D-015 |
| REQ-004 | D-001, D-003, D-006, D-010, D-012, D-013, D-015 |
| REQ-005 | D-001, D-006, D-011, D-013, D-015, D-017 |
| REQ-006 | D-001, D-016, D-017, D-022 |
| REQ-007 | D-002, D-014, D-021, D-024 |
| REQ-008 | D-004, D-007, D-017, D-018, D-021, D-022, D-024 |
| REQ-009 | D-009, D-020 |
| REQ-010 | D-009, D-016, D-020 |
| REQ-011 | D-003, D-019 |
| REQ-012 | D-023, D-025 |

## Out of scope (owner-stated)
- Any channel other than the portal: emails, notifications (D-010).
- What the explanation shows after a reviewer decides a manual-review claim; the claims service has no operation to leave manual review (D-011).
- All states other than California and all insurance lines other than homeowners (D-003).
