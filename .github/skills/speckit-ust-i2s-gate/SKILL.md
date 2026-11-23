---
name: speckit-ust-i2s-gate
description: 'Extension command: speckit.ust-i2s.gate'
compatibility: Requires spec-kit project structure with .specify/ directory
metadata:
  author: UST
  source: extension:ust-i2s
---

# Ust I2S Gate Skill

Run `i2s gate run <feature folder> --context .tools/i2s-context
--profile .tools/i2s-context/i2s.profile.yaml --github-apps` after the owner authorizes
application source inspection. This fetches only mapped source paths at immutable GitHub SHAs;
it does not clone application repositories. Report the scorecard. Do not score the requirement yourself.
If the gate fails, return the named gaps to the interview.
Run this before specification to assess the draft, and again after the spec, plan and tasks are final.
Publishing and coding-agent handoff require a current build-ready approval, not just a clarity pass.
Run from the configured client specs checkout, using the authoritative context profile. Finalize
only there with `i2s spec publish --specs-root .`; applications receive routed build issues, not copies.

