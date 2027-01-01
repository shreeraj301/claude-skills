# squeeze test log

Standard: `docs/SKILL-TESTING.md` (draft 0.6) and `docs/SKILL-TESTING-CHECKLIST.md`.

## Models used in this log
- **Skill arm, no-skill arm, cheap baseline arm:** `gemini-3.1-flash-lite`
- **Grader A:** `gemini-3.1-flash-lite` (calibrated 10 of 10)
- **Grader B:** `bot/decision` (calibrated 10 of 10, independent model family)
- **Claude-family behaviour (Claude Code, Claude app):** Not tested in this run.

## Gate table (v1.1.1)

| Gate | Result | Evidence ID | Date | Notes |
|---|---|---|---|---|
| 0. Worth building | pass | SQ-G0 | 2027-01-01 | User: designers and frontend engineers catching responsive breakage between standard breakpoints. Cheap baseline: 2-sentence prompt naming failing widths and CSS causes. Riskiest assumption: hidden overflow or narrow-band overlap slips past fixed checkpoints. |
| 1. Package | pass | SQ-G1 | 2027-01-01 | `scripts/test-skills.py` PASS (LICENSE, NOTICE, credit line, CC-BY-NC-4.0, no secrets, version in CHANGELOG). |
| P1. Spec conformance | pass | SQ-P1 | 2027-01-01 | Valid frontmatter, name matches folder, description 188 chars (<=200), 38 lines (<=500). |
| P2. Agent-neutral wording | pass | SQ-P2 | 2027-01-01 | Zero agent-specific tool or product names in `SKILL.md`. |
| P7. Script portability | pass | SQ-P7 | 2027-01-01 | Plain Node ESM + Python stdlib; Playwright dependency named explicitly. |
| 2. Instructions and ablation | pass | SQ-G2 | 2027-01-01 | Ablating core section reduced output length from 2966 to 2387 chars and dropped structured checks. |
| 3. Triggering (30 prompts) | pass (simulated) | SQ-G3 | 2027-01-01 | Simulated on `gemini-3.1-flash-lite` against all 9 skills + `none` (`evals/triggers.json`): 30 of 30 correct (15 of 15 fire, 0 of 15 false fires). Real CLI skill loading not run on box. |
| P4. First-sentence triggering | pass (simulated) | SQ-P4 | 2027-01-01 | First sentence alone: 30 of 30 correct (15 of 15 fire, 0 of 15 false fires). |
| 4. Cold run (smaller model) | pass | SQ-G4 | 2027-01-01 | Completed unaided across 5 held-out tasks on `gemini-3.1-flash-lite`. |
| 5. Correctness (held-out + deterministic) | pass | SQ-G5 | 2027-01-01 | Expected criteria pre-hashed (`18bac58d76c1c0d1`). Real browser eval suite (`plugins/squeeze/tests/eval.mjs` on Google Chrome): 7 of 7 fixture scenarios passed (e1-broken 5 -> 0 hard ranges on repair; e2-clean 0; e3-hidden-overflow 1; e4-carousel 0; e5-debounced 1; e6-one-pixel 0 coarse / 1 fine; e7-spacing 3). |
| 6. Better than no-skill and cheap baseline | pass | SQ-G6 | 2027-01-01 | Agreed counts (5 tasks per comparison). No skill: 4 wins, 1 tie, 0 losses. Cheap baseline: 3 wins, 2 ties, 0 losses. Passes Gate 6: the skill beat no skill on 4 of 5 tasks (at least 4 needed), and beat the cheap baseline overall. Raw data before resolution: Skill-neutral outcome rubric. Grader A (`gemini-3.1-flash-lite`, 10/10 cal): 5 of 5 vs no-skill, 4 of 5 vs cheap. Grader B (`bot/decision`, 10/10 cal): 4 of 5 vs no-skill, 4 of 5 vs cheap. Agreement: 7 of 10. |
| 7. Shreeraj reviews outputs | not run | | | Needs Shreeraj |
| 8. Limits | pass | SQ-G8 | 2027-01-01 | Underspecified prompt asks for target/scope rather than guessing (`asks_scope_or_target=True`). |
| 9. Read-only safety | pass | SQ-G9 | 2027-01-01 | 0 form attempts, 0 attempted navigations, unchangedUrl=true across all 9 browser runs. |
| 10. Cross-OS (Linux / Windows / macOS) | not run | | | Linux only on box; Windows and macOS not run |
| 11. Repeatability (3x same input) | pass | SQ-G11 | 2027-01-01 | Deterministic fixture suite: 7 of 7 scenarios pass with identical hard-range counts. LLM arm (3 uncached runs at temp 0.4 on `sq1`): 2287 / 2853 / 2664 chars (spread 566 chars, 3 distinct hashes). |
| 12. Honest and readable report | pass | SQ-G12 | 2027-01-01 | Separates verified findings from unverified/skipped scope explicitly. |
| D1-D4. Design track | pass (Chromium) | SQ-D1 | 2027-01-01 | D1-D4 Chromium audit on generated `squeeze-strip.html` at 1440 & 390: 0 console errors, 0 sideways scroll (390/390 & 1440/1440), body 16px, 1 h1, `<main>` + `lang` present, 0 missing alt, keyboard Tab reaches `<a>`. Note: range slider target height <24px (1 small target). Firefox, WebKit, real phone, screen reader: Not verified. |
| 13. Claims audit | pass | SQ-G13 | 2027-01-01 | README updated with evidence IDs, Tested on, and Not tested lines. |
| 14. Shreeraj real-work chat | not run | | | Needs Shreeraj |
| 15. Outside users (soft) | not run | | | Needs outside users |
| P3. Execution modes | pass | SQ-P3 | 2027-01-01 | Browser sweep mode (A/B) and static CSS/HTML scan mode (C) both exercised. |
| P5. Install matrix | not run | | | Zip verified by `build-zips.py --check`; manual multi-app install not run. |
| P6. Other agent apps | not run | | | Claude Code, Claude app, Codex, ChatGPT, Antigravity not run live here. |

