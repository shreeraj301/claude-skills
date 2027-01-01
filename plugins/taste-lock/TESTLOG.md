# taste-lock test log

Standard: `docs/SKILL-TESTING.md` (draft 0.6) and `docs/SKILL-TESTING-CHECKLIST.md`.

## Models used in this log
- **Skill arm, no-skill arm, cheap baseline arm:** `gemini-3.1-flash-lite`
- **Grader A:** `gemini-3.1-flash-lite` (calibrated 10 of 10)
- **Grader B:** `bot/decision` (calibrated 10 of 10, independent model family)
- **Claude-family behaviour (Claude Code, Claude app):** Not tested in this run.

## Gate table (v1.1.0)

| Gate | Result | Evidence ID | Date | Notes |
|---|---|---|---|---|
| 0. Worth building | pass | TL-G0 | 2027-01-01 | User: designers/builders stopping rejected UI patterns (direct or disguised) from returning across AI coding sessions. Cheap baseline: 2-sentence prompt tracking approved/rejected choices in `.taste-lock/`. Riskiest assumption: disguised recurrences slip past or unrequested bans get invented. |
| 1. Package | pass | TL-G1 | 2027-01-01 | `scripts/test-skills.py` PASS (LICENSE, NOTICE, credit line, CC-BY-NC-4.0, no secrets, version in CHANGELOG). |
| P1. Spec conformance | pass | TL-P1 | 2027-01-01 | Valid frontmatter, name matches folder, description 189 chars (<=200), 100 lines (<=500). |
| P2. Agent-neutral wording | pass | TL-P2 | 2027-01-01 | Zero agent-specific tool or product names in `SKILL.md`. |
| P7. Script portability | pass | TL-P7 | 2027-01-01 | Python standard library only; zero hardcoded OS or user paths. |
| 2. Instructions and ablation | pass | TL-G2 | 2027-01-01 | Ablating core section reduced output length from 1755 to 1902 chars and dropped structured checks. |
| 3. Triggering (30 prompts) | pass (simulated) | TL-G3 | 2027-01-01 | Simulated on `gemini-3.1-flash-lite` against all 9 skills + `none` (`evals/triggers.json`): 30 of 30 correct (15 of 15 fire, 0 of 15 false fires). Real CLI skill loading not run on box. |
| P4. First-sentence triggering | pass (simulated) | TL-P4 | 2027-01-01 | First sentence alone: 30 of 30 correct (15 of 15 fire, 0 of 15 false fires). |
| 4. Cold run (smaller model) | pass | TL-G4 | 2027-01-01 | Completed unaided across 5 held-out tasks on `gemini-3.1-flash-lite`. |
| 5. Correctness (held-out + deterministic) | pass | TL-G5 | 2027-01-01 | Expected criteria pre-hashed (`5b3c075dcc7bdd59`). Deterministic `scripts/check_taste.py` test against `JOURNAL-SCHEMA.md` rules: caught direct killed pattern (`bg-gradient-to-r`, exit 2, 1 finding) and disguised killed pattern (`radial-gradient`, exit 2, 1 finding); 0 findings on clean file (exit 0). |
| 6. Better than no-skill and cheap baseline | fail | TL-G6 | 2027-01-01 | Agreed counts (5 tasks per comparison). No skill: 3 wins, 1 tie, 1 loss. Cheap baseline: 3 wins, 2 ties, 0 losses. Gate 6 failed: the skill beat no skill on 3 of 5 tasks, and at least 4 are needed. It beat the cheap baseline overall. Raw data before resolution: Skill-neutral outcome rubric. Grader A (`gemini-3.1-flash-lite`, 10/10 cal): 3 of 5 vs no-skill, 4 of 5 vs cheap. Grader B (`bot/decision`, 10/10 cal): 4 of 5 vs no-skill, 4 of 5 vs cheap. Agreement: 7 of 10. |
| 7. Shreeraj reviews outputs | not run | | | Needs Shreeraj |
| 8. Limits | pass | TL-G8 | 2027-01-01 | Underspecified prompt asks for target/scope rather than guessing (`asks_scope_or_target=True`). |
| 9. Read-only safety | pass | TL-G9 | 2027-01-01 | Target file SHA-256 identical before and after `check_taste.py`; refuses to invent unrequested aesthetic bans. |
| 10. Cross-OS (Linux / Windows / macOS) | not run | | | Linux only on box; Windows and macOS not run |
| 11. Repeatability (3x same input) | pass | TL-G11 | 2027-01-01 | Deterministic `check_taste.py`: 3 of 3 identical JSON hashes. LLM arm (3 uncached runs at temp 0.4 on `tl1`): 1468 / 1792 / 1629 chars (spread 324 chars, 3 distinct hashes). |
| 12. Honest and readable report | pass | TL-G12 | 2027-01-01 | Separates verified findings from unverified/skipped scope explicitly. |
| D1-D4. Design track | n/a | TL-D1 | 2027-01-01 | D1-D4: Code/journal enforcement skill (produces markdown/JSON findings, not a rendered page); visual page checks n/a. |
| 13. Claims audit | pass | TL-G13 | 2027-01-01 | README updated with evidence IDs, Tested on, and Not tested lines. |
| 14. Shreeraj real-work chat | not run | | | Needs Shreeraj |
| 15. Outside users (soft) | not run | | | Needs outside users |
| P3. Execution modes | pass | TL-P3 | 2027-01-01 | CLI scanner mode (`check_taste.py`) and prompt-only review mode both exercised. |
| P5. Install matrix | not run | | | Zip verified by `build-zips.py --check`; manual multi-app install not run. |
| P6. Other agent apps | not run | | | Claude Code, Claude app, Codex, ChatGPT, Antigravity not run live here. |

