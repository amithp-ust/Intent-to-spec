---
name: i2s-discovery
description: Map upstream and downstream dependencies and data, and research external rules, for an intent. Use only when the owner has asked for it or accepted your offer, at the point in the interview where the answer is needed.
---
# Discovery

**This is on request, and it comes up inside the interview, not before it.** Never open a session by
offering it, and never batch the offer. The trigger is one of:

1. **The owner asked.** They said it themselves ("check what depends on this", "look up the rules for
   India"). Record a settled decision `OPT-DISCOVERY` or `OPT-RESEARCH` with `answer: requested`,
   provenance `owner-stated`, quoting their words in `question`. Do not ask again.
2. **The owner already supplied the facts** (a document, a list of dependent systems, the rule itself).
   Record them as `document-provided` or `owner-stated`, and give each neighbour or region its row from
   that evidence. No offer, no discovery.
3. **The interview reached something you cannot answer** from the owner's words or the context repo
   (for example: which other systems read this table; what a region requires). Ask once: "I don't have
   this yet. Shall I look it up, or can you tell me or point me to it?" If they say look it up, record
   `requested`. If they say no, record `declined`. If they will provide it, wait for it.

What each choice allows:
- `OPT-DISCOVERY: requested`: do sections 1, 2, 4 and 5, limited to what the question needs.
- `OPT-RESEARCH: requested`: do section 3. Without it, never search the web; for a region with no
  verified register entry, ask the owner to provide the document, or defer the decision.
- `OPT-DISCOVERY: declined`: read only what the owner points you to. In `## Dependency impact`, give
  each neighbour of a touched component the verdict `not-assessed` with evidence `OPT-DISCOVERY`, and
  list what that leaves unknown as deferred decisions. Do not guess the verdict.
- No decision recorded because nothing needed it: nothing to do.

The goal is that nothing in the spec rests on a guess. Everything the spec says must come from
one of these sources, and you record which one:

| Source | Provenance |
|---|---|
| The owner's own words or answers | `owner-stated` |
| The context repo, the application repos, the contracts and the standards | `looked-up` |
| A document the owner or company provided (uploaded, linked, in a wiki or repo) | `document-provided` |
| Public sources you searched and the owner confirmed | `researched-and-confirmed` |

If a fact has none of these, it is not known. Ask. Never fill the gap yourself, and never write
"assume", "probably", "likely", "TBD" or similar in the interview or spec.

## 1. Map the scope from the context first (do not ask what you can read)
1. Read `context/scope.yaml`: regions, regulated data classes, the regulation register.
2. From `context/component-map.yaml`, find every component the intent could touch. For each, note
   its `repo`, `paths`, `contracts`, `data_classes`, `regions`, `depends_on` (upstream) and the
   components that depend on it (downstream). Follow the graph two hops out; stop earlier only if
   a hop is an external system you cannot read.
3. Open the code and the contracts (API specs, event schemas, migrations, infrastructure
   definitions) in each repo involved. Look for dependencies the component map does **not**
   list: shared tables, queues, scheduled jobs, exports, config. Report each one you find to the
   owner and the domain architect as a context gap. Do not treat an undeclared dependency as absent.
4. Read the applicable standards in `context/standards/`, and note every rule that constrains this change.
5. Write what you found to `interview.md` under `## Dependency impact` (table below) and note
   the data classes, regions and standards in play.

## 2. Turn the scope into questions
The questions depend on what you found, not on a fixed list. For every dimension below that the
scope makes relevant, either find the answer in a source above or ask the owner. Ask no more than
three questions a round.

- **Which regions or tenants are affected.** If the application operates in several regions or
  holds regulated data, ask whether the change applies to all of them or some. Never default to all, or to one.
- **Regulations.** For each region in scope, check the register in `scope.yaml`.
  - A `verified` entry covers the region: cite it.
  - Otherwise ask the owner: "Do you have the regulation or policy for <region>, or should I research it?"
    - They provide it: read it and record it as `document-provided`.
    - They ask you to research: see section 3.
  - Never state what a regulation requires from memory.
- **Data.** Which data classes, how much, how sensitive, where it lives and where it may not go (residency, cross-border transfer).
- **Dependencies.** For each upstream and downstream component: what it expects of this one
  (contract, timing, format, volume) and what breaks if that changes. Ask the owner or the owning team when the code does not answer.
- **Operations.** Failure behaviour, recovery targets, who is on call, how it is monitored, cost limits, rollout and rollback.
- **Existing behaviour.** What happens today. What must not change.
- **Standards.** Anything the change would conflict with. Raise it, do not work around it.

Worked example: intent "back up the patient database". The component map says the patient
records component stores health data in five regions. Before drafting anything you ask: which
regions need the backup (all or some)? You read the retention, encryption and residency standards.
You see the analytics pipeline exports from the same database nightly, so you ask about backup
windows and restore effects on it. For each region the owner names, you check the register for
health-data and backup rules, and ask whether they will provide the regulation or want you to research it.
Recovery point and time objectives, retention, encryption keys, cross-region copy and restore
testing are each asked or sourced, never defaulted.

## 3. Research, when the owner asks you to
1. Search for the primary source: the legislation or regulator's own site first, not summaries or blogs.
   Use the web search and fetch tools available in your session. If you have none, say so and ask
   the owner to upload or link the text.
2. For each finding, add an entry to `research.md`:

   ```yaml
   research:
     - id: RES-001
       region: IN
       topic: Retention and cross-border rules for health data backups
       source: https://example.gov/act-text
       retrieved: 2026-11-02
       summary: What it says that matters to this change, in your own words, with section numbers.
       confirmed_by: D7
   ```
3. Present the finding, its source and its section numbers to the owner. Ask them to confirm it
   is the right law and that you read it correctly, and to say who in the company signs it off.
   Record their answer as a decision with `provenance: researched-and-confirmed` and `evidence: [RES-001]`.
4. If sources conflict, or the text is ambiguous or you cannot find it, do not choose. Record the
   decision as `deferred` with the reason, and tell the owner a legal or compliance review is needed.
5. A finding is not a requirement until the owner confirms it.

## 4. Record the dependency impact
In `interview.md` (the spec carries it forward), keep this table. Every upstream, downstream and
shared neighbour of every touched component needs a row. Evidence is a file path, a contract
version, a decision id or a document id, never "should be fine".

```
## Dependency impact

| Component | Direction | Verdict | Evidence |
|---|---|---|---|
| CM-EXAMPLE | downstream | no-impact | contracts/example.yaml unchanged; D4 |
```

Verdicts: `no-impact`, `compatible` (the change is additive and the contract still holds), or
`impacted-handled` (the requirement changes for it, with the requirement id in the evidence).

## 5. Record the regulatory scope
```
## Regulatory scope

Regions in scope: IN
Cited: REG-IN-01, RES-001
```
Every region in scope needs at least one verified register entry or confirmed research entry.

## Stop when
Every dimension above is sourced, answered or deferred with a reason, the dependency table is
complete, and the regions in scope each have cited, confirmed regulations. Then go to `i2s-interview`
to settle the remaining business decisions, or to `i2s-context` if none remain.
