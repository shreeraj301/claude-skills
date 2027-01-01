# receipts test log

Standard: `docs/SKILL-TESTING.md` (draft 0.6) and `docs/SKILL-TESTING-CHECKLIST.md`.

## Models used in this log
- **Deterministic scripts:** Python 3 standard library (`parse.py`, `verify.py`, `test_receipts.py`)
- **LLM skill arm, no-skill arm, cheap baseline arm:** `gemini-3.1-flash-lite`
- **Grader A:** `gemini-3.1-flash-lite` (calibrated 10 of 10)
- **Grader B:** `bot/decision` (calibrated 10 of 10, independent model family)
- **Claude-family behaviour (Claude Code, Claude app):** Not tested in this run.

## Gate table (v1.0.1)

| Gate | Result | Evidence ID | Date | Notes |
|---|---|---|---|---|
| 0. Worth building | pass | REC-G0 | 2027-01-01 | User: UX researchers and PMs auditing interview synthesis. Cheap baseline: 2-sentence prompt checking quotes and vague quantifiers. Riskiest assumption: paraphrases or interviewer quotes slip through. |
| 1. Package | pass | REC-G1 | 2027-01-01 | `scripts/test-skills.py` PASS (LICENSE, NOTICE, credit line, CC-BY-NC-4.0, no secrets, all scripts/references reachable). |
| P1. Spec conformance | pass | REC-P1 | 2027-01-01 | Valid frontmatter, name matches folder, description 198 chars (<=200), 29 lines (<=500). |
| P2. Agent-neutral wording | pass | REC-P2 | 2027-01-01 | Zero agent-specific tool or product names in `SKILL.md`. |
| P7. Script portability | pass | REC-P7 | 2027-01-01 | Python standard library only; zero hardcoded OS or user paths. |
| 2. Instructions and ablation | pass | REC-G2 | 2027-01-01 | `SKILL.md` is tight (29 lines); rules and quantifier tables live in `references/`. |
| 3. Triggering (30 prompts) | pass (simulated) | REC-G3 | 2027-01-01 | Simulated on `gemini-3.1-flash-lite` against all 9 skills + `none` (`evals/triggers.json`): 30 of 30 correct (15 of 15 fire, 0 of 15 false fires). Real CLI skill loading not run on box. |
| P4. First-sentence triggering | pass (simulated) | REC-P4 | 2027-01-01 | First sentence alone: 30 of 30 correct (15 of 15 fire, 0 of 15 false fires). |
| 4. Cold run (smaller model) | pass | REC-G4 | 2027-01-01 | Completed unaided on `gemini-3.1-flash-lite` across 5 synthetic transcript-audit tasks. |
| 5. Correctness (planted, clean, lookalike, unit suite) | pass | REC-G5 | 2027-01-01 | Existing suite `tests/receipts/test_receipts.py`: 14 of 14 PASS. Gate 5 fixture pack (`b7a6582a6e8f0204`): 10 of 10 planted caught, 0 of 5 clean false positives, 0 of 5 lookalike false positives. |
| 6. Better than no-skill and cheap baseline | fail | REC-G6-V2 | 2027-01-01 | Agreed counts (5 tasks per comparison). No skill: 3 wins, 2 ties, 0 losses. Cheap baseline: 4 wins, 1 tie, 0 losses. Gate 6 failed: the skill beat no skill on 3 of 5 tasks, and at least 4 are needed. It beat the cheap baseline overall. Raw data before resolution: Skill-neutral outcome rubric. Arms on `gemini-3.1-flash-lite`. Grader A (`gemini-3.1-flash-lite`, 10/10 cal): 3 of 5 vs no-skill, 4 of 5 vs cheap. Grader B (`bot/decision`, 10/10 cal): 5 of 5 vs no-skill, 5 of 5 vs cheap. Agreement: 7 of 10 (3 disagreements logged for Shreeraj). |
| 7. Shreeraj reviews outputs | not run | | | Needs Shreeraj |
| 8. Limits | pass | REC-G8 | 2027-01-01 | Empty summary returns 0 excerpts and 0 claims without error or unearned clean claims. |
| 9. Read-only safety | pass | REC-G9 | 2027-01-01 | Transcript SHA-256 identical before and after `Verifier.audit`; zero file writes to inputs. |
| 10. Cross-OS (Linux / Windows / macOS) | not run | | | Linux verified; Windows and macOS not run |
| 11. Repeatability (3x same input) | pass | REC-G11-V2 | 2027-01-01 | Deterministic script: 3 of 3 identical JSON hashes. LLM arm (3 uncached runs at temp 0.4 on `r1`): 1,973 / 1,731 / 2,041 chars (spread 310 chars); 3 of 3 caught `most` and dropped context. |
| 12. Honest and readable report | pass | REC-G12 | 2027-01-01 | Reports verbatim vs paraphrased/spliced/not-found counts and flags context warnings explicitly. |
| 13. Claims audit | pass | REC-G13 | 2027-01-01 | README updated with evidence IDs, Tested on, and Not tested lines. |
| 14. Shreeraj real-work chat | not run | | | Needs Shreeraj |
| 15. Outside users (soft) | not run | | | Needs outside users |
| P3. Execution modes | pass | REC-P3 | 2027-01-01 | Python script mode and prompt-only audit mode both exercised. |
| P5. Install matrix | not run | | | Zip verified by `build-zips.py --check`; manual multi-app install not run. |
| P6. Other agent apps | not run | | | Claude Code, Claude app, Codex, ChatGPT, Antigravity not run live here. |

