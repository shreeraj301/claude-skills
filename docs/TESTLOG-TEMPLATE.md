# <skill-name> test log

Standard: `docs/SKILL-TESTING.md` (draft 0.6) and `docs/SKILL-TESTING-CHECKLIST.md`.

## Gate table

| Gate | Result | Evidence ID | Date | Notes |
|---|---|---|---|---|
| 0. Worth building | not run | | | |
| 1. Package | not run | | | |
| P1. Spec conformance | not run | | | |
| P2. Agent-neutral wording | not run | | | |
| P7. Script portability | not run | | | |
| 2. Instructions and ablation | not run | | | |
| 3. Triggering (30 prompts) | not run | | | |
| P4. First-sentence triggering | not run | | | |
| 4. Cold run (3 targets + smaller model) | not run | | | |
| 5. Correctness (planted, clean, lookalike, 5 held-out) | not run | | | |
| 6. Better than no-skill and cheap baseline (5 tasks) | not run | | | |
| 7. Shreeraj reviews outputs | not run | | | Needs Shreeraj |
| 8. Limits | not run | | | |
| 9. Read-only safety | not run | | | |
| 10. Cross-OS (Linux / Windows / macOS) | not run | | | Linux only on box; Windows/macOS not run |
| 11. Repeatability (3x same input) | not run | | | |
| 12. Honest and readable report | not run | | | |
| 13. Claims audit | not run | | | |
| 14. Shreeraj real-work chat | not run | | | Needs Shreeraj |
| 15. Outside users (soft) | not run | | | Needs outside users |
| P3. Execution modes | not run | | | |
| P5. Install matrix | not run | | | |
| P6. Other agent apps | not run | | | Not run live on other agents |
| D1-D8. Design track | n/a | | | Only for visual or UI skills |

## Expected-answer hashes (recorded before runs)

- `<fixture-file>`: `<sha256-prefix>`

## Run log

### Run 1: v<version> (<date>)

- **Method:**
- **Graders:** Calibrated at >=9 of 10 before scoring. Agreement logged; disagreements listed below for Shreeraj.
- **Results (counts, not percentages under 20):**
- **Spread across runs (Gate 11):**
- **Bugs found and fixed:**
- **Grader disagreements for Shreeraj:**
- **Not run / Not tested:**
