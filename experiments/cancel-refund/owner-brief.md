# Experiment: does Genome context add value to Intent-to-Spec?

Both arms (A: baseline, B: with Genome context) use this fixed owner brief and the same scoring
checklist (`checklist.md`). The interviewer is an AI agent following the accelerator's interview
method; the owner is simulated from this brief. Nothing outside this brief is answered from
invention: any question not covered gets the standard answer at the bottom.

## Intent (verbatim, recorded unedited)

> I want a policyholder to cancel their policy mid-term and receive the correct refund of unused premium, with the cancellation visible in the customer portal. Use synthetic data only.

## Owner positions (answer when, and only when, the question is asked)

- **Area and repositories:** customer portal (CM-PORTAL), policy service (CM-POLICY) and billing
  service (CM-BILLING). The owner does not know whether the claims service is involved.
- **Existing behaviour:** today there is no way to cancel a policy and no refund. Nothing about issuing
  policies or the premium schedule must change.
- **Who may cancel:** only the policyholder, from the portal after signing in. Agents and staff
  cancelling on a customer's behalf is out of scope.
- **Effective date:** the policyholder chooses it. It cannot be earlier than the day of the request
  and cannot be later than the end of the paid-through period.
- **Refund calculation:** pro-rata by unused days, no cancellation fee and no short-rate penalty.
  Amounts are integer US cents, rounded down to the whole cent.
- **Installments:** the refund is only premium already paid beyond the earned portion. If the customer
  has paid less than the earned premium, there is no refund and the portal shows the balance owed.
- **Refund mechanics:** billing records a refund payout. No real payment processing; synthetic only.
- **Portal visibility:** the portal shows the policy as Cancelled, the effective date and the refund amount.
- **Audit:** every cancellation records who requested it, when, and the amounts. 
- **Technical defaults the owner cannot judge:** the owner accepts a sensible proposed default.
- **Region:** United States only.
- **Regulation:** the owner does not know what applies and does not want internet research done.
  Defer to the Compliance team (region US).
- **Discovery:** the owner asks the agent to check what else depends on this change, upstream and
  downstream.
- **Out of scope:** reinstatement after cancellation; agent-assisted cancellation; cancellation fees.

## Standard answer for anything not covered above

"I don't know that. Please record it as deferred and name the team that should decide."
Use these teams: Policy platform (policy rules), Billing platform (money and refunds), Claims platform
(anything about claims), Compliance (notices and regulation), Customer experience (portal wording).
