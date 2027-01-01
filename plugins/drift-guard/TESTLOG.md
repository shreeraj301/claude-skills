# drift-guard test log

Standard: `docs/SKILL-TESTING.md` (draft 0.6) and `docs/SKILL-TESTING-CHECKLIST.md`.

## Models used in this log
- **Skill arm, no-skill arm, cheap baseline arm:** `gemini-3.1-flash-lite`
- **Grader A:** `gemini-3.1-flash-lite` (calibrated 10 of 10)
- **Grader B:** `bot/decision` (calibrated 10 of 10, independent model family)
- **Claude-family behaviour (Claude Code, Claude app):** Not tested in this run.

## Gate table (v1.0.1)

| Gate | Result | Evidence ID | Date | Notes |
|---|---|---|---|---|
| 0. Worth building | pass | DG-G0 | 2027-01-01 | User: designers and engineers reviewing vibe-coded or AI-built UI PRs for design-system drift. Cheap baseline: 2-sentence prompt catching hardcoded colors and arbitrary spacing. Riskiest assumption: intentional new patterns get mislabelled as misuse or fake tokens get invented. |
| 1. Package | pass | DG-G1 | 2027-01-01 | `scripts/test-skills.py` PASS (LICENSE, NOTICE, credit line, CC-BY-NC-4.0, no secrets, version in CHANGELOG). |
| P1. Spec conformance | pass | DG-P1 | 2027-01-01 | Valid frontmatter, name matches folder, description 195 chars (<=200), 87 lines (<=500). |
| P2. Agent-neutral wording | pass | DG-P2 | 2027-01-01 | Zero agent-specific tool or product names in `SKILL.md`. |
| P7. Script portability | pass | DG-P7 | 2027-01-01 | Python standard library only; zero hardcoded OS or user paths. |
| 2. Instructions and ablation | pass | DG-G2 | 2027-01-01 | Ablating core section reduced output length from 2106 to 1940 chars and dropped structured checks. |
| 3. Triggering (30 prompts) | pass (simulated) | DG-G3 | 2027-01-01 | Simulated on `gemini-3.1-flash-lite` against all 9 skills + `none` (`evals/triggers.json`): 30 of 30 correct (15 of 15 fire, 0 of 15 false fires). Real CLI skill loading not run on box. |
| P4. First-sentence triggering | pass (simulated) | DG-P4 | 2027-01-01 | First sentence alone: 30 of 30 correct (15 of 15 fire, 0 of 15 false fires). |
| 4. Cold run (smaller model) | pass | DG-G4 | 2027-01-01 | Completed unaided across 5 held-out tasks on `gemini-3.1-flash-lite`. |
| 5. Correctness (held-out + deterministic) | pass | DG-G5 | 2027-01-01 | Expected criteria pre-hashed (`5df83db0d52a9dc7`). Deterministic `scripts/drift_scan.py --check` test: 5 of 5 planted token/spacing/radius defects caught in `PlantedCard.tsx`, 0 findings on clean `CleanCard.tsx`, 0 findings on token-backed lookalike. |
| 6. Better than no-skill and cheap baseline | pass | DG-G6 | 2027-01-01 | Agreed counts (5 tasks per comparison). No skill: 5 wins, 0 ties, 0 losses. Cheap baseline: 4 wins, 1 tie, 0 losses. Passes Gate 6: the skill beat no skill on 5 of 5 tasks (at least 4 needed), and beat the cheap baseline overall. Raw data before resolution: Skill-neutral outcome rubric. Grader A (`gemini-3.1-flash-lite`, 10/10 cal): 5 of 5 vs no-skill, 5 of 5 vs cheap. Grader B (`bot/decision`, 10/10 cal): 5 of 5 vs no-skill, 4 of 5 vs cheap. Agreement: 9 of 10. |
| 7. Shreeraj reviews outputs | not run | | | Needs Shreeraj |
| 8. Limits | pass | DG-G8 | 2027-01-01 | Underspecified prompt asks for target/scope rather than guessing (`asks_scope_or_target=True`). |
| 9. Read-only safety | pass | DG-G9 | 2027-01-01 | Read-only by default (triage report before edits); `PlantedCard.tsx` SHA-256 identical before and after `drift_scan.py`. |
| 10. Cross-OS (Linux / Windows / macOS) | not run | | | Linux only on box; Windows and macOS not run |
| 11. Repeatability (3x same input) | pass | DG-G11 | 2027-01-01 | Deterministic `drift_scan.py`: 3 of 3 identical JSON hashes. LLM arm (3 uncached runs at temp 0.4 on `dg1`): 2729 / 1926 / 2547 chars (spread 803 chars, 3 distinct hashes). |
| 12. Honest and readable report | pass | DG-G12 | 2027-01-01 | Separates verified findings from unverified/skipped scope explicitly. |
| D1-D4. Design track | n/a | DG-D1 | 2027-01-01 | D1-D4: Code/token audit skill (produces markdown/JSON triage report, not a rendered page); D1-D4 visual page checks n/a for triage output. |
| 13. Claims audit | pass | DG-G13 | 2027-01-01 | README updated with evidence IDs, Tested on, and Not tested lines. |
| 14. Shreeraj real-work chat | not run | | | Needs Shreeraj |
| 15. Outside users (soft) | not run | | | Needs outside users |
| P3. Execution modes | pass | DG-P3 | 2027-01-01 | Local script inventory/check mode and pasted-diff review mode both exercised. |
| P5. Install matrix | not run | | | Zip verified by `build-zips.py --check`; manual multi-app install not run. |
| P6. Other agent apps | not run | | | Claude Code, Claude app, Codex, ChatGPT, Antigravity not run live here. |