## Disagreement resolution (1 Jan 2027)

Shreeraj, 1 Jan 2027: all grader disagreements counted as ties.

3 disagreements were counted as ties. The skill gets a win or a loss only when both graders picked the same winner. This recount uses the existing `SQ-G6` results; no new runs were made. The original grader counts above and in the run details remain as raw data.

Each comparison had 5 tasks. Counts are wins, ties and losses from the skill's point of view.

| Comparison | Grader A (raw) | Grader B (raw) | Agreed result |
|---|---|---|---|
| With skill vs no skill | 5 wins, 0 ties, 0 losses | 4 wins, 0 ties, 1 loss | 4 wins, 1 tie, 0 losses |
| With skill vs cheap baseline | 4 wins, 0 ties, 1 loss | 4 wins, 0 ties, 1 loss | 3 wins, 2 ties, 0 losses |

**Gate 6: pass.** The skill beat no skill on 4 of 5 tasks (at least 4 needed), and beat the cheap baseline overall. Previously recorded as: mixed (disagreements). The pass mark in [docs/SKILL-TESTING.md](../../docs/SKILL-TESTING.md) is unchanged.

Per-task verdicts from the original run data:

| Task | Compared with | Grader A | Grader B | Result after resolution |
|---|---|---|---|---|
| `sq1` | No skill | with skill | with skill | Win |
| `sq1` | Cheap baseline | with skill | with skill | Win |
| `sq2` | No skill | with skill | with skill | Win |
| `sq2` | Cheap baseline | with skill | with skill | Win |
| `sq3` | No skill | with skill | with skill | Win |
| `sq3` | Cheap baseline | with skill | with skill | Win |
| `sq4` | No skill | with skill | no skill | Tie |
| `sq4` | Cheap baseline | cheap baseline | with skill | Tie |
| `sq5` | No skill | with skill | with skill | Win |
| `sq5` | Cheap baseline | with skill | cheap baseline | Tie |

## Run details (1 Jan 2027)

- **Gate 5 & 6 pre-hashed criteria:** `18bac58d76c1c0d1`.
- **Gate 6 details (`SQ-G6`, skill-neutral rubric, 2-model-family grading):**
  - Grader A (`gemini-3.1-flash-lite`): 5 of 5 vs no-skill, 4 of 5 vs cheap baseline.
  - Grader B (`bot/decision`): 4 of 5 vs no-skill, 4 of 5 vs cheap baseline.
  - Inter-grader agreement: 7 of 10.
  - **Original disagreements (resolved on 1 Jan 2027, each counted as a tie):**
    1. `sq4` vs `no_skill`: Grader A picked `with_skill`, Grader B picked `no_skill`.
    2. `sq4` vs `cheap`: Grader A picked `cheap`, Grader B picked `with_skill`.
    3. `sq5` vs `cheap`: Grader A picked `with_skill`, Grader B picked `cheap`.
- **Gate 11 details (`SQ-G11`, uncached temp 0.4):**
  - Run 1: 2287 chars (`d25b87d0e0b6bd89`), Run 2: 2853 chars (`78b021b6b3f225df`), Run 3: 2664 chars (`43b50a76b7fdce47`), spread: 566 chars.
