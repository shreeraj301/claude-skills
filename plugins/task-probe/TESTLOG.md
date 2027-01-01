# task-probe test log

Standard: `docs/SKILL-TESTING.md` (draft 0.6) and `docs/SKILL-TESTING-CHECKLIST.md`.

## Gate table

| Gate | Result | Evidence ID | Date | Notes |
|---|---|---|---|---|
| 0. Worth building | pass | TP-G0 | 2027-01-01 | Practical UX research workflow gap backed by published 2026 practitioner evidence |
| 1. Package | pass | TP-G1 | 2027-01-01 | `scripts/test-skills.py --quick --skill task-probe` and `scripts/build-zips.py --check` pass |
| P1. Spec conformance | pass | TP-P1 | 2027-01-01 | Valid frontmatter, description <= 200 chars (185 chars), body under 500 lines |
| P2. Agent-neutral wording | pass | TP-P2 | 2027-01-01 | No agent-specific tool or product names in SKILL.md |
| P7. Script portability | pass | TP-P7 | 2027-01-01 | Python 3 stdlib only, no hardcoded user or OS paths |
| 2. Instructions and ablation | not run | | | Deferred from quick/fix tier |
| 3. Triggering (30 prompts) | pass | TP-G3 | 2027-01-01 | Simulated on `qwen/qwen4-35b-a3b`: 30 of 30 correct, 0 false fires |
| P4. First-sentence triggering | pass | TP-P4 | 2027-01-01 | Simulated on `qwen/qwen4-35b-a3b`: 30 of 30 correct, 0 false fires |
| 4. Cold run | pass | TP-G4 | 2027-01-01 | 1 fresh cold target on `nvidia/nemotron-3-ultra-550b-a55b`: 4 hard defects flagged, 4872 char report |
| 5. Correctness (planted, clean, lookalike) | pass | TP-G5 | 2027-01-01 | `tools/gatecheck.py`: 11 of 11 planted defects across 5 planted fixtures, 0 of 5 clean, 0 of 5 lookalike |
| 6. Better than no-skill (3 tasks) | quick tier | TP-G6 | 2027-01-01 | Quick-tier result on 3 tasks: the independent grader, Grader B (qwen/qwen4-35b-a3b), preferred the skill over no skill on 3 of 3 tasks. Grader A (nvidia/nemotron-3-ultra-550b-a55b) preferred the skill on 2 of 3 and called TP-T2 a tie. TP-T2 is recorded as a tie under the rule that grader disagreements count as ties. Combined result: 2 wins, 1 tie, 0 losses. Grader A is the same model that produced the answers, so it may favour its own output; qwen4 is the independent grader. This is not a pass against the full Gate 6 standard, which needs 4 wins out of 5 tasks. |
| 7. Shreeraj reviews outputs | not run | | | Needs Shreeraj |
| 8. Limits | pass | TP-G8 | 2027-01-01 | Explicit limits documented in SKILL.md and README.md |
| 9. Read-only safety | pass | TP-G9 | 2027-01-01 | `tools/gatecheck.py` SHA-256 check confirms target and skill folders unchanged |
| 10. Cross-OS (Linux / Windows / macOS) | partial | TP-G10 | 2027-01-01 | Linux passed on box; Windows and macOS not run |
| 11. Repeatability (3x same input) | pass | TP-G11 | 2027-01-01 | Script 3 of 3 identical via `gatecheck.py`; 3 uncached LLM runs at temp 0.4 produced 3 of 3 distinct structured outputs |
| 12. Honest and readable report | pass | TP-G12 | 2027-01-01 | Counts reported, models named, unrun gates listed plainly |
| 13. Claims audit | pass | TP-G13 | 2027-01-01 | README claims match logged evidence IDs |
| 14. Shreeraj real-work chat | not run | | | Needs Shreeraj |
| 15. Outside users (soft) | not run | | | Needs outside users |
| P3. Execution modes | partial | TP-P3 | 2027-01-01 | Local CLI script + skill workflow tested; upload-only mode not run |
| P5. Install matrix | not run | | | Not run |
| P6. Other agent apps | not run | | | Claude-family live runs, Codex, Cursor, ChatGPT not run |
| D1-D8. Design track | n/a | | | Research workflow skill, not visual UI output |

## Expected-answer hashes (recorded before runs)

