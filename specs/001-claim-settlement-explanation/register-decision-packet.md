# Register decision packet (draft for approver; nothing applied)

Context snapshot: `f51405fd7b4997b452562742140d0f8e2a1c3d36`. Register owner per `scope.yaml`: **Compliance (review pending)**.
Evidence reviewed: RES-001 to RES-005 (`research.md`), decisions D7, D8, D12, D14, D15, and the only comment on
shield-context#4 (owner, 2026-11-23: "1.california 2.no 3.no 4.yes"). No Compliance-authored statement exists anywhere.

## Decision A: REG-US-02 (state insurance claims and privacy requirements)

| Question | Evidence | Met? |
|---|---|---|
| Is the state identified? | D14, issue 4 comment: California | Yes (owner-stated) |
| Are the relevant rules identified from primary text? | RES-003 10 CCR 2695.7 (read via Cornell LII), RES-004 Ins. Code 790.03(h) (read via mirror, tail unread), RES-005 Ins. Code 791.13 (via mirror) | Partly: official publisher pages (leginfo, Westlaw) could not be read |
| Was the reading confirmed? | D15 (owner reviewed, corrected RES-003) | Yes |
| Is the privacy side covered? | California Financial Information Privacy Act (Fin. Code 4050 et seq.) not read; Ins. Code 791 only 791.13 read | No |
| Is applicability to Shield decided by the register owner? | None; Compliance has not commented | **No** |
| Is the template wording sufficient? | D12: owner statement only | Not by Compliance |

**What the evidence supports:** narrowing the entry's scope and attaching sources. **It does not support `verified`**, because
the register defines Compliance as owner and the only missing element is Compliance's own decision, plus two unread sources.

Proposed change A1 (supported; approve to apply):
```yaml
  - id: REG-US-02
    name: Applicable state insurance claims and privacy requirements
    region: US
    data_classes: [pii, financial]
    source: "Prior context/scope.yaml REG-STATE-INSURANCE; candidate-requires-state-specific-review. Scope note (Intent-to-Spec 001-claim-settlement-explanation, owner-stated): California homeowners insurance claim explanations. Candidate sources, not verified: 10 CCR 2695.7; Cal. Ins. Code 790.03(h); Cal. Ins. Code 791.13; see shield-context#4."
    status: unverified
    owner: Compliance (review pending)
```