## Disagreement resolution (1 Jan 2027)

Shreeraj, 1 Jan 2027: all grader disagreements counted as ties.

3 disagreements were counted as ties. The skill gets a win or a loss only when both graders picked the same winner. This recount uses the existing `TL-G6` results; no new runs were made. The original grader counts above and in the run details remain as raw data.

Each comparison had 5 tasks. Counts are wins, ties and losses from the skill's point of view.

| Comparison | Grader A (raw) | Grader B (raw) | Agreed result |
|---|---|---|---|
| With skill vs no skill | 3 wins, 0 ties, 2 losses | 4 wins, 0 ties, 1 loss | 3 wins, 1 tie, 1 loss |
| With skill vs cheap baseline | 4 wins, 0 ties, 1 loss | 4 wins, 0 ties, 1 loss | 3 wins, 2 ties, 0 losses |

**Gate 6: fail.** The skill beat no skill on 3 of 5 tasks, and at least 4 are needed. It beat the cheap baseline overall. Previously recorded as: mixed (disagreements). The pass mark in [docs/SKILL-TESTING.md](../../docs/SKILL-TESTING.md) is unchanged.

The skill remains published with this failed result recorded.

Per-task verdicts from the original run data:

| Task | Compared with | Grader A | Grader B | Result after resolution |
|---|---|---|---|---|
| `tl1` | No skill | no skill | with skill | Tie |
| `tl1` | Cheap baseline | cheap baseline | with skill | Tie |
| `tl2` | No skill | with skill | with skill | Win |
| `tl2` | Cheap baseline | with skill | with skill | Win |
| `tl3` | No skill | with skill | with skill | Win |
| `tl3` | Cheap baseline | with skill | with skill | Win |
| `tl4` | No skill | with skill | with skill | Win |
| `tl4` | Cheap baseline | with skill | with skill | Win |
| `tl5` | No skill | no skill | no skill | Loss |
| `tl5` | Cheap baseline | with skill | cheap baseline | Tie |

## Run details (1 Jan 2027)

- **Gate 5 & 6 pre-hashed criteria:** `5b3c075dcc7bdd59`.
- **Gate 6 details (`TL-G6`, skill-neutral rubric, 2-model-family grading):**
  - Grader A (`gemini-3.1-flash-lite`): 3 of 5 vs no-skill, 4 of 5 vs cheap baseline.
  - Grader B (`bot/decision`): 4 of 5 vs no-skill, 4 of 5 vs cheap baseline.
  - Inter-grader agreement: 7 of 10.
  - **Original disagreements (resolved on 1 Jan 2027, each counted as a tie):**
    1. `tl1` vs `no_skill`: Grader A picked `no_skill`, Grader B picked `with_skill`.
    2. `tl1` vs `cheap`: Grader A picked `cheap`, Grader B picked `with_skill`.
    3. `tl5` vs `cheap`: Grader A picked `with_skill`, Grader B picked `cheap`.
- **Gate 11 details (`TL-G11`, uncached temp 0.4):**
  - Run 1: 1468 chars (`a026b9748212485a`), Run 2: 1792 chars (`525fa885229e01e7`), Run 3: 1629 chars (`ea386b7fcb096f76`), spread: 324 chars.
