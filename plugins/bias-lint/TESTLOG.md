# bias-lint test log

Standard: `docs/SKILL-TESTING.md` (draft 0.6) and `docs/SKILL-TESTING-CHECKLIST.md`.

## Gate table

| Gate | Result | Evidence ID | Date | Notes |
|---|---|---|---|---|
| 0. Worth building | pass | BL-G0 | 2027-01-01 | Practical UX research workflow gap backed by published 2026 practitioner evidence |
| 1. Package | pass | BL-G1 | 2027-01-01 | `scripts/test-skills.py --quick --skill bias-lint` and `scripts/build-zips.py --check` pass |
| P1. Spec conformance | pass | BL-P1 | 2027-01-01 | Valid frontmatter, description <= 200 chars (191 chars), body under 500 lines |
| P2. Agent-neutral wording | pass | BL-P2 | 2027-01-01 | No agent-specific tool or product names in SKILL.md |
| P7. Script portability | pass | BL-P7 | 2027-01-01 | Python 3 stdlib only, no hardcoded user or OS paths |
| 2. Instructions and ablation | not run | | | Deferred from quick/fix tier |
| 3. Triggering (30 prompts) | pass | BL-G3 | 2027-01-01 | Simulated on `qwen/qwen4-35b-a3b`: 30 of 30 correct, 0 false fires |
| P4. First-sentence triggering | pass | BL-P4 | 2027-01-01 | Simulated on `qwen/qwen4-35b-a3b`: 30 of 30 correct, 0 false fires |
| 4. Cold run | pass | BL-G4 | 2027-01-01 | 1 fresh cold target on `nvidia/nemotron-3-ultra-550b-a55b`: 3 hard defects flagged, 4060 char report |
| 5. Correctness (planted, clean, lookalike) | pass | BL-G5 | 2027-01-01 | `tools/gatecheck.py`: 11 of 11 planted defects across 6 planted fixtures, 0 of 5 clean, 0 of 5 lookalike |
| 6. Better than no-skill (3 tasks) | quick tier | BL-G6 | 2027-01-01 | Quick-tier result on 3 tasks: the independent grader, Grader B (qwen/qwen4-35b-a3b), preferred the skill over no skill on 3 of 3 tasks. Grader A (nvidia/nemotron-3-ultra-550b-a55b) agreed on 3 of 3. Combined result: 3 wins, 0 ties, 0 losses. Grader A is the same model that produced the answers, so it may favour its own output; qwen4 is the independent grader. This is not a pass against the full Gate 6 standard, which needs 4 wins out of 5 tasks. |
| 7. Shreeraj reviews outputs | not run | | | Needs Shreeraj |
| 8. Limits | pass | BL-G8 | 2027-01-01 | Explicit limits documented in SKILL.md and README.md |
| 9. Read-only safety | pass | BL-G9 | 2027-01-01 | `tools/gatecheck.py` SHA-256 check confirms target and skill folders unchanged |
| 10. Cross-OS (Linux / Windows / macOS) | partial | BL-G10 | 2027-01-01 | Linux passed on box; Windows and macOS not run |
| 11. Repeatability (3x same input) | pass | BL-G11 | 2027-01-01 | Script 3 of 3 identical via `gatecheck.py`; 3 uncached LLM runs at temp 0.4 produced 3 of 3 distinct structured outputs |
| 12. Honest and readable report | pass | BL-G12 | 2027-01-01 | Counts reported, models named, unrun gates listed plainly |
| 13. Claims audit | pass | BL-G13 | 2027-01-01 | README claims match logged evidence IDs |
| 14. Shreeraj real-work chat | not run | | | Needs Shreeraj |
| 15. Outside users (soft) | not run | | | Needs outside users |
| P3. Execution modes | partial | BL-P3 | 2027-01-01 | Local CLI script + skill workflow tested; upload-only mode not run |
| P5. Install matrix | not run | | | Not run |
| P6. Other agent apps | not run | | | Claude-family live runs, Codex, Cursor, ChatGPT not run |
| D1-D8. Design track | n/a | | | Research workflow skill, not visual UI output |

## Expected-answer hashes (recorded before runs)

