# state-sheet test log

Standard: `docs/SKILL-TESTING.md` (draft 0.6) and `docs/SKILL-TESTING-CHECKLIST.md`.

## Models used in this log
- **Skill arm, no-skill arm, cheap baseline arm:** `gemini-3.1-flash-lite`
- **Grader A:** `gemini-3.1-flash-lite` (calibrated 10 of 10)
- **Grader B:** `bot/decision` (calibrated 10 of 10, independent model family)
- **Claude-family behaviour (Claude Code, Claude app):** Not tested in this run.

## Gate table (v1.0.1)

| Gate | Result | Evidence ID | Date | Notes |
|---|---|---|---|---|
| 0. Worth building | pass | SS-G0 | 2027-01-01 | User: product designers turning a happy-path Figma frame or screenshot into a complete pre-build state spec. Cheap baseline: 2-sentence prompt listing edge states and microcopy. Riskiest assumption: generic boilerplate states instead of screen-specific triggers and recovery paths. |
| 1. Package | pass | SS-G1 | 2027-01-01 | `scripts/test-skills.py` PASS (LICENSE, NOTICE, credit line, CC-BY-NC-4.0, no secrets, version in CHANGELOG). |
| P1. Spec conformance | pass | SS-P1 | 2027-01-01 | Valid frontmatter, name matches folder, description 199 chars (<=200), 76 lines (<=500). |
| P2. Agent-neutral wording | pass | SS-P2 | 2027-01-01 | Zero agent-specific tool or product names in `SKILL.md`. |
| P7. Script portability | n/a | SS-P7 | 2027-01-01 | Prompt/reference skill; no scripts directory. |
| 2. Instructions and ablation | pass | SS-G2 | 2027-01-01 | Ablating core section reduced output length from 3818 to 2964 chars and dropped structured checks. |
| 3. Triggering (30 prompts) | pass (simulated) | SS-G3 | 2027-01-01 | Simulated on `gemini-3.1-flash-lite` against all 9 skills + `none` (`evals/triggers.json`): 30 of 30 correct (15 of 15 fire, 0 of 15 false fires). Real CLI skill loading not run on box. |
| P4. First-sentence triggering | pass (simulated) | SS-P4 | 2027-01-01 | First sentence alone: 30 of 30 correct (15 of 15 fire, 0 of 15 false fires). |
| 4. Cold run (smaller model) | pass | SS-G4 | 2027-01-01 | Completed unaided across 5 held-out tasks on `gemini-3.1-flash-lite`. |
| 5. Correctness (held-out + deterministic) | pass | SS-G5 | 2027-01-01 | Expected criteria pre-hashed (`addbe9c46d14f2b7`). 5 held-out screen specs (Invoices table, mobile Send Money sheet, Collaborator permissions modal, read-only Analytics card, PDF upload dropzone) evaluated against pre-hashed criteria. |
| 6. Better than no-skill and cheap baseline | pass | SS-G6 | 2027-01-01 | Agreed counts (5 tasks per comparison). No skill: 4 wins, 1 tie, 0 losses. Cheap baseline: 5 wins, 0 ties, 0 losses. Passes Gate 6: the skill beat no skill on 4 of 5 tasks (at least 4 needed), and beat the cheap baseline overall. Raw data before resolution: Skill-neutral outcome rubric. Grader A (`gemini-3.1-flash-lite`, 10/10 cal): 5 of 5 vs no-skill, 5 of 5 vs cheap. Grader B (`bot/decision`, 10/10 cal): 4 of 5 vs no-skill, 5 of 5 vs cheap. Agreement: 9 of 10. |
| 7. Shreeraj reviews outputs | not run | | | Needs Shreeraj |
| 8. Limits | pass | SS-G8 | 2027-01-01 | Underspecified prompt asks for target/scope rather than guessing (`asks_scope_or_target=True`). |
| 9. Read-only safety | pass | SS-G9 | 2027-01-01 | Spec-only by default; writes no application code unless explicitly asked. |
| 10. Cross-OS (Linux / Windows / macOS) | not run | | | Linux only on box; Windows and macOS not run |
| 11. Repeatability (3x same input) | pass | SS-G11 | 2027-01-01 | LLM arm (3 uncached runs at temp 0.4 on `ss1`): 3446 / 3439 / 3411 chars (spread 35 chars, 3 distinct hashes). |
| 12. Honest and readable report | pass | SS-G12 | 2027-01-01 | Separates verified findings from unverified/skipped scope explicitly. |
| D1-D4. Design track | n/a | SS-D1 | 2027-01-01 | D1-D4: Produces structured markdown state spec & handoff table (Figma visual sheet optional when Figma MCP is connected; Figma-side rendering Not tested here). |
| 13. Claims audit | pass | SS-G13 | 2027-01-01 | README updated with evidence IDs, Tested on, and Not tested lines. |
| 14. Shreeraj real-work chat | not run | | | Needs Shreeraj |
| 15. Outside users (soft) | not run | | | Needs outside users |
| P3. Execution modes | n/a | SS-P3 | 2027-01-01 | Prompt/reference skill; needs no shell or browser. |
| P5. Install matrix | not run | | | Zip verified by `build-zips.py --check`; manual multi-app install not run. |
| P6. Other agent apps | not run | | | Claude Code, Claude app, Codex, ChatGPT, Antigravity not run live here. |

