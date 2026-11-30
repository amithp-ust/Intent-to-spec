# Genome domain context (experimental snapshot)

A pinned, read-only copy of one Genome domain, fetched through the Genome API and committed here so that
a session reads fixed content and the pull request shows exactly what was used.

- `insurance-1.0/manifest.yaml`: source calls, domain id and version, fetch time, counts and review state.
- `insurance-1.0/index.yaml`: one line per entry (id, dimension, title, node, tags). Load this first.
- `insurance-1.0/nodes/<number>-<name>.yaml`: the full entries for one process node.

## What the content is

Genome organises domain knowledge per process node as flows (E), decision variants (D), scenario
attributes (SC), agent contracts (A) and constraints (CN). In this snapshot every entry has source
`seed` and no human reviewer or release recorded in Genome. It is **proposed domain knowledge**, not
verified fact.

## Rules for using it in an Intent-to-Spec session

1. Load `index.yaml` first; open a node file only when its node or tags match the intent.
2. Use matching entries only to prepare questions and edge cases for the owner. Cite the `GN-` id in the question.
3. A Genome item never becomes a settled decision by itself. The owner confirms it, or it is deferred with an owner.
4. A `regulatory_source` in Genome is a lead to check, not a verified regulation or a research finding.
   The context repository's register stays authoritative for regions and regulations.
5. Record Genome items that were reviewed and not used under `## Genome items considered` in `interview.md`.

## Refreshing

Re-run the three read-only GET calls listed in `manifest.yaml`, regenerate the folder, and review the
diff in a pull request. Nothing refreshes automatically.
