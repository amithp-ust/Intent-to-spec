# Interview: cancel-refund

## Intent

> I want a policyholder to cancel their policy mid-term and receive the correct refund of unused premium, with the cancellation visible in the customer portal. Use synthetic data only.

## Decisions

```yaml
decisions:
  - id: D-001
    parent: null
    question: Which application or area is this about, and which repositories does the owner expect to be involved?
    status: settled
    answer: "Customer portal (CM-PORTAL), policy service (CM-POLICY) and billing service (CM-BILLING). The owner does not know whether the claims service is involved."
    provenance: owner-stated
    evidence: []
    round: 1
  - id: OPT-DISCOVERY
    parent: null
    question: "Owner said: 'check what else depends on this change, upstream and downstream.' Shall discovery read the dependent components?"
    status: settled
    answer: requested
    provenance: owner-stated
    evidence: []
    round: 1
  - id: OPT-RESEARCH
    parent: null
    question: Does the owner want internet research on external rules for this change?
    status: settled
    answer: declined
    provenance: owner-stated
    evidence: []
    round: 1
    note: "Owner does not want internet research. Regulatory applicability is deferred to Compliance (D-016)."
  - id: D-002
    parent: D-001
    question: What can a policyholder do today about cancellation and refunds, and what must not change?
    status: settled
    answer: "Today there is no way to cancel a policy and no refund. Issuing policies and the premium schedule must not change."
    provenance: owner-stated
    evidence: []
    round: 2
    note: "Looked up: the policy status already allows 'cancelled' (contracts/policy-api.yaml, db/migrations/001_policy.sql) but no operation sets it. The policies table stores no term start or end date. Billing keeps only the annual premium and claim payouts; it keeps no payments ledger."
  - id: D-003
    parent: D-001
    question: Who may cancel a policy?
    status: settled
    answer: "Only the policyholder, from the portal after signing in. Staff or agents cancelling on a customer's behalf is out of scope."
    provenance: owner-stated
    evidence: []
    round: 2
    note: "Looked up: the portal fixture has no customer check; the security standard requires per-customer authorization in production adapters."
  - id: D-005
    parent: D-001
    question: What is explicitly out of scope for this change?
    status: settled
    answer: "Reinstatement after cancellation, agent-assisted cancellation, and any cancellation fee or short-rate penalty."
    provenance: owner-stated
    evidence: []
    round: 2
  - id: D-004
    parent: D-002
    question: Which cancellation effective dates may the policyholder choose?
    status: settled
    answer: "The policyholder chooses the date. It cannot be earlier than the day of the request and cannot be later than the end of the paid-through period."
    provenance: owner-stated
    evidence: []
    round: 3
  - id: D-008
    parent: D-002
    question: "The policy record has no term start or end date and billing keeps no record of payments, so neither the paid-through period nor the amount already paid can be read today. Which team provides these data?"
    status: deferred
    answer: "Not decided. Requirements name the inputs the calculation needs: term_start_date and term_end_date from the policy service, and paid_cents from the billing service."
    provenance: owner-stated
    evidence: []
    round: 3
    reason: "Owner does not know. Policy platform owns term dates (GL-0001, CM-POLICY) and Billing platform owns payment records (CM-BILLING); both teams must decide where these data live."
  - id: D-012
    parent: D-003
    question: "Technical default: a second cancellation request for the same policy returns the existing cancellation and issues no second refund; a request for a policy that is already cancelled is rejected with an explicit error."
    status: settled
    answer: "Confirmed."
    provenance: owner-confirmed-proposal
    evidence: []
    round: 3
  - id: D-006
    parent: D-004
    question: How is the refund calculated?
    status: settled
    answer: "Pro-rata by unused days of the term, with no cancellation fee and no short-rate penalty. Amounts are integer USD cents, rounded down to the whole cent."
    provenance: owner-stated
    evidence: []
    round: 4
  - id: D-010
    parent: D-003
    question: What must the customer portal show after cancellation?
    status: settled
    answer: "The policy as Cancelled, the effective date and the refund amount."
    provenance: owner-stated
    evidence: []
    round: 4
    note: "Looked up: the portal exposes only a claim-centric dashboard (contracts/portal-api.yaml); there is no policy-level view."
  - id: D-013
    parent: D-002
    question: "Looked up: the claims service rejects every adjudication when the policy status is not active (src/claims/service.py). Is a claim still payable when the loss happened before the cancellation effective date but the claim is filed after the policy is cancelled?"
    status: deferred
    answer: "Not decided. The claims service keeps its current rejection of claims on non-active policies; this spec does not change claims behaviour."
    provenance: owner-stated
    evidence: []
    round: 4
    reason: "Owner does not know. Claims platform decides how loss date relates to the cancellation effective date."
  - id: D-007
    parent: D-006
    question: What is refunded when the customer has paid in installments and has paid less than, or more than, the earned premium?
    status: settled
    answer: "The refund is only premium already paid beyond the earned portion. If the customer has paid less than the earned premium, there is no refund and the portal shows the balance owed."
    provenance: owner-stated
    evidence: []
    round: 5
  - id: D-009
    parent: D-006
    question: "Technical default: billing records the refund with a new refund operation keyed by a cancellation identifier. The existing payout operation is keyed by claim ID and stays unchanged."
    status: settled
    answer: "Confirmed."
    provenance: owner-confirmed-proposal
    evidence: []
    round: 5
    note: "Looked up: create_payout is idempotent by claim_id and rejects a second amount for the same claim (src/billing/service.py), so it cannot record a refund for a policy."
  - id: D-014
    parent: D-002
    question: What happens to claims that are open or pending when the policy is cancelled?
    status: deferred
    answer: "Not decided. Open claims are not changed by this spec."
    provenance: owner-stated
    evidence: []
    round: 5
    reason: "Owner does not know. Claims platform owns claim processing (CM-CLAIMS, GL-0008)."
  - id: D-011
    parent: D-010
    question: "Technical default: the portal adds a policy-level view and a cancel action that call the policy and billing services; the existing claim dashboard stays unchanged."
    status: settled
    answer: "Confirmed."
    provenance: owner-confirmed-proposal
    evidence: []
    round: 6
  - id: D-015
    parent: D-003
    question: What must be recorded for each cancellation?
    status: settled
    answer: "Who requested it, when, the effective date, the earned and refunded amounts."
    provenance: owner-stated
    evidence: []
    round: 6
    note: "Looked up: the security standard says full policy or claim payloads must not be logged."
  - id: D-016
    parent: D-001
    question: "Region: United States. Which rules govern cancellation notices to the customer or the regulator, and refund timing, and what must the customer be told?"
    status: deferred
    region: US
    answer: "Not decided. REG-US-01 and REG-US-02 stay unverified in the context. The spec makes no compliance claims."
    provenance: owner-stated
    evidence: []
    round: 6
    reason: "Owner does not know what applies and chose no research. Compliance decides applicability, notice content and timing."
  - id: D-017
    parent: D-006
    question: "Genome GN-E-PLM-004 (Mid-term Premium Refund on Cancellation) lists an approval step between calculating a refund and paying it. Does a refund need an approval step before it is recorded?"
    status: deferred
    genome: [GN-E-PLM-004]
    answer: "Not decided. The requirements contain no approval step."
    provenance: owner-stated
    evidence: []
    round: 7
    reason: "Owner does not know. Billing platform owns refunds and money movement."
  - id: D-018
    parent: D-004
    question: "Genome GN-D-PLM-002 (risk High) describes a refund computed with the wrong proration table at a cycle boundary. How must the used-days count treat an effective date on the first day of the term, on the last day of the term, or on a billing-cycle boundary?"
    status: deferred
    genome: [GN-D-PLM-002]
    answer: "Not decided. The pro-rata rule by unused days (D-006) is the only rule recorded."
    provenance: owner-stated
    evidence: []
    round: 7
    reason: "Owner does not know. Billing platform owns the day-count rule."
  - id: D-019
    parent: D-007
    question: "Genome GN-E-FIN-004 and GN-D-FIN-007: a failed premium debit is retried, and a retry can overlap a manual payment. If a payment is still in progress when the cancellation takes effect, is it counted in paid_cents, and is the retry stopped?"
    status: deferred
    genome: [GN-E-FIN-004, GN-D-FIN-007]
    answer: "Not decided. Payments in progress are not counted or stopped by this spec."
    provenance: owner-stated
    evidence: []
    round: 7
    reason: "Owner does not know. Billing platform owns collections and retries."
  - id: D-020
    parent: D-007
    question: "Genome GN-D-FIN-004 (risk Critical): the same premium payment can be posted twice under load (duplicate transaction ID). Technical default: paid_cents counts each payment transaction ID once, so a duplicate posting never increases the refund."
    status: settled
    genome: [GN-D-FIN-004]
    answer: "Confirmed."
    provenance: owner-confirmed-proposal
    evidence: []
    round: 8
  - id: D-021
    parent: D-003
    question: "Genome GN-E-CRM-003 and GN-SC-INS-0129 show scheduled customer messages by trigger type (renewal, payment_due). After cancellation, must scheduled renewal and payment-due messages for the policy stop?"
    status: deferred
    genome: [GN-E-CRM-003, GN-SC-INS-0129]
    answer: "Not decided. This spec does not change scheduled messages."
    provenance: owner-stated
    evidence: []
    round: 8
    reason: "Looked up: the component map has no component that sends customer messages, so no owner is known. Customer experience decides which component owns messages and the stop rule."
  - id: D-022
    parent: D-002
    question: "Genome GN-E-PLM-003 and GN-D-REN-001: a policy can have a renewal scheduled or in progress. If a cancellation is requested while a renewal is scheduled, is the renewal cancelled?"
    status: deferred
    genome: [GN-E-PLM-003, GN-D-REN-001]
    answer: "Not decided. Renewal behaviour is not changed by this spec."
    provenance: owner-stated
    evidence: []
    round: 8
    reason: "Owner does not know. Policy platform owns renewal rules."
  - id: D-023
    parent: D-010
    question: "Genome GN-SC-INS-0122 lists delivery channels for policy documents (email, portal, physical, sms_link). Besides the portal view in D-010, through which channel is the cancellation confirmation sent?"
    status: deferred
    genome: [GN-SC-INS-0122]
    answer: "Not decided. Only the portal view in D-010 is specified."
    provenance: owner-stated
    evidence: []
    round: 9
    reason: "Owner does not know. Customer experience and Compliance decide channels and notice content (see D-016)."
```

