# critique-notes protocol and rule catalog

Reference guide for `critique-notes`.

## Hard critique defects (detected by `scripts/lint_critique.py`)

| Rule ID | What it catches | Bad example | Good rewrite |
| --- | --- | --- | --- |
| `SYCOPHANTIC_PRAISE` | Empty AI flattery or generic praise | "Looks great overall! Super clean layout." | "In the top summary card, placing total due beside the due date lets billing admins verify the amount without scrolling." |
| `VAGUE_ADJECTIVE` | Unanchored subjective words | "The sidebar feels off and looks a bit cluttered." | "Observe: The left sidebar lists 14 unlabeled icons at 16px. Impact: First-time users cannot tell Reports from Exports without hovering each one. Question: Can we group these into 4 labeled sections?" |
| `UNANCHORED_PRESCRIPTION` | Personal redesign command with no problem stated | "Make the primary button blue and move it to the left." | "Observe: The primary Save button sits on the far left while the form flows top-to-right. Impact: Users scanning the right edge miss it. Option: Align Save with the right edge of the form column, or pin a bottom bar." |
| `STAGE_MISMATCH` | Visual polish nitpicks on low-fidelity work (`concept`, `wireframe`, `flow`) | "Stage: wireframe ... adjust the drop shadow and hex color #3B82F6." | Keep wireframe feedback focused on hierarchy, sequence, copy intent, and missing steps. |
| `MISSING_STRUCTURE` | Missing frame header (`Goal:` and `Stage:`) or missing severity section (`Blocking`, `Polish`, or `Open questions`) | Unstructured wall of bullets | Include `Target:`, `User:`, `Goal:`, `Stage:` and severity headings. |
| `NO_OBSERVATION_ANCHOR` | Bullet note missing both an `Observe:` anchor and an `Impact:` link | "- Fix the onboarding." | "- **Observe:** Step 2 of onboarding asks for API keys before explaining what they unlock. **Impact:** Non-technical evaluators drop off. **Question:** Can we let users explore sample data first?" |

## Fidelity stage matrix

| Stage | What to critique | What to skip |
| --- | --- | --- |
| `concept` | Problem fit, user goal, core mental model, major tradeoffs | Layout spacing, color, typography, microcopy |
| `wireframe` / `flow` | Information hierarchy, step order, edge cases, navigation, missing states | Hex colors, shadows, gradients, border-radius, kerning, icon strokes |
| `visual` | Contrast, hierarchy, density, component consistency, brand fit | Re-litigating settled product scope without new evidence |
| `ship-ready` | Real copy, states, accessibility, responsive edges, handoff clarity | Speculative full redesigns |
