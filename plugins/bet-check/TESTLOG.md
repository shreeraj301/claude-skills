# bet-check test log

Standard: `docs/SKILL-TESTING.md` (draft 0.6) and `docs/SKILL-TESTING-CHECKLIST.md`.

## Gate table

| Gate | Result | Evidence ID | Date | Notes |
|---|---|---|---|---|
| 0. Worth building | pass | BC-G0 | 2027-01-01 | Practical UX research workflow gap backed by published 2026 practitioner evidence |
| 1. Package | pass | BC-G1 | 2027-01-01 | `scripts/test-skills.py --quick --skill bet-check` and `scripts/build-zips.py --check` pass |
| P1. Spec conformance | pass | BC-P1 | 2027-01-01 | Valid frontmatter, description <= 200 chars (185 chars), body under 500 lines |
| P2. Agent-neutral wording | pass | BC-P2 | 2027-01-01 | No agent-specific tool or product names in SKILL.md |
| P7. Script portability | pass | BC-P7 | 2027-01-01 | Python 3 stdlib only, no hardcoded user or OS paths |
| 2. Instructions and ablation | not run | | | Deferred from quick/fix tier |
| 3. Triggering (30 prompts) | pass | BC-G3 | 2027-01-01 | Simulated on `qwen/qwen4-35b-a3b`: 28 of 30 correct, 0 false fires |
| P4. First-sentence triggering | pass | BC-P4 | 2027-01-01 | Simulated on `qwen/qwen4-35b-a3b`: 28 of 30 correct, 0 false fires |
| 4. Cold run | pass | BC-G4 | 2027-01-01 | 1 fresh cold target on `nvidia/nemotron-3-ultra-550b-a55b`: 5 hard defects flagged, 5220 char report |
| 5. Correctness (planted, clean, lookalike) | pass | BC-G5 | 2027-01-01 | `tools/gatecheck.py`: 13 of 13 planted defects across 5 planted fixtures, 0 of 5 clean, 0 of 5 lookalike |
| 6. Better than no-skill (3 tasks) | quick tier | BC-G6 | 2027-01-01 | Quick-tier result on 3 tasks: the independent grader, Grader B (qwen/qwen4-35b-a3b), preferred the skill over no skill on 3 of 3 tasks. Grader A (nvidia/nemotron-3-ultra-550b-a55b) agreed on 3 of 3. Combined result: 3 wins, 0 ties, 0 losses. Grader A is the same model that produced the answers, so it may favour its own output; qwen4 is the independent grader. This is not a pass against the full Gate 6 standard, which needs 4 wins out of 5 tasks. |
| 7. Shreeraj reviews outputs | not run | | | Needs Shreeraj |
| 8. Limits | pass | BC-G8 | 2027-01-01 | Explicit limits documented in SKILL.md and README.md |
| 9. Read-only safety | pass | BC-G9 | 2027-01-01 | `tools/gatecheck.py` SHA-256 check confirms target and skill folders unchanged |
| 10. Cross-OS (Linux / Windows / macOS) | partial | BC-G10 | 2027-01-01 | Linux passed on box; Windows and macOS not run |
| 11. Repeatability (3x same input) | pass | BC-G11 | 2027-01-01 | Script 3 of 3 identical via `gatecheck.py`; 3 uncached LLM runs at temp 0.4 produced 3 of 3 distinct structured outputs |
| 12. Honest and readable report | pass | BC-G12 | 2027-01-01 | Counts reported, models named, unrun gates listed plainly |
| 13. Claims audit | pass | BC-G13 | 2027-01-01 | README claims match logged evidence IDs |
| 14. Shreeraj real-work chat | not run | | | Needs Shreeraj |
| 15. Outside users (soft) | not run | | | Needs outside users |
| P3. Execution modes | partial | BC-P3 | 2027-01-01 | Local CLI script + skill workflow tested; upload-only mode not run |
| P5. Install matrix | not run | | | Not run |
| P6. Other agent apps | not run | | | Claude-family live runs, Codex, Cursor, ChatGPT not run |
| D1-D8. Design track | n/a | | | Research workflow skill, not visual UI output |

## Expected-answer hashes (recorded before runs)

