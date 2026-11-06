---
name: i2s-interview
description: Interview a business owner about a requirement until the intent is clear enough to score. Use at the start of an Intent-to-Spec session, or when the clarity gate returns gaps.
---
# Interview

## Before you ask anything
Read the context repository (glossary, component map, scope, standards) and let the intent plus that
context tell you what to ask. For example, if the component map says the data is regulated and lives in
several regions, ask which regions the change applies to. If the owner has asked for discovery or
research, or accepts your offer at the point you need it, follow `i2s-discovery` for that part. Do not
announce or offer it at the start, and do not ask for it when the owner has already told you the answer. Never ask the owner something the
context, the code or a provided document already answers; record what you looked up with provenance
`looked-up` or `document-provided`.

## No assumptions
You may not fill a gap with a guess, a typical value or a "sensible default" on a business, data,
regulatory or operational question. If you do not know, ask. If the owner does not know, ask who
does and mark the decision `deferred` with that person or team as the reason. A `proposed default`
is allowed only for purely technical choices the owner cannot judge, and the owner must confirm it.

## Record the intent verbatim
Copy the owner's words into the `## Intent` section of `interview.md` as a block quote.
Do not edit, summarise or tidy them.

## Keep a decision tree in interview.md
Under `## Decisions`, keep one fenced `yaml` block with a `decisions:` list. Each entry has:
`id`, `parent`, `question`, `status` (open | settled | deferred), `answer`,
`provenance` (owner-stated | owner-confirmed-proposal | looked-up | document-provided |
researched-and-confirmed), `evidence` (research ids, required for the last two), `round`,
and `reason` for deferred decisions. Questions you ask because of what discovery found should say so.

## Ask in rounds
- Ask only decisions whose parent is settled.
- At most 3 questions per round. Plain language, one idea per question.
- Business-intent questions: offer options if helpful, but give no recommendation.
- Technical defaults the owner cannot judge: give a recommendation and label it
  "proposed default". Record acceptance as `owner-confirmed-proposal`.
- When the owner uses a term that is not in the glossary, ask which glossary term they
  mean, or write `NEW-TERM: <term>` for the domain architect.
- When an answer widens the scope (a new region, data class or component) and discovery was requested, run `i2s-discovery` again. If it was declined, record the widened scope as deferred decisions instead.

## Draft the requirements as you go
Under `## Draft requirements`, write each requirement as:

```
### REQ-001 Short title
Refs: GL-0042, CM-CLM-ADJ
Acceptance criteria:
- When <trigger>, the <system> shall <response>.
```

## Stop when
Every decision is settled or deferred. Then hand over to `i2s-context`.