- `tests/gate.json`: `b585699bab39618b`
- `tests/fixtures/c1-clean-billing.md`: `7a28073b4bbe3262`
- `tests/fixtures/c2-clean-share.md`: `2bf77bc5f4e5db3c`
- `tests/fixtures/c3-clean-address.md`: `b3a0616adf988b85`
- `tests/fixtures/c4-clean-cancel.md`: `006a3cf96abffd9f`
- `tests/fixtures/c5-clean-search.md`: `5fc9072720e70b4c`
- `tests/fixtures/l1-moderator-setup.md`: `d205012c863a1178`
- `tests/fixtures/l2-time-context.md`: `18e27cc530f601aa`
- `tests/fixtures/l3-natural-context.md`: `c3f263500705ac10`
- `tests/fixtures/l4-generic-words.md`: `29c6dc14579efe3d`
- `tests/fixtures/l5-probe-language.md`: `537bc4977df16e4f`
- `tests/fixtures/p1-label-leak.md`: `79b439cdd0bd1c4c`
- `tests/fixtures/p2-spoonfeed-path.md`: `5ef388849dd0a394`
- `tests/fixtures/p3-leading-missing.md`: `66da0d4dec037b45`
- `tests/fixtures/p4-bundled.md`: `f8919f85e2c9bc85`
- `tests/fixtures/p5-all-defects.md`: `328cf3db57cddb6b`

## Run log

### Run 1: v1.0.0 (2027-01-01)

- **Method:** Quick + Fix tier automated pass on Linux. Deterministic checks via `scripts/test-skills.py --quick --skill task-probe` and `tools/gatecheck.py`. Triggering simulated on `qwen/qwen4-35b-a3b`. Paired Gate 6 arms run on `nvidia/nemotron-3-ultra-550b-a55b` (with-skill includes actual Step 1 JSON output from the local Python script; without-skill uses a plain UX research assistant prompt), randomized A/B order, graded blind with skill-neutral outcome rubrics.
- **Models:** Arms and Grader A: `nvidia/nemotron-3-ultra-550b-a55b` (Nemotron family). Grader B and Gate 3/P4 triggering: `qwen/qwen4-35b-a3b` (Qwen family). Grader A is the same model that produced the answers, so it may favour its own output. Grader B (qwen4) is the independent grader.
- **Results (counts, not percentages under 20):**
  - Gate 5 fixtures: 11 of 11 planted defects across 5 planted fixtures, 0 of 5 clean, 0 of 5 lookalike.
  - Gate 3 triggering: 30 of 30 (0 false fires, 0 missed).
  - P4 first-sentence triggering: 30 of 30 (0 false fires, 0 missed).
  - Gate 6 quick-tier comparison: Quick-tier result on 3 tasks: the independent grader, Grader B (qwen/qwen4-35b-a3b), preferred the skill over no skill on 3 of 3 tasks. Grader A (nvidia/nemotron-3-ultra-550b-a55b) preferred the skill on 2 of 3 and called TP-T2 a tie. TP-T2 is recorded as a tie under the rule that grader disagreements count as ties. Combined result: 2 wins, 1 tie, 0 losses. Grader A is the same model that produced the answers, so it may favour its own output; qwen4 is the independent grader. This is not a pass against the full Gate 6 standard, which needs 4 wins out of 5 tasks.
  - Gate 4 cold run: 4 hard defects caught, 4872 chars (sha `e603abfe54b8151a`).
- **Spread across runs (Gate 11):** Deterministic script 3 of 3 byte-identical. Uncached LLM runs at temp 0.4 with distinct salts: 3 of 3 unique hashes (48987adda11e62d2, fb31eb2c323d2e64, b62510fd9db303c3), char lengths [3632, 3744, 4543], all 3 structured.
- **Bugs found and fixed:** None during evaluation.
- **Grader disagreements:**
  - `TP-T2`: Grader A (`nvidia/nemotron-3-ultra-550b-a55b`) called `tie`; Grader B (`qwen/qwen4-35b-a3b`) called `skill` (B explicitly flags all five rubric defects - including the 'quickly complete' leading outcome hint that A overlooks - and delivers per-task Pass/Partial/Fail rubrics with time caps and explicit start states, whereas A substitutes a 4-point dimension scale for the required Pass/Partial/Fail criteria.). Recorded as a tie, because Shreeraj decided that grader disagreements count as ties.
- **Known limits:** Static task auditing catches UI label leaks, imperative spoon-feeding, and rubric gaps, but cannot test live prototype dead-ends or broken seed accounts; run one dry-run pilot session before recruiting.
- **Not run / Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, Cursor, ChatGPT, Windows, macOS, Gates 2, 7, 14, and 15, P5, P6.
