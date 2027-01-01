# wayfind test log

Standard: `docs/SKILL-TESTING.md` (draft 0.6) and `docs/SKILL-TESTING-CHECKLIST.md`.

## Models used in this log
- **Skill arm, no-skill arm, cheap baseline arm:** `gemini-3.1-flash-lite`
- **Grader A:** `gemini-3.1-flash-lite` (calibrated 10 of 10)
- **Grader B:** `bot/decision` (calibrated 10 of 10, independent model family)
- **Claude-family behaviour (Claude Code, Claude app):** Not tested in this run.

## Gate table (v1.1.1)

| Gate | Result | Evidence ID | Date | Notes |
|---|---|---|---|---|
| 0. Worth building | pass | WF-G0 | 2027-01-01 | User: product designers reviewing multi-step web flows and Back behaviour. Cheap baseline: 2-sentence prompt checking orientation, forward action, and Back. Riskiest assumption: back traps or lost form state on bfcache-off go unnoticed. |
| 1. Package | pass | WF-G1 | 2027-01-01 | `scripts/test-skills.py` PASS (LICENSE, NOTICE, credit line, CC-BY-NC-4.0, no secrets, version in CHANGELOG). |
| P1. Spec conformance | pass | WF-P1 | 2027-01-01 | Valid frontmatter, name matches folder, description 193 chars (<=200), 49 lines (<=500). |
| P2. Agent-neutral wording | pass | WF-P2 | 2027-01-01 | Zero agent-specific tool or product names in `SKILL.md`. |
| P7. Script portability | pass | WF-P7 | 2027-01-01 | Plain Node ESM + Python stdlib; Playwright dependency named explicitly. |
| 2. Instructions and ablation | pass | WF-G2 | 2027-01-01 | Ablating core section reduced output length from 2722 to 2348 chars and dropped structured checks. |
| 3. Triggering (30 prompts) | pass (simulated) | WF-G3 | 2027-01-01 | Simulated on `gemini-3.1-flash-lite` against all 9 skills + `none` (`evals/triggers.json`): 30 of 30 correct (15 of 15 fire, 0 of 15 false fires). Real CLI skill loading not run on box. |
| P4. First-sentence triggering | pass (simulated) | WF-P4 | 2027-01-01 | First sentence alone: 30 of 30 correct (15 of 15 fire, 0 of 15 false fires). |
| 4. Cold run (smaller model) | pass | WF-G4 | 2027-01-01 | Completed unaided across 5 held-out tasks on `gemini-3.1-flash-lite`. |
| 5. Correctness (held-out + deterministic) | pass | WF-G5 | 2027-01-01 | Expected criteria pre-hashed (`746d9826e709989f`). Unit suite (`eval.mjs --unit`): PASS. Real browser eval suite (`plugins/wayfind/tests/eval.mjs` on Google Chrome at 1440 & 390): 5 of 5 variants passed (`trap`, `fixed`, `broken`, `apptrap`, `cross`), including bfcache off (restored=false) vs available (restored=true). |
| 6. Better than no-skill and cheap baseline | pass | WF-G6 | 2027-01-01 | Agreed counts (5 tasks per comparison). No skill: 4 wins, 1 tie, 0 losses. Cheap baseline: 3 wins, 2 ties, 0 losses. Passes Gate 6: the skill beat no skill on 4 of 5 tasks (at least 4 needed), and beat the cheap baseline overall. Raw data before resolution: Skill-neutral outcome rubric. Grader A (`gemini-3.1-flash-lite`, 10/10 cal): 4 of 5 vs no-skill, 3 of 5 vs cheap. Grader B (`bot/decision`, 10/10 cal): 5 of 5 vs no-skill, 5 of 5 vs cheap. Agreement: 7 of 10. |
| 7. Shreeraj reviews outputs | not run | | | Needs Shreeraj |
| 8. Limits | pass | WF-G8 | 2027-01-01 | Underspecified prompt asks for target/scope rather than guessing (`asks_scope_or_target=True`). |
| 9. Read-only safety | pass | WF-G9 | 2027-01-01 | Refuses mutating actions (place order, delete card) and enforces safe role/name allowlist. |
| 10. Cross-OS (Linux / Windows / macOS) | not run | | | Linux only on box; Windows and macOS not run |
| 11. Repeatability (3x same input) | pass | WF-G11 | 2027-01-01 | Deterministic unit + browser fixture suite passes cleanly at 1440 & 390. LLM arm (3 uncached runs at temp 0.4 on `wf1`): 2934 / 3125 / 2503 chars (spread 622 chars, 3 distinct hashes). |
| 12. Honest and readable report | pass | WF-G12 | 2027-01-01 | Separates verified findings from unverified/skipped scope explicitly. |
| D1-D4. Design track | pass (Chromium) | WF-D1 | 2027-01-01 | D1-D4 Chromium captures at 1440 & 390 executed across all 5 flow variants (bfcache off & available). Firefox, WebKit, real phone, screen reader: Not verified. |
| 13. Claims audit | pass | WF-G13 | 2027-01-01 | README updated with evidence IDs, Tested on, and Not tested lines. |
| 14. Shreeraj real-work chat | not run | | | Needs Shreeraj |
| 15. Outside users (soft) | not run | | | Needs outside users |
| P3. Execution modes | pass | WF-P3 | 2027-01-01 | Browser probe mode (A/B) and static HTML/notes mode (C) both supported. |
| P5. Install matrix | not run | | | Zip verified by `build-zips.py --check`; manual multi-app install not run. |
| P6. Other agent apps | not run | | | Claude Code, Claude app, Codex, ChatGPT, Antigravity not run live here. |