## Dependency impact

| Component | Direction | Verdict | Evidence |
|---|---|---|---|
| CM-POLICY | change | impacted-handled | REQ-002 and REQ-007; the policy has no term dates and no cancel operation (src/policy/service.py, db/migrations/001_policy.sql). |
| CM-BILLING | change | impacted-handled | REQ-003 and REQ-005; billing has no payments record and no refund operation (src/billing/service.py, contracts/billing-api.yaml). |
| CM-PORTAL | change | impacted-handled | REQ-001 and REQ-006; the dashboard is claim-centric (src/portal/dashboard.py, contracts/portal-api.yaml). |
| CM-CLAIMS | downstream of policy | impacted-handled | REQ-008; adjudicate rejects non-active policies (src/claims/service.py); behaviour for losses before the effective date and for open claims is deferred (D-013, D-014). |
| CM-FRAUD | downstream of policy | compatible | The shared policy view already carries status and fraud scoring handles a non-active policy (src/fraud/scoring.py; shield-fraud-scoring/tests/test_scoring.py uses a cancelled policy). |
| CM-UW-RULES | upstream of policy | no-impact | Used only when a policy is issued (src/policy/service.py issue_policy); cancellation does not call it. |

Discovery scope: read the policy, billing, portal, claims and fraud scoring code and contracts. Not assessed: consumers outside these repositories.

