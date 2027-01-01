# handoff-set test log

Standard: `docs/SKILL-TESTING.md` (draft 0.6) and `docs/SKILL-TESTING-CHECKLIST.md`.

## Models used in this log
- **Skill arm, no-skill arm, cheap baseline arm:** `gemini-3.1-flash-lite`
- **Grader A:** `gemini-3.1-flash-lite` (calibrated 10 of 10)
- **Grader B:** `bot/decision` (calibrated 10 of 10, independent model family)
- **Claude-family behaviour (Claude Code, Claude app):** Not tested in this run.

## Gate table (v1.0.1)

| Gate | Result | Evidence ID | Date | Notes |
|---|---|---|---|---|
| 0. Worth building | pass | HS-G0 | 2027-01-01 | User: designers/builders handing coded prototypes to engineers. Cheap baseline: 2-sentence prompt listing screens, mock data, tokens, and acceptance checks. Riskiest assumption: mock data or dead buttons get handed off as real. |
| 1. Package | pass | HS-G1 | 2027-01-01 | `scripts/test-skills.py` PASS (LICENSE, NOTICE, credit line, CC-BY-NC-4.0, no secrets, version in CHANGELOG). |
| P1. Spec conformance | pass | HS-P1 | 2027-01-01 | Valid frontmatter, name matches folder, description 197 chars (<=200), 34 lines (<=500). |
| P2. Agent-neutral wording | pass | HS-P2 | 2027-01-01 | Zero agent-specific tool or product names in `SKILL.md`. |
| P7. Script portability | pass | HS-P7 | 2027-01-01 | Plain Node ESM + Python stdlib; Playwright dependency named explicitly. |
| 2. Instructions and ablation | pass | HS-G2 | 2027-01-01 | Ablating core section reduced output length from 3091 to 2620 chars and dropped structured checks. |
| 3. Triggering (30 prompts) | pass (simulated) | HS-G3 | 2027-01-01 | Simulated on `gemini-3.1-flash-lite` against all 9 skills + `none` (`evals/triggers.json`): 29 of 30 correct (14 of 15 fire, 0 of 15 false fires). Real CLI skill loading not run on box. |
| P4. First-sentence triggering | pass (simulated) | HS-P4 | 2027-01-01 | First sentence alone: 29 of 30 correct (14 of 15 fire, 0 of 15 false fires). |
| 4. Cold run (smaller model) | pass | HS-G4 | 2027-01-01 | Completed unaided across 5 held-out tasks on `gemini-3.1-flash-lite`. |
| 5. Correctness (held-out + deterministic) | pass | HS-G5 | 2027-01-01 | Expected criteria pre-hashed (`980502e98e0b3761`). Real browser eval suite (`plugins/handoff-set/tests/eval.mjs` on Google Chrome 1440 & 390): 4 state/viewport records, 2 approved interactions, 148 self-assertions (0 snags on prototype), 102 comparisons with 6 paired snags on drift, 0 writes. |
| 6. Better than no-skill and cheap baseline | fail | HS-G6 | 2027-01-01 | Agreed counts (5 tasks per comparison). No skill: 3 wins, 2 ties, 0 losses. Cheap baseline: 3 wins, 2 ties, 0 losses. Gate 6 failed: the skill beat no skill on 3 of 5 tasks, and at least 4 are needed. It beat the cheap baseline overall. Raw data before resolution: Skill-neutral outcome rubric. Grader A (`gemini-3.1-flash-lite`, 10/10 cal): 4 of 5 vs no-skill, 3 of 5 vs cheap. Grader B (`bot/decision`, 10/10 cal): 4 of 5 vs no-skill, 5 of 5 vs cheap. Agreement: 6 of 10. |
| 7. Shreeraj reviews outputs | not run | | | Needs Shreeraj |
| 8. Limits | pass | HS-G8 | 2027-01-01 | Underspecified prompt asks for target/scope rather than guessing (`asks_scope_or_target=True`). |
| 9. Read-only safety | pass | HS-G9 | 2027-01-01 | 0 writes recorded in browser eval; refuses live production admin clickthroughs without approval. |
| 10. Cross-OS (Linux / Windows / macOS) | not run | | | Linux only on box; Windows and macOS not run |
| 11. Repeatability (3x same input) | pass | HS-G11 | 2027-01-01 | Deterministic Playwright acceptance spec: 148 self-assertions, 0 snags. LLM arm (3 uncached runs at temp 0.4 on `hs1`): 2887 / 3395 / 2788 chars (spread 607 chars, 3 distinct hashes). |
| 12. Honest and readable report | pass | HS-G12 | 2027-01-01 | Separates verified findings from unverified/skipped scope explicitly. |
| 13. Claims audit | pass | HS-G13 | 2027-01-01 | README updated with evidence IDs, Tested on, and Not tested lines. |
| 14. Shreeraj real-work chat | not run | | | Needs Shreeraj |
| 15. Outside users (soft) | not run | | | Needs outside users |
| P3. Execution modes | pass | HS-P3 | 2027-01-01 | Live browser mode + static-only source inventory mode both supported. |
| P5. Install matrix | not run | | | Zip verified by `build-zips.py --check`; manual multi-app install not run. |
| P6. Other agent apps | not run | | | Claude Code, Claude app, Codex, ChatGPT, Antigravity not run live here. |

