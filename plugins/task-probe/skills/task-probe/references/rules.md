# task-probe rules reference

## Deterministic rules (`scripts/audit_tasks.py`)

| Rule ID | Severity | What it catches | Lookalike exceptions (must NOT flag) |
|---|---|---|---|
| `UI_LABEL_LEAK` | hard | Task prompt uses exact UI labels listed under `UI Labels:` or menu path arrows (`Settings > Billing`) | Natural domain language ("monthly invoice", "a teammate") that does not repeat exact UI labels |
| `STEP_BY_STEP_SPOONFEED` | hard | Imperative UI verbs in task prompt ("click", "tap", "select from the dropdown", "open the menu", "navigate to") | Goal-based prompts ("Find last month's receipt") or moderator-only start state notes |
| `LEADING_OUTCOME_HINT` | hard | Telegraphs ease or expected discovery ("easily find", "quickly complete", "discover our new", "effortlessly") | Realistic time context ("You have a meeting in 5 minutes and need the latest invoice") |
| `BUNDLED_MULTI_GOAL` | hard | Multiple independent goals chained in one task ("and then also", "after that, also", "first ... then ... and finally") | Single coherent goal with 1 sentence of realistic setup context |
| `MISSING_SUCCESS_CRITERIA` | hard | Task has no observable `Success:` / `Pass:` / `Done when:` definition | Tasks that define concrete observable completion criteria |

## Study-level review checklist

1. **Order effects:** Avoid placing a guided onboarding task right before an unassisted findability task on the same menu.
2. **Concrete seed data:** Give realistic inputs (a specific teammate email, dollar amount, or date) so participants do not stall inventing fake data.
3. **Observer agreement:** Define Pass / Partial / Fail in terms of observable actions and screens reached, not self-reported confidence.
