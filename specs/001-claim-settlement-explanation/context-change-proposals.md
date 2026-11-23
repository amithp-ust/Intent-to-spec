# Proposed context changes (for review, not applied)

Target repository: `amithp-ust/shield-context`, snapshot `1d02d78859f0c65f755a8fa29c5833c545c81567`.
These are proposals only. This session has not edited the context repository and has not marked any regulation verified.

## 1. Glossary: add a term (reviewer: domain architect / context owner)

```yaml
  - id: GL-0009            # ID to be assigned by the domain architect
    owner: Claims platform # to be confirmed by the domain architect
    status: draft
    term: Claim explanation
    definition: The customer-facing reason for the claim's current outcome.
```

Definition is the business owner's wording (interview decision D3/D9 and 2026-11-23 clarification).

## 2. Component map: record the portal's cached copy (reviewer: domain architect / context owner)

`CM-PORTAL` keeps a replicated `claim_status` table (`src/portal/schema.sql` in `shield-customer-portal`) holding
claim_id, policy_id, status and paid_cents, which the component map does not mention. The data standard requires
freshness and reconciliation rules for copies. This change adds the explanation to that copy, refreshed together with
status and amounts whenever a claim is opened (D11). Proposed: note the replicated claim data on `CM-PORTAL`.

## 3. Regulation register (reviewer: Compliance)

`REG-US-01` (GLBA) and `REG-US-02` (state insurance claims and privacy requirements) are `unverified`.

### 3a. Proposed register decisions (draft for owner review; not applied, no PR opened)

| Entry | Evidence in hand | Supports `verified`? | Proposal |
|---|---|---|---|
| REG-US-02 | RES-003 (10 CCR 2695.7), RES-004 (Ins. Code 790.03(h)), RES-005 (Ins. Code 791.13): California claims and privacy sources; interpretation confirmed by the owner (D15) | No. The owner is not the register owner; the register names Compliance as owner and review pending. The evidence identifies relevant California rules but does not show Compliance's applicability decision, and the Financial Information Privacy Act was not read. | Keep `status: unverified`. Add a `scope_note` narrowing it to California homeowners claims explanations and cite RES-003, RES-004, RES-005 and shield-context#4. Flip to `verified` only on Compliance's own recorded decision. |
| REG-US-01 | Only the owner's statement that GLBA imposes nothing on this change (D8, issue 4). No research was done. | No | No change. Record nothing beyond the owner-stated position; Compliance decides. |

The domain expert's and owner's confirmations (D7, D15) cover how the sources were read and are not Compliance approval.
Evidence available to Compliance, not a verification:
- RES-001: NAIC MO-900 Section 4(L) (reasonable and accurate explanation of the basis for claim denials or compromise settlements).
- RES-002: NAIC MO-902 Section 7(A) (written denial referencing the policy provision; 21-day notice).

Compliance should decide which states' rules apply to Shield, whether the NAIC models apply to Shield products,
whether GLBA imposes anything on this change, and whether the fixed templates are sufficient. The domain expert's
confirmation (D7) covers the reading of the sources only and is not Compliance approval. Status stays `unverified`
until Compliance records its own decision.