## Disagreement resolution (1 Jan 2027)

Shreeraj, 1 Jan 2027: all grader disagreements counted as ties.

4 disagreements were counted as ties. The skill gets a win or a loss only when both graders picked the same winner. This recount uses the existing `HS-G6` results; no new runs were made. The original grader counts above and in the run details remain as raw data.

Each comparison had 5 tasks. Counts are wins, ties and losses from the skill's point of view.

| Comparison | Grader A (raw) | Grader B (raw) | Agreed result |
|---|---|---|---|
| With skill vs no skill | 4 wins, 0 ties, 1 loss | 4 wins, 1 tie, 0 losses | 3 wins, 2 ties, 0 losses |
| With skill vs cheap baseline | 3 wins, 0 ties, 2 losses | 5 wins, 0 ties, 0 losses | 3 wins, 2 ties, 0 losses |

**Gate 6: fail.** The skill beat no skill on 3 of 5 tasks, and at least 4 are needed. It beat the cheap baseline overall. Previously recorded as: mixed (disagreements). The pass mark in [docs/SKILL-TESTING.md](../../docs/SKILL-TESTING.md) is unchanged.

The skill remains published with this failed result recorded.

Per-task verdicts from the original run data:

| Task | Compared with | Grader A | Grader B | Result after resolution |
|---|---|---|---|---|
| `hs1` | No skill | with skill | with skill | Win |
| `hs1` | Cheap baseline | with skill | with skill | Win |
| `hs2` | No skill | with skill | with skill | Win |
| `hs2` | Cheap baseline | with skill | with skill | Win |
| `hs3` | No skill | with skill | tie | Tie |
| `hs3` | Cheap baseline | cheap baseline | with skill | Tie |
| `hs4` | No skill | with skill | with skill | Win |
| `hs4` | Cheap baseline | with skill | with skill | Win |
| `hs5` | No skill | no skill | with skill | Tie |
| `hs5` | Cheap baseline | cheap baseline | with skill | Tie |

## Run details (1 Jan 2027)

- **Gate 5 & 6 pre-hashed criteria:** `980502e98e0b3761`.
- **Gate 6 details (`HS-G6`, skill-neutral rubric, 2-model-family grading):**
  - Grader A (`gemini-3.1-flash-lite`): 4 of 5 vs no-skill, 3 of 5 vs cheap baseline.
  - Grader B (`bot/decision`): 4 of 5 vs no-skill, 5 of 5 vs cheap baseline.
  - Inter-grader agreement: 6 of 10.
  - **Original disagreements (resolved on 1 Jan 2027, each counted as a tie):**
    1. `hs3` vs `no_skill`: Grader A picked `with_skill`, Grader B picked `tie`.
    2. `hs3` vs `cheap`: Grader A picked `cheap`, Grader B picked `with_skill`.
    3. `hs5` vs `no_skill`: Grader A picked `no_skill`, Grader B picked `with_skill`.
    4. `hs5` vs `cheap`: Grader A picked `cheap`, Grader B picked `with_skill`.
- **Gate 11 details (`HS-G11`, uncached temp 0.4):**
  - Run 1: 2887 chars (`4405b9ddf631e97f`), Run 2: 3395 chars (`2405258db91b103e`), Run 3: 2788 chars (`c73fee5274940db3`), spread: 607 chars.
