# tab-trap test log

Standard: `docs/SKILL-TESTING.md` (draft 0.6) and `docs/SKILL-TESTING-CHECKLIST.md`.

## Gate table

| Gate | Result | Evidence ID | Date | Notes |
|---|---|---|---|---|
| 0. Worth building | pass | TT-G0 | 2027-01-01 | Demand documented across GitHub issues (openai/codex#45235, anthropics/claude-code#35273), arXiv 2612.02028, r/webdev, and dev.to; fills live Tab/Shift+Tab gap missed by static axe-core linters. |
| 1. Package | pass | TT-G1 | 2027-01-01 | `scripts/test-skills.py --quick --skill tab-trap` PASS; `build-zips.py --check` PASS. |
| P1. Spec conformance | pass | TT-P1 | 2027-01-01 | Frontmatter valid, description 183 chars (<= 200), no em dashes, under 500 lines. |
| P2. Agent-neutral wording | pass | TT-P2 | 2027-01-01 | Zero agent-specific tool or product names in SKILL.md. |
| P7. Script portability | pass | TT-P7 | 2027-01-01 | Portable Node ESM script; zero hardcoded user or OS paths. |
| 2. Instructions and ablation | partial | TT-G2 | 2027-01-01 | Iterated SKILL.md after v1 lost 2 of 3 blind tasks on Gemini; added explicit output contract and made positive tabindex a Hard failure. |
| 3. Triggering (30 prompts) | pass (sim) | TT-G3 | 2027-01-01 | 30 of 30 correct (15 of 15 TP, 0 of 15 FP) across 12 skills on `nvidia/nemotron-3-ultra-550b-a55b`. |
| P4. First-sentence triggering | pass (sim) | TT-P4 | 2027-01-01 | 30 of 30 correct (15 of 15 TP, 0 of 15 FP) using first sentence only. |
| 4. Cold run | pass | TT-G4 | 2027-01-01 | Single cold run on realistic broken snippet (3,585 chars) on `nvidia/nemotron-3-ultra-550b-a55b`. |
| 5. Correctness (planted, clean, lookalike) | pass | TT-G5 | 2027-01-01 | Real Google Chrome via Playwright: 5 of 5 planted failures caught, 0 on clean, 0 on lookalike. 5 held-out live sites not run. |
| 6. Better than no-skill (3 tasks) | quick tier | TT-G6 | 2027-01-01 | Blind A/B. Quick-tier result: according to Grader A (`qwen/qwen4-35b-a3b`), the reliable grader, 3 of 3 wins, 0 ties, 0 losses against no skill. Grader B (`bot/decision`) agreed on all 3 tasks, but is unreliable: it was later found to be position-biased, picking whichever answer came second in 17 of 20 pairs in another run. Only 3 tasks were run, so this is not a full Gate 6 result under the 4-of-5 standard. |
| 7. Shreeraj reviews outputs | not run | | | Needs Shreeraj |
| 8. Limits | pass | TT-G8 | 2027-01-01 | Static fallback explicitly discloses what requires a real browser; README and SKILL.md list Not tested limits. |
| 9. Read-only safety | pass | TT-G9 | 2027-01-01 | Script only sends Tab and Shift+Tab; never clicks buttons or submits forms. |
| 10. Cross-OS (Linux / Windows / macOS) | partial | TT-G10 | 2027-01-01 | Linux only on box; Windows and macOS not run. |
| 11. Repeatability (3x same input) | pass | TT-G11 | 2027-01-01 | 3 uncached runs at temp 0.4: 3 of 3 distinct outputs (lengths 3033, 3154, 3569; spread 536 chars). |
| 12. Honest and readable report | pass | TT-G12 | 2027-01-01 | Structured 5-section output contract with evidence, diffs, verification, and Not tested section. |
| 13. Claims audit | pass | TT-G13 | 2027-01-01 | All README claims map to evidence IDs above; zero unverified claims. |
| 14. Shreeraj real-work chat | not run | | | Needs Shreeraj |
| 15. Outside users (soft) | not run | | | Needs outside users |
| P3. Execution modes | pass | TT-P3 | 2027-01-01 | Both live Chromium mode and `--static` fallback verified. |
| P5. Install matrix | not run | | | Not run |
| P6. Other agent apps | not run | | | Not run live on Claude Code, Claude app, Codex, Cursor, or ChatGPT |
| D1-D8. Design track | n/a | | | CLI/JSON audit tool (no custom HTML report UI) |

## Expected-answer hashes (recorded before runs)

- `tests/eval.mjs` EXPECTED set (broken/clean/lookalike): `aef04a69daf396cf`

## Run log

### Run 1: v1.0.0 (2027-01-01)

- **Method:** Real Google Chrome via Playwright for unit + planted/clean/lookalike browser fixtures; `nvidia/nemotron-3-ultra-550b-a55b` for arms, simulated triggering (G3, P4), cold run (G4), and repeatability (G11); blind A/B grading on 3 tasks with skill-neutral outcome rubric by two graders: Grader A (`qwen/qwen4-35b-a3b`) and Grader B (`bot/decision`).
- **Results (counts):** G3 30 of 30 (15 TP, 0 FP); P4 30 of 30 (15 TP, 0 FP); G5 5 of 5 planted, 0 clean, 0 lookalike; G6 quick-tier result, `qwen/qwen4-35b-a3b`: 3 of 3 wins, 0 ties, 0 losses (see the grader note below); G11 3 of 3 distinct outputs.
- **Spread across runs (Gate 11):** lengths 3033, 3154, 3569 chars (spread 536 chars).
- **Bugs found and fixed:**
  1. Initial `Shift+Tab` check in `tab_audit.mjs` falsely flagged `SHIFT_TAB_TRAP` on `clean.html` when forward `Tab` wrapped onto `document.body`. Fixed by verifying `activeElement` before pressing `Shift+Tab` and re-verified 0 findings on `clean.html`.
  2. Initial v1 `SKILL.md` lost 2 of 3 blind tasks on early Gemini pass because positive `tabindex > 0` was marked Review instead of Hard and output structure was underspecified. Upgraded `tab_audit.mjs` and `SKILL.md` with Hard severity for positive `tabindex` and a 5-section output contract; re-ran blind A/B and won 3 of 3 according to `qwen/qwen4-35b-a3b` (quick-tier result).
- **Grader disagreements for Shreeraj:** None.
- **Grader note (added 2027-01-02):** Quick-tier result: according to Grader A (`qwen/qwen4-35b-a3b`), the reliable grader, 3 of 3 wins, 0 ties, 0 losses against no skill. Grader B (`bot/decision`) agreed on all 3 tasks, but is unreliable: it was later found to be position-biased, picking whichever answer came second in 17 of 20 pairs in another run. Only 3 tasks were run, so this is not a full Gate 6 result under the 4-of-5 standard.
- **Not run / Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, Cursor, ChatGPT, Windows, macOS, 5 held-out live sites, Gates 7, 14, and 15, P5, P6.