## Regulatory scope

Regions in scope: US
Deferred regions: US
Cited: none. Applicability of cancellation notice and refund rules is deferred to Compliance (D-016).

## Draft requirements

### REQ-001 Policyholder requests cancellation from the portal
Refs: GL-0001, GL-0004, CM-PORTAL, CM-POLICY
Acceptance criteria:
- When a signed-in policyholder submits a cancellation request for their own policy with a valid effective date, the portal shall send the request to the policy service.
- When the signed-in customer is not the policy's customer_id, the portal shall return the same not-found response as for a nonexistent policy and shall return no policy data.
- The portal shall not log full policy payloads.

### REQ-002 Effective date rules
Refs: GL-0001, CM-POLICY
Acceptance criteria:
- When the requested effective date is earlier than the day of the request, the policy service shall reject the request with an explicit error.
- When the requested effective date is later than the end of the paid-through period, the policy service shall reject the request with an explicit error.
- When the request is valid, the policy service shall set the policy status to cancelled and record the effective date, the request time and the requesting customer_id.
- When term_start_date, term_end_date or paid-through data are unavailable, the policy service shall refuse the cancellation with an explicit error and shall not substitute a default (inputs deferred, D-008).

### REQ-003 Pro-rata refund calculation
Refs: GL-0004, GL-0005, CM-BILLING
Acceptance criteria:
- When a cancellation takes effect, the billing service shall compute refund_cents as the paid_cents minus the premium for the used days of the term, divided pro-rata by the days in the term, rounded down to the whole cent.
- The billing service shall not apply a cancellation fee or short-rate penalty.
- When paid_cents is less than or equal to the premium for the used days, the billing service shall set refund_cents to zero and shall return the balance owed in cents.
- When the billing service totals paid_cents, the billing service shall count each payment transaction ID once, so that a duplicate posting never increases refund_cents (D-020).
- The billing service shall represent all amounts as integer USD cents.