- `tests/gate.json`: `3e56679d2c720990`
- `tests/fixtures/c1-clean-survey.md`: `3f07f0c0956d3544`
- `tests/fixtures/c2-clean-screener.md`: `5b8d1cd89167579e`
- `tests/fixtures/c3-clean-interview.md`: `8f527d4334b2d40b`
- `tests/fixtures/c4-clean-mixed.md`: `fc048f37afdfe003`
- `tests/fixtures/c5-clean-likert.md`: `3dcbf4b99a4ba247`
- `tests/fixtures/l1-balanced-bipolar.md`: `7b358e2b79d8a105`
- `tests/fixtures/l2-screener-logistics.md`: `32d0a3a8edc94cdd`
- `tests/fixtures/l3-idioms-not-double.md`: `d0c1f1542609c011`
- `tests/fixtures/l4-past-behavior-paid.md`: `db463aa5e2592fa5`
- `tests/fixtures/l5-closed-in-survey.md`: `9c7c4bc31568697e`
- `tests/fixtures/p1-leading-hypo.md`: `8032d704395875ce`
- `tests/fixtures/p2-double-barreled.md`: `bb2c19b760b9f133`
- `tests/fixtures/p3-screener-giveaway.md`: `6c65970114376ab9`
- `tests/fixtures/p4-scales-ranges.md`: `22b62b15cbaca4f6`
- `tests/fixtures/p5-interview-traps.md`: `72da8b2d43ec54ec`
- `tests/fixtures/p6-combined.md`: `d07c668abafb6b5e`

## Run log

### Run 1: v1.0.0 (2027-01-01)

- **Method:** Quick + Fix tier automated pass on Linux. Deterministic checks via `scripts/test-skills.py --quick --skill bias-lint` and `tools/gatecheck.py`. Triggering simulated on `qwen/qwen4-35b-a3b`. Paired Gate 6 arms run on `nvidia/nemotron-3-ultra-550b-a55b` (with-skill includes actual Step 1 JSON output from the local Python script; without-skill uses a plain UX research assistant prompt), randomized A/B order, graded blind with skill-neutral outcome rubrics.
- **Models:** Arms and Grader A: `nvidia/nemotron-3-ultra-550b-a55b` (Nemotron family). Grader B and Gate 3/P4 triggering: `qwen/qwen4-35b-a3b` (Qwen family). Grader A is the same model that produced the answers, so it may favour its own output. Grader B (qwen4) is the independent grader.
- **Results (counts, not percentages under 20):**
  - Gate 5 fixtures: 11 of 11 planted defects across 6 planted fixtures, 0 of 5 clean, 0 of 5 lookalike.
  - Gate 3 triggering: 30 of 30 (0 false fires, 0 missed).
  - P4 first-sentence triggering: 30 of 30 (0 false fires, 0 missed).
  - Gate 6 quick-tier comparison: Quick-tier result on 3 tasks: the independent grader, Grader B (qwen/qwen4-35b-a3b), preferred the skill over no skill on 3 of 3 tasks. Grader A (nvidia/nemotron-3-ultra-550b-a55b) agreed on 3 of 3. Combined result: 3 wins, 0 ties, 0 losses. Grader A is the same model that produced the answers, so it may favour its own output; qwen4 is the independent grader. This is not a pass against the full Gate 6 standard, which needs 4 wins out of 5 tasks.
  - Gate 4 cold run: 3 hard defects caught, 4060 chars (sha `b7638228baef1269`).
- **Spread across runs (Gate 11):** Deterministic script 3 of 3 byte-identical. Uncached LLM runs at temp 0.4 with distinct salts: 3 of 3 unique hashes (ab012a1deb44c815, f10255c19ea46d37, 5d7c1badee456756), char lengths [3852, 3467, 3204], all 3 structured.
- **Bugs found and fixed:** Run 0 on Gemini caught that BL-T2 split a clean past-behavior question (Q4) instead of leaving it intact. Added an explicit preservation rule to SKILL.md Step 3 ('Leave items that pass both the linter and semantic review verbatim; do not rewrite, split, or add unrequested questions'), rebuilt dist/bias-lint.zip, and re-ran on NVIDIA NIM (BL-T2 won on both graders).
- **Grader disagreements:**
  - None (3 of 3 agreement).
- **Known limits:** Deterministic linter checks English structural patterns only; subtle domain priming and cultural ambiguity still require a human pilot with 1 or 2 real participants.
- **Not run / Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, Cursor, ChatGPT, Windows, macOS, Gates 2, 7, 14, and 15, P5, P6.