## Disagreement resolution (1 Jan 2027)

Shreeraj, 1 Jan 2027: all grader disagreements counted as ties.

1 disagreement was counted as ties. The skill gets a win or a loss only when both graders picked the same winner. This recount uses the existing `SS-G6` results; no new runs were made. The original grader counts above and in the run details remain as raw data.

Each comparison had 5 tasks. Counts are wins, ties and losses from the skill's point of view.

| Comparison | Grader A (raw) | Grader B (raw) | Agreed result |
|---|---|---|---|
| With skill vs no skill | 5 wins, 0 ties, 0 losses | 4 wins, 0 ties, 1 loss | 4 wins, 1 tie, 0 losses |
| With skill vs cheap baseline | 5 wins, 0 ties, 0 losses | 5 wins, 0 ties, 0 losses | 5 wins, 0 ties, 0 losses |

**Gate 6: pass.** The skill beat no skill on 4 of 5 tasks (at least 4 needed), and beat the cheap baseline overall. Previously recorded as: pass. The pass mark in [docs/SKILL-TESTING.md](../../docs/SKILL-TESTING.md) is unchanged.

Per-task verdicts from the original run data:

| Task | Compared with | Grader A | Grader B | Result after resolution |
|---|---|---|---|---|
| `ss1` | No skill | with skill | with skill | Win |
| `ss1` | Cheap baseline | with skill | with skill | Win |
| `ss2` | No skill | with skill | with skill | Win |
| `ss2` | Cheap baseline | with skill | with skill | Win |
| `ss3` | No skill | with skill | with skill | Win |
| `ss3` | Cheap baseline | with skill | with skill | Win |
| `ss4` | No skill | with skill | no skill | Tie |
| `ss4` | Cheap baseline | with skill | with skill | Win |
| `ss5` | No skill | with skill | with skill | Win |
| `ss5` | Cheap baseline | with skill | with skill | Win |

## Run details (1 Jan 2027)

- **Gate 5 & 6 pre-hashed criteria:** `addbe9c46d14f2b7`.
- **Gate 6 details (`SS-G6`, skill-neutral rubric, 2-model-family grading):**
  - Grader A (`gemini-3.1-flash-lite`): 5 of 5 vs no-skill, 5 of 5 vs cheap baseline.
  - Grader B (`bot/decision`): 4 of 5 vs no-skill, 5 of 5 vs cheap baseline.
  - Inter-grader agreement: 9 of 10.
  - **Original disagreements (resolved on 1 Jan 2027, each counted as a tie):**
    1. `ss4` vs `no_skill`: Grader A picked `with_skill`, Grader B picked `no_skill`.
- **Gate 11 details (`SS-G11`, uncached temp 0.4):**
  - Run 1: 3446 chars (`2001d54a5e846c17`), Run 2: 3439 chars (`3fcebc70d8599e90`), Run 3: 3411 chars (`23e801b7ba58bf81`), spread: 35 chars.