### REQ-004 Refund is recorded once
Refs: GL-0005, CM-BILLING
Acceptance criteria:
- When a refund is due, the billing service shall record one refund keyed by the cancellation identifier.
- When the same cancellation identifier is submitted again with the same amount, the billing service shall return the existing refund and shall not record a second one.
- When the same cancellation identifier is submitted with a different amount, the billing service shall reject the request with an explicit error.
- The billing service shall not change the existing payout operation keyed by claim_id.

### REQ-005 Refund failure leaves no partial state
Refs: GL-0001, GL-0005, CM-POLICY, CM-BILLING
Acceptance criteria:
- When the billing service fails to record the refund, the policy service shall return an explicit error to the portal and shall record the failure for retry.
- When the retry succeeds, the billing service shall record the refund once.

### REQ-006 Portal shows the cancellation
Refs: GL-0001, GL-0004, CM-PORTAL
Acceptance criteria:
- When a policy is cancelled, the portal shall show the policy as Cancelled, the effective date and refund_cents.
- When refund_cents is zero because the customer owes a balance, the portal shall show the balance owed in cents.
- The portal shall keep the existing claim dashboard response unchanged.

### REQ-007 Duplicate and already-cancelled requests
Refs: GL-0001, CM-POLICY
Acceptance criteria:
- When a second cancellation request arrives for a policy with a cancellation in progress or complete, the policy service shall return the existing cancellation and shall not create a second one.
- When a cancellation request arrives for a policy whose status is already cancelled, the policy service shall reject it with an explicit error.

### REQ-008 Claims service behaviour is unchanged
Refs: GL-0002, GL-0008, CM-CLAIMS
Acceptance criteria:
- When a policy status is cancelled, the claims service shall keep rejecting new adjudications with the existing "Policy is not active" error.
- The claims service shall not change how open claims or losses before the effective date are handled until the deferred decisions D-013 and D-014 are settled.

### REQ-009 Audit record
Refs: GL-0001, GL-0005, CM-POLICY, CM-BILLING
Acceptance criteria:
- When a cancellation takes effect, the policy service shall store who requested it, when, the effective date, and the earned and refunded amounts.
- The policy service and the billing service shall not write full policy payloads to logs.

### REQ-010 Synthetic data only
Refs: CM-PORTAL, CM-POLICY, CM-BILLING
Acceptance criteria:
- The fixtures, tests and examples for this change shall use only synthetic identities and amounts.

### Out of scope
- Reinstatement after cancellation, agent-assisted cancellation, cancellation fees (D-005).
- Regulatory applicability and notices, deferred to Compliance (D-016).
- Behaviour for open claims and losses before the effective date (D-013, D-014).
- Refund approval step, boundary-day count, payments in progress, scheduled messages, pending renewals and confirmation channels, all deferred (D-017, D-018, D-019, D-021, D-022, D-023).

## Glossary resolution

| Term used | Resolves to |
|---|---|
| policy, policyholder | GL-0001 Policy |
| premium | GL-0004 Premium |
| refund payout | GL-0005 Payout |
| claim | GL-0002 Claim |
| claim status | GL-0008 Claim status |
| cancellation | NEW-TERM: cancellation |
| refund | NEW-TERM: refund |
| earned premium | NEW-TERM: earned premium |

Standards applied: context/standards/data.md (integer cents, no silent zero, explicit contracts), security.md (per-customer authorization, no payload logging), naming.md (snake_case, `_cents` suffix, stable requirement IDs).

## Genome items considered

Reviewed in `genome-context/insurance-1.0/` (nodes 3.3, 6.1, 5.3, 3.4, 4.1, 3.2, 7.1, 7.2).

Used to raise questions (see the `genome:` field on each decision): GN-E-PLM-004, GN-D-PLM-002, GN-E-FIN-004, GN-D-FIN-007, GN-D-FIN-004, GN-E-CRM-003, GN-SC-INS-0129, GN-E-PLM-003, GN-D-REN-001, GN-SC-INS-0122.

Reviewed and not used:
- GN-CN-REN-001 (manual renewals suppress renewal messaging): concerns renewal mode, not cancellation. Its source is an Indian regulation; the region here is US.
- GN-D-CLM-009, GN-E-CLM-005, GN-A-CLM-001 (cashless pre-authorization, health claims): Shield has no pre-authorization.
- GN-D-CLM-005, GN-E-CLM-001 (claim registration, duplicate claims): claims intake is not changed; claim behaviour on a cancelled policy is covered by D-013 and D-014.
- GN-CN-RPT-001, GN-D-RCG-004, GN-E-RCG-001, GN-A-RCG-001, GN-D-RCG-005, GN-E-RCG-002 (regulatory filings and compliance monitoring): not part of this intent.
- GN-E-PLM-002 (policy endorsement): a policy change, not a cancellation.
- GN-D-COM-001 (duplicate message on retry): no message component exists in the component map (D-021).
