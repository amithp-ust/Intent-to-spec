---
name: i2s-interview
description: Interview a business owner using the adapted grilling decision-tree method. Use at the start of an Intent-to-Spec session, when asked to grill me about an intent, or when the clarity gate returns gaps.
---
# Interview

## Adapted grilling method
Adapted from Matt Pocock's MIT-licensed `grilling` skill at revision
`4ae2317ddb22b046e26455e4f9c9b3aaaf62212d`:
https://github.com/mattpocock/skills/blob/4ae2317ddb22b046e26455e4f9c9b3aaaf62212d/skills/productivity/grilling/SKILL.md
Upstream `grill-me` is a shortcut to `grilling`, not a separate interview method.
Use this adaptation directly; do not invoke the unmodified upstream skill alongside it.
The client method deliberately limits round size, removes recommended business answers,
records evidence and deferrals, and requires permission for discovery and external research.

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
- Treat the decision tree as a changing frontier: only questions with settled prerequisites
  are eligible now. Recompute that frontier after every answer rather than using a fixed questionnaire.
- Ask only decisions whose parent is settled.
- At most 3 questions per round. Plain language, one idea per question.
- Number the eligible questions, ask up to three, then wait. Remaining eligible questions
  stay on the frontier for a later round; never ask a dependent question in the same round as its parent.
- Business-intent questions: offer options if helpful, but give no recommendation.
- Do not word business questions so that "yes" silently accepts an agent-selected answer.
- Technical defaults the owner cannot judge: give a recommendation and label it
  "proposed default". Record acceptance as `owner-confirmed-proposal`.
- When the owner uses a term that is not in the glossary, ask which glossary term they
  mean, or write `NEW-TERM: <term>` for the domain architect.
- When an answer widens the scope (a new region, data class or component) and discovery was requested, run `i2s-discovery` again. If it was declined, record the widened scope as deferred decisions instead.
- A fact-finding task still in progress is an unsettled prerequisite. Continue only independent
  questions while waiting; do not guess its result. Ask owners for decisions, not facts already
  available in the context or authorized evidence.
- If an answer contradicts an earlier decision, reopen that decision and affected descendants.
  Keep the earlier answer and explain the revision; do not silently erase the decision history.

## Draft the requirements as you go
Under `## Draft requirements`, write each requirement as:

```
### REQ-001 Short title
Refs: GL-0042, CM-CLM-ADJ
Acceptance criteria:
- When <trigger>, the <system> shall <response>.
```

## Stop when
The frontier is empty and every decision is settled or explicitly deferred with its owner/reason.
Summarize the agreed outcome and deferrals and ask the owner to confirm shared understanding
before handing over to `i2s-context`. Confirmation is not a gate pass or implementation approval.

## Upstream license
Retain this notice in copied skills and self-contained agent profiles.

```text
MIT License

Copyright (c) 2026 Matt Pocock

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