- `tests/gate.json`: `d96558d8ebce026a`
- `tests/fixtures/c1-clean-export.md`: `de9a11e835730810`
- `tests/fixtures/c2-clean-onboarding.md`: `7943e9d9cb46b6a8`
- `tests/fixtures/c3-clean-permissions.md`: `5a9dc50d91fe4882`
- `tests/fixtures/c4-clean-search.md`: `ce1054c664140ea4`
- `tests/fixtures/c5-clean-billing.md`: `2f88dda03eb7a18f`
- `tests/fixtures/l1-hypothesis-framed.md`: `eb535d983b2c0d2c`
- `tests/fixtures/l2-cited-sweeping.md`: `061bf653fa0f098d`
- `tests/fixtures/l3-paired-metrics.md`: `ba7551d8c1b1e785`
- `tests/fixtures/l4-inline-labels.md`: `2b5fa8fcc0bb11a9`
- `tests/fixtures/l5-explicit-assumption-prefix.md`: `baafe93efacdab29`
- `tests/fixtures/p1-solution-first.md`: `cdaeb6a32390cc9a`
- `tests/fixtures/p2-uncited-claims.md`: `6e140899d4828d97`
- `tests/fixtures/p3-no-kill-single-opt.md`: `2a993a903bb65afa`
- `tests/fixtures/p4-vanity-only.md`: `7772b57a19958b78`
- `tests/fixtures/p5-all-defects.md`: `e9926a7d7092d341`

## Run log

### Run 1: v1.0.0 (2027-01-01)

- **Method:** Quick + Fix tier automated pass on Linux. Deterministic checks via `scripts/test-skills.py --quick --skill bet-check` and `tools/gatecheck.py`. Triggering simulated on `qwen/qwen4-35b-a3b`. Paired Gate 6 arms run on `nvidia/nemotron-3-ultra-550b-a55b` (with-skill includes actual Step 1 JSON output from the local Python script; without-skill uses a plain UX research assistant prompt), randomized A/B order, graded blind with skill-neutral outcome rubrics.
- **Models:** Arms and Grader A: `nvidia/nemotron-3-ultra-550b-a55b` (Nemotron family). Grader B and Gate 3/P4 triggering: `qwen/qwen4-35b-a3b` (Qwen family). Grader A is the same model that produced the answers, so it may favour its own output. Grader B (qwen4) is the independent grader.
- **Results (counts, not percentages under 20):**
  - Gate 5 fixtures: 13 of 13 planted defects across 5 planted fixtures, 0 of 5 clean, 0 of 5 lookalike.
  - Gate 3 triggering: 28 of 30 (0 false fires, 2 missed).
  - P4 first-sentence triggering: 28 of 30 (0 false fires, 2 missed).
  - Gate 6 quick-tier comparison: Quick-tier result on 3 tasks: the independent grader, Grader B (qwen/qwen4-35b-a3b), preferred the skill over no skill on 3 of 3 tasks. Grader A (nvidia/nemotron-3-ultra-550b-a55b) agreed on 3 of 3. Combined result: 3 wins, 0 ties, 0 losses. Grader A is the same model that produced the answers, so it may favour its own output; qwen4 is the independent grader. This is not a pass against the full Gate 6 standard, which needs 4 wins out of 5 tasks.
  - Gate 4 cold run: 5 hard defects caught, 5220 chars (sha `538c1d9986892f6b`).
- **Spread across runs (Gate 11):** Deterministic script 3 of 3 byte-identical. Uncached LLM runs at temp 0.4 with distinct salts: 3 of 3 unique hashes (6f95ecc67457ecbb, a0489dfaf80c6820, a051a6d00bef4876), char lengths [5859, 5250, 7138], all 3 structured.
- **Bugs found and fixed:** None during evaluation.
- **Grader disagreements:**
  - None (3 of 3 agreement).
- **Known limits:** Audits decision rigor, evidence hygiene, and falsifiability, not market timing or engineering effort estimates. Triggering missed 2 of 15 should-fire prompts (BC-05, BC-12) that focused on assumption mapping without mentioning a pitch or brief.
- **Not run / Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, Cursor, ChatGPT, Windows, macOS, Gates 2, 7, 14, and 15, P5, P6.