Proposed change A2 (NOT supported; do not approve unless Compliance's decision is recorded): `status: verified`.

## Decision B: REG-US-01 (Gramm-Leach-Bliley Act)

| Question | Evidence | Met? |
|---|---|---|
| Is there any researched source? | None. GLBA text was never read in this session | No |
| Is there a position? | Owner statement that GLBA imposes nothing on this change (issue 4, D8) | Owner-stated only |
| Decided by Compliance? | No | **No** |

**What the evidence supports:** nothing beyond recording the owner's position. Marking `verified` would claim a regulation was
checked when it was not.

Proposed change B1: no register edit. The owner's position stays in the spec (D8) with provenance `owner-stated`.

## Update 2026-11-23: GLBA and California privacy research (RES-006 to RES-008, pending your review)

What the sources say (primary text via Cornell LII and the california.public.law mirror; leginfo not readable):
- GLBA 15 USC 6802: limits disclosure of nonpublic personal information to **nonaffiliated third parties**; 6802(e)(1) and (e)(3) except disclosures to administer or service a requested transaction, prevent fraud or claims, or resolve customer disputes. 6805(a)(6): insurers are enforced by the State insurance authority.
- Cal. Fin. Code 4052.5: no disclosure to nonaffiliated third parties without explicit prior consent; 4056(b)(1), (2), (3)(C) except servicing a requested transaction, consent or direction, and resolving customer disputes.
- Both laws govern disclosure to third parties. The change shows a customer their own claim outcome in their own portal. Nothing read says that is a third-party disclosure, but no source says it is outside scope either.

What the research does NOT settle (so it cannot support `verified`):
1. Whether Shield (or the insurer it serves) is a "financial institution" under 12 USC 1843(k). Not read; depends on facts about the business.
2. Whether any third party receives the explanation (for example, a hosting or notification vendor) and whether 4056(b)(9) contract terms apply. The dependency map shows none, but only the owner or Compliance can confirm.
3. Whether Ins. Code 791 et seq. applies beyond 791.13, and Fin. Code 4053, 4054 and 4054.6 (not read).
4. Official-source text.
5. Compliance's own decision: the register defines Compliance as owner.

## Decisions needed from you (approve or reject each; none applied)

| # | Entry | Decision | Evidence | Supported? |
|---|---|---|---|---|
| 1 | REG-US-01 (GLBA) | Set `verified` | RES-006; applicability to Shield not established | **No** |
| 1a | REG-US-01 | Add scope note and sources; keep `unverified` | RES-006 | Yes |
| 2 | REG-US-02 | Set `verified` | RES-003 to RES-005, RES-007, RES-008 | **No** |
| 2a | REG-US-02 | Add California scope note and sources, including the Financial Information Privacy Act; keep `unverified` | RES-003 to RES-008 | Yes |
| 3 | Both | Record you as approver acting with Compliance sign-off authority, with a statement on shield-context#4 | Your message says "authorized approver" only | **Needs your explicit statement** |

`verified` becomes supportable only if you confirm in writing, on issue 4 or in this chat, **all** of: (a) you hold Compliance sign-off authority for this register; (b) Shield/the insurer is or is not a financial institution under 12 USC 1843(k) (state which); (c) no third party receives the explanation, or the 4056(b)(9) contract terms are met; (d) the California statutes read are the complete set for this change. Then I would record each as owner-stated with your role and mark both `verified` only on those facts. Say so and I will draft the exact register text; I will not apply it until you approve it.

## Update 2026-11-23: architecture inspection and owner statement

Owner statement (chat, this session): "I hold sign-off authority for this register." Recorded as owner-stated; no Compliance-authored text exists.

Architecture evidence (shield-claims-service `service.py`, README, contracts; shield-customer-portal `dashboard.py`, `portal-api.yaml`, README; context `scope.yaml`):
- Today the claim explanation does not exist. The change adds it to CM-CLAIMS responses and to the portal's `claim_status` cache (SQLite, local).
- Data flows seen in code: claims service calls policy, fraud-scoring and billing (billing receives claim_id and payable amount only). Portal calls policy, claims and billing. No explanation text is passed to any of them under the specified design.
- No email, SMS, analytics, CDN, logging or other vendor integration appears in either repo (standard-library only, no HTTP adapter). Channels other than the portal are out of scope (D10).
- Limits: both repos are synthetic fixtures. Production hosting, logging, monitoring, backups and any vendor are not visible, so "no third party receives the explanation" is supported for the fixture only. Whether the billing, policy and fraud services are affiliates or separate entities is not stated in the context.
- Financial-institution status: nothing in the repos or context states what legal entity Shield is, whether it is a licensed insurer, or its activities under 12 USC 1843(k). `scope.yaml` excludes "Regulatory compliance certification".

Evidence still needed for financial-institution status: (1) the legal entity operating the portal and claims service; (2) its insurance licences (CDI certificate of authority); (3) Compliance's determination under 12 USC 1843(k) and Fin. Code 4052(c); (4) for production, a list of vendors and affiliates handling claim data.

## Update 2026-11-23: approver decision (owner-stated)

The approver stated: sign-off authority held; REG-US-01 and REG-US-02 applicable; portal-only denial notices sufficient for this scope. Basis is confidential evidence, not recorded here. Recorded as owner-stated, not an independent legal determination and not a compliance certification. Register PR: amithp-ust/shield-context#6 (awaiting approver review and merge). Unread sections remain listed as limits.

## What is missing to reach `verified` for either entry
1. A written decision from Compliance (comment on shield-context#4 or register PR approval by a Compliance reviewer) on: applicable states and lines of business; whether the 10 CCR 2695.7 denial elements and the portal-only delivery are sufficient; whether GLBA applies.
2. Official-source reads of 10 CCR 2695.7 and Ins. Code 790.03 and 791 from the publisher or leginfo (blocked here with HTTP 403), plus the Financial Information Privacy Act text if Compliance wants privacy covered.
3. If you, as the authorized approver, hold the Compliance sign-off authority, a statement in issue 4 saying so and recording that decision. I will not infer it.

## What I will do after you approve
- On A1 only: open a PR to shield-context with the REG-US-02 note, and wait for it to be merged by you or a reviewer. I do not merge.
- Fetch a fresh snapshot after the merge and re-run the gate. All earlier runs stay in the folder.
- Expect `correct` to stay below 4 while both entries are `unverified`.
