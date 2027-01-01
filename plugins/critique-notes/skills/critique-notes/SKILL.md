---
name: critique-notes
description: Writes specific, goal-anchored design critique notes without AI flattery, and audits critique drafts for vague praise, stage mismatches, or unanchored opinions. Use for design reviews and feedback.
license: CC-BY-NC-4.0
metadata:
  author: Shreeraj Narwade (https://shreerajnarwade.com)
  version: "1.0.0"
---

# critique-notes

Write specific, goal-anchored design critique notes with zero AI flattery, or audit an existing critique draft for vague praise, personal taste prescriptions, and fidelity-stage mismatches.

Skill by Shreeraj Narwade, shreerajnarwade.com

## When to use

- Giving async or live design critique on a wireframe, flow, prototype, or visual screen.
- Tightening a rough review or client/stakeholder feedback dump into actionable, anchored notes.
- Auditing a critique draft before posting it in a design review thread.

Do not use for writing portfolio case studies, auditing UI error copy strings, or documenting finalized design decisions.

## Workflow

Read `references/critique-protocol.md` for the Observe-Impact-Question structure, fidelity stage rules, and linter rule IDs.

### Step 1: Lock the review frame

Before writing or auditing any note, record four header fields at the top of the critique:
- `Target:` the screen, flow, or prototype being reviewed
- `User:` who is using it and in what situation
- `Goal:` the specific job the user is trying to finish
- `Stage:` one of `concept`, `wireframe`, `flow`, `visual`, or `ship-ready`

If the user did not supply the stage or user goal, infer conservatively from the artifact and mark it as `(assumed, confirm before acting)`. Never critique visual polish (colors, shadows, kerning, icon stroke) on `concept`, `wireframe`, or `flow` stages.

Done when: all four frame fields are explicit at the top of the critique.

### Step 2: Draft or rewrite notes with Observe -> Impact -> Question/Option

Every critique note must contain three explicit parts:
1. **Observe:** Name the exact UI element, screen region, or step (no vague "this feels off" or "looks messy").
2. **Impact:** Explain how that specific choice helps or hurts the stated user goal, comprehension, or constraint.
3. **Question or Option:** Ask a diagnostic question or offer 1 to 2 bounded tradeoffs rather than issuing a taste command ("Make the button blue").

Strip all empty flattery ("Looks great!", "Love this", "Super clean", "Nice job"). If something works well, state *what* element works and *why* it helps the user goal.

Sort every note into three sections:
- `## Blocking` (breaks user goal, comprehension, accessibility, or a hard constraint)
- `## Polish` (refinements; omit or keep empty on `concept`, `wireframe`, and `flow` stages)
- `## Open questions` (missing context, edge cases, or constraints to clarify with the designer)

Done when: every note has an observable anchor, user impact, and diagnostic question or bounded option, grouped by severity.

### Step 3: Lint the critique (read-only)

Save or point to the critique draft and run the deterministic linter:
```bash
python3 scripts/lint_critique.py <critique.md>
```

Fix every hard finding (`SYCOPHANTIC_PRAISE`, `VAGUE_ADJECTIVE`, `UNANCHORED_PRESCRIPTION`, `STAGE_MISMATCH`, `MISSING_STRUCTURE`, `NO_OBSERVATION_ANCHOR`) and re-run until 0 hard findings remain.

Done when: `scripts/lint_critique.py` exits with 0 hard findings.

## Guardrails

- Never invent user research data or claim "users will hate this"; frame unverified risks as hypotheses or questions.
- Never overwhelm a review with 20 minor notes; prioritize the top 3 to 6 highest-impact items.
- Never edit or overwrite the designer's original artifact files.
