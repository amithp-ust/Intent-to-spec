# Spec: cancel-refund (DRAFT, not approved)

> **Draft for comparison only.** The clarity gate failed on the interview (first pass 22/35, not build-ready), so this spec is not approved and must not be built from. It was written after that run and has not been re-scored. Arm B, with pinned Genome context.

## Intent

> I want a policyholder to cancel their policy mid-term and receive the correct refund of unused premium, with the cancellation visible in the customer portal. Use synthetic data only.

## Requirements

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

## Deferred decisions

- D-008: The policy record has no term start or end date and billing keeps no record of payments, so neither the paid-through period nor the amount already paid can be read today. Which team provides these data? Reason: Owner does not know. Policy platform owns term dates (GL-0001, CM-POLICY) and Billing platform owns payment records (CM-BILLING); both teams must decide where these data live.
- D-013: Looked up: the claims service rejects every adjudication when the policy status is not active (src/claims/service.py). Is a claim still payable when the loss happened before the cancellation effective date but the claim is filed after the policy is cancelled? Reason: Owner does not know. Claims platform decides how loss date relates to the cancellation effective date.
- D-014: What happens to claims that are open or pending when the policy is cancelled? Reason: Owner does not know. Claims platform owns claim processing (CM-CLAIMS, GL-0008).
- D-016: Region: United States. Which rules govern cancellation notices to the customer or the regulator, and refund timing, and what must the customer be told? Reason: Owner does not know what applies and chose no research. Compliance decides applicability, notice content and timing.
- D-017: Genome GN-E-PLM-004 (Mid-term Premium Refund on Cancellation) lists an approval step between calculating a refund and paying it. Does a refund need an approval step before it is recorded? Reason: Owner does not know. Billing platform owns refunds and money movement.
- D-018: Genome GN-D-PLM-002 (risk High) describes a refund computed with the wrong proration table at a cycle boundary. How must the used-days count treat an effective date on the first day of the term, on the last day of the term, or on a billing-cycle boundary? Reason: Owner does not know. Billing platform owns the day-count rule.
- D-019: Genome GN-E-FIN-004 and GN-D-FIN-007: a failed premium debit is retried, and a retry can overlap a manual payment. If a payment is still in progress when the cancellation takes effect, is it counted in paid_cents, and is the retry stopped? Reason: Owner does not know. Billing platform owns collections and retries.
- D-021: Genome GN-E-CRM-003 and GN-SC-INS-0129 show scheduled customer messages by trigger type (renewal, payment_due). After cancellation, must scheduled renewal and payment-due messages for the policy stop? Reason: Looked up: the component map has no component that sends customer messages, so no owner is known. Customer experience decides which component owns messages and the stop rule.
- D-022: Genome GN-E-PLM-003 and GN-D-REN-001: a policy can have a renewal scheduled or in progress. If a cancellation is requested while a renewal is scheduled, is the renewal cancelled? Reason: Owner does not know. Policy platform owns renewal rules.
- D-023: Genome GN-SC-INS-0122 lists delivery channels for policy documents (email, portal, physical, sms_link). Besides the portal view in D-010, through which channel is the cancellation confirmation sent? Reason: Owner does not know. Customer experience and Compliance decide channels and notice content (see D-016).

## Traceability

| Requirement | Glossary | Component |
|---|---|---|
| REQ-001 | GL-0001, GL-0004 | CM-PORTAL, CM-POLICY |
| REQ-002 | GL-0001 | CM-POLICY |
| REQ-003 | GL-0004, GL-0005 | CM-BILLING |
| REQ-004 | GL-0005 | CM-BILLING |
| REQ-005 | GL-0001, GL-0005 | CM-POLICY, CM-BILLING |
| REQ-006 | GL-0001, GL-0004 | CM-PORTAL |
| REQ-007 | GL-0001 | CM-POLICY |
| REQ-008 | GL-0002, GL-0008 | CM-CLAIMS |
| REQ-009 | GL-0001, GL-0005 | CM-POLICY, CM-BILLING |
| REQ-010 | none | CM-PORTAL, CM-POLICY, CM-BILLING |

## Open glossary gaps

The context glossary has no entry for these terms, so they are unresolved and cap the `correct` check:
NEW-TERM: cancellation
NEW-TERM: refund
NEW-TERM: earned premium

## Genome-sourced additions

Decisions raised from the pinned Genome snapshot (`genome-context/insurance-1.0/`). Each is proposed domain knowledge that the owner confirmed or deferred.

- D-017 (GN-E-PLM-004): deferred
- D-018 (GN-D-PLM-002): deferred
- D-019 (GN-E-FIN-004, GN-D-FIN-007): deferred
- D-020 (GN-D-FIN-004): settled and specified in REQ-003
- D-021 (GN-E-CRM-003, GN-SC-INS-0129): deferred
- D-022 (GN-E-PLM-003, GN-D-REN-001): deferred
- D-023 (GN-SC-INS-0122): deferred

## Gate

Scorecard: [scorecard.json](scorecard.json). First pass on the interview draft: 22/35, clarity gate failed, not build-ready.