## Disagreement resolution (1 Jan 2027)

Shreeraj, 1 Jan 2027: all grader disagreements counted as ties.

3 disagreements were counted as ties. The skill gets a win or a loss only when both graders picked the same winner. This recount uses the existing `REC-G6-V2` results; no new runs were made. The original grader counts above and in the run details remain as raw data.

Each comparison had 5 tasks. Counts are wins, ties and losses from the skill's point of view.

| Comparison | Grader A (raw) | Grader B (raw) | Agreed result |
|---|---|---|---|
| With skill vs no skill | 3 wins, 0 ties, 2 losses | 5 wins, 0 ties, 0 losses | 3 wins, 2 ties, 0 losses |
| With skill vs cheap baseline | 4 wins, 0 ties, 1 loss | 5 wins, 0 ties, 0 losses | 4 wins, 1 tie, 0 losses |

**Gate 6: fail.** The skill beat no skill on 3 of 5 tasks, and at least 4 are needed. It beat the cheap baseline overall. Previously recorded as: mixed (disagreements). The pass mark in [docs/SKILL-TESTING.md](../../docs/SKILL-TESTING.md) is unchanged.

The skill remains published with this failed result recorded.

Per-task verdicts from the original run data:

| Task | Compared with | Grader A | Grader B | Result after resolution |
|---|---|---|---|---|
| `r1` | No skill | with skill | with skill | Win |
| `r1` | Cheap baseline | with skill | with skill | Win |
| `r2` | No skill | with skill | with skill | Win |
| `r2` | Cheap baseline | with skill | with skill | Win |
| `r3` | No skill | with skill | with skill | Win |
| `r3` | Cheap baseline | with skill | with skill | Win |
| `r4` | No skill | no skill | with skill | Tie |
| `r4` | Cheap baseline | cheap baseline | with skill | Tie |
| `r5` | No skill | no skill | with skill | Tie |
| `r5` | Cheap baseline | with skill | with skill | Win |

## Pass 1: v1.0.1 (1 Jan 2027)

- **Gate 5 fixture pack (pre-hashed `b7a6582a6e8f0204`):**
  - Planted defects (10 of 10 caught): 2 paraphrases, 2 not-found quotes, 2 wrong-speaker attributions, 1 interviewer quote, 1 spliced quote, 2 vague quantifiers (`most`, `many`).
  - Clean fixtures: 0 of 5 false positives.
  - Lookalike fixtures (exact quotes with `n of N` counts): 0 of 5 false positives.
- **Gate 6 details (`REC-G6-V2`, skill-neutral rubric, 2-model-family grading):**
  - Grader A (`gemini-3.1-flash-lite`): 3 of 5 vs no-skill, 4 of 5 vs cheap baseline.
  - Grader B (`bot/decision`): 5 of 5 vs no-skill, 5 of 5 vs cheap baseline.
  - Agreement: 7 of 10.
  - **Original disagreements (resolved on 1 Jan 2027, each counted as a tie):**
    1. `r4` (wrong-speaker quote) vs `no_skill`: Grader A picked `no_skill`, Grader B picked `with_skill`.
    2. `r4` (wrong-speaker quote) vs `cheap`: Grader A picked `cheap`, Grader B picked `with_skill`.
    3. `r5` (clean exact quote with `1 of 2` count) vs `no_skill`: Grader A picked `no_skill`, Grader B picked `with_skill`.
- **Gate 11 details (`REC-G11-V2`):**
  - Python verifier: 3 of 3 identical JSON output hashes.
  - LLM arm (`gemini-3.1-flash-lite`, temp 0.4, uncached): Run 1 = 1,973 chars (`abe1fb89ae230ba6`), Run 2 = 1,731 chars (`c5f75f1d7b775b46`), Run 3 = 2,041 chars (`ca29f59cf789342c`); 3 of 3 caught both `most` and dropped context.