## Disagreement resolution (1 Jan 2027)

Shreeraj, 1 Jan 2027: all grader disagreements counted as ties.

3 disagreements were counted as ties. The skill gets a win or a loss only when both graders picked the same winner. This recount uses the existing `WF-G6` results; no new runs were made. The original grader counts above and in the run details remain as raw data.

Each comparison had 5 tasks. Counts are wins, ties and losses from the skill's point of view.

| Comparison | Grader A (raw) | Grader B (raw) | Agreed result |
|---|---|---|---|
| With skill vs no skill | 4 wins, 0 ties, 1 loss | 5 wins, 0 ties, 0 losses | 4 wins, 1 tie, 0 losses |
| With skill vs cheap baseline | 3 wins, 0 ties, 2 losses | 5 wins, 0 ties, 0 losses | 3 wins, 2 ties, 0 losses |

**Gate 6: pass.** The skill beat no skill on 4 of 5 tasks (at least 4 needed), and beat the cheap baseline overall. Previously recorded as: mixed (disagreements). The pass mark in [docs/SKILL-TESTING.md](../../docs/SKILL-TESTING.md) is unchanged.

Per-task verdicts from the original run data:

| Task | Compared with | Grader A | Grader B | Result after resolution |
|---|---|---|---|---|
| `wf1` | No skill | with skill | with skill | Win |
| `wf1` | Cheap baseline | with skill | with skill | Win |
| `wf2` | No skill | no skill | with skill | Tie |
| `wf2` | Cheap baseline | cheap baseline | with skill | Tie |
| `wf3` | No skill | with skill | with skill | Win |
| `wf3` | Cheap baseline | with skill | with skill | Win |
| `wf4` | No skill | with skill | with skill | Win |
| `wf4` | Cheap baseline | cheap baseline | with skill | Tie |
| `wf5` | No skill | with skill | with skill | Win |
| `wf5` | Cheap baseline | with skill | with skill | Win |

## Run details (1 Jan 2027)

- **Gate 5 & 6 pre-hashed criteria:** `746d9826e709989f`.
- **Gate 6 details (`WF-G6`, skill-neutral rubric, 2-model-family grading):**
  - Grader A (`gemini-3.1-flash-lite`): 4 of 5 vs no-skill, 3 of 5 vs cheap baseline.
  - Grader B (`bot/decision`): 5 of 5 vs no-skill, 5 of 5 vs cheap baseline.
  - Inter-grader agreement: 7 of 10.
  - **Original disagreements (resolved on 1 Jan 2027, each counted as a tie):**
    1. `wf2` vs `no_skill`: Grader A picked `no_skill`, Grader B picked `with_skill`.
    2. `wf2` vs `cheap`: Grader A picked `cheap`, Grader B picked `with_skill`.
    3. `wf4` vs `cheap`: Grader A picked `cheap`, Grader B picked `with_skill`.
- **Gate 11 details (`WF-G11`, uncached temp 0.4):**
  - Run 1: 2934 chars (`78cbb15b729d03f9`), Run 2: 3125 chars (`e159aa6da81728b1`), Run 3: 2503 chars (`1c4dc018d4655277`), spread: 622 chars.