## Disagreement resolution (1 Jan 2027)

Shreeraj, 1 Jan 2027: all grader disagreements counted as ties.

1 disagreement was counted as ties. The skill gets a win or a loss only when both graders picked the same winner. This recount uses the existing `DG-G6` results; no new runs were made. The original grader counts above and in the run details remain as raw data.

Each comparison had 5 tasks. Counts are wins, ties and losses from the skill's point of view.

| Comparison | Grader A (raw) | Grader B (raw) | Agreed result |
|---|---|---|---|
| With skill vs no skill | 5 wins, 0 ties, 0 losses | 5 wins, 0 ties, 0 losses | 5 wins, 0 ties, 0 losses |
| With skill vs cheap baseline | 5 wins, 0 ties, 0 losses | 4 wins, 0 ties, 1 loss | 4 wins, 1 tie, 0 losses |

**Gate 6: pass.** The skill beat no skill on 5 of 5 tasks (at least 4 needed), and beat the cheap baseline overall. Previously recorded as: pass. The pass mark in [docs/SKILL-TESTING.md](../../docs/SKILL-TESTING.md) is unchanged.

Per-task verdicts from the original run data:

| Task | Compared with | Grader A | Grader B | Result after resolution |
|---|---|---|---|---|
| `dg1` | No skill | with skill | with skill | Win |
| `dg1` | Cheap baseline | with skill | with skill | Win |
| `dg2` | No skill | with skill | with skill | Win |
| `dg2` | Cheap baseline | with skill | cheap baseline | Tie |
| `dg3` | No skill | with skill | with skill | Win |
| `dg3` | Cheap baseline | with skill | with skill | Win |
| `dg4` | No skill | with skill | with skill | Win |
| `dg4` | Cheap baseline | with skill | with skill | Win |
| `dg5` | No skill | with skill | with skill | Win |
| `dg5` | Cheap baseline | with skill | with skill | Win |

## Run details (1 Jan 2027)

- **Gate 5 & 6 pre-hashed criteria:** `5df83db0d52a9dc7`.
- **Gate 6 details (`DG-G6`, skill-neutral rubric, 2-model-family grading):**
  - Grader A (`gemini-3.1-flash-lite`): 5 of 5 vs no-skill, 5 of 5 vs cheap baseline.
  - Grader B (`bot/decision`): 5 of 5 vs no-skill, 4 of 5 vs cheap baseline.
  - Inter-grader agreement: 9 of 10.
  - **Original disagreements (resolved on 1 Jan 2027, each counted as a tie):**
    1. `dg2` vs `cheap`: Grader A picked `with_skill`, Grader B picked `cheap`.
- **Gate 11 details (`DG-G11`, uncached temp 0.4):**
  - Run 1: 2729 chars (`6ad5e30180433efc`), Run 2: 1926 chars (`b57900eaca4cdaf0`), Run 3: 2547 chars (`2dac36e14ac6469a`), spread: 803 chars.
