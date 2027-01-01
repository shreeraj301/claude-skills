# dark-check test log

Standard: `docs/SKILL-TESTING.md` (draft 0.6) and `docs/SKILL-TESTING-CHECKLIST.md`.

## Gate table

| Gate | Result | Evidence ID | Date | Notes |
|---|---|---|---|---|
| 0. Worth building | pass | DC-G0 | 2027-01-01 | Demand documented across dev.to (dark mode text loss, bg-gray-800 token stacks, WCAG 1.4.11 borders) and GitHub issues (anthropics/claude-code#54896, kirodotdev/Kiro#7179). |
| 1. Package | pass | DC-G1 | 2027-01-01 | `scripts/test-skills.py --quick --skill dark-check` PASS; `build-zips.py --check` PASS. |
| P1. Spec conformance | pass | DC-P1 | 2027-01-01 | Frontmatter valid, description 188 chars (<= 200), no em dashes, under 500 lines. |
| P2. Agent-neutral wording | pass | DC-P2 | 2027-01-01 | Zero agent-specific tool or product names in SKILL.md. |
| P7. Script portability | pass | DC-P7 | 2027-01-01 | Portable Node ESM script; zero hardcoded user or OS paths. |
| 2. Instructions and ablation | partial | DC-G2 | 2027-01-01 | Added explicit 5-section output contract and dual-theme verification workflow after early Gemini check. |
| 3. Triggering (30 prompts) | pass (sim) | DC-G3 | 2027-01-01 | 30 of 30 correct (15 of 15 TP, 0 of 15 FP) across 12 skills on `nvidia/nemotron-3-ultra-550b-a55b`. |
| P4. First-sentence triggering | pass (sim) | DC-P4 | 2027-01-01 | 30 of 30 correct (15 of 15 TP, 0 of 15 FP) using first sentence only. |
| 4. Cold run | pass | DC-G4 | 2027-01-01 | Single cold run on broken dark-mode CSS/HTML snippet (3,901 chars) on `nvidia/nemotron-3-ultra-550b-a55b`. |
| 5. Correctness (planted, clean, lookalike) | pass | DC-G5 | 2027-01-01 | Real Google Chrome via Playwright: 4 of 4 planted failures caught (plus `regressionFromLight: true`), 0 on clean, 0 on lookalike. 5 held-out live sites not run. |
| 6. Better than no-skill (3 tasks) | quick tier | DC-G6 | 2027-01-01 | Blind A/B. Quick-tier result: according to Grader A (`qwen/qwen4-35b-a3b`), the reliable grader, 3 of 3 wins, 0 ties, 0 losses against no skill. Grader B (`bot/decision`) agreed on all 3 tasks, but is unreliable: it was later found to be position-biased, picking whichever answer came second in 17 of 20 pairs in another run. Only 3 tasks were run, so this is not a full Gate 6 result under the 4-of-5 standard. |
| 7. Shreeraj reviews outputs | not run | | | Needs Shreeraj |
| 8. Limits | pass | DC-G8 | 2027-01-01 | Discloses static fallback limits and excludes canvas/WebGL, raster logos, cross-origin iframes. |
| 9. Read-only safety | pass | DC-G9 | 2027-01-01 | Read-only dual-theme render; never clicks controls or submits forms. |
| 10. Cross-OS (Linux / Windows / macOS) | partial | DC-G10 | 2027-01-01 | Linux only on box; Windows and macOS not run. |
| 11. Repeatability (3x same input) | pass | DC-G11 | 2027-01-01 | 3 uncached runs at temp 0.4: 3 of 3 distinct outputs (lengths 2716, 3073, 2258; spread 815 chars). |
| 12. Honest and readable report | pass | DC-G12 | 2027-01-01 | Structured 5-section output contract with measured contrast, semantic token diffs, and Not tested limits. |
| 13. Claims audit | pass | DC-G13 | 2027-01-01 | All README claims map to evidence IDs above. |
| 14. Shreeraj real-work chat | not run | | | Needs Shreeraj |
| 15. Outside users (soft) | not run | | | Needs outside users |
| P3. Execution modes | pass | DC-P3 | 2027-01-01 | Both live dual-theme Chromium mode and `--static` fallback verified. |
| P5. Install matrix | not run | | | Not run |
| P6. Other agent apps | not run | | | Not run live on Claude Code, Claude app, Codex, Cursor, or ChatGPT |
| D1-D8. Design track | n/a | | | CLI/JSON audit tool (no custom HTML report UI) |

## Expected-answer hashes (recorded before runs)

- `tests/eval.mjs` EXPECTED set (broken/clean/lookalike): `212bc10be5e2f8db`

## Run log

### Run 1: v1.0.0 (2027-01-01)

- **Method:** Real Google Chrome via Playwright for unit + planted/clean/lookalike browser fixtures; `nvidia/nemotron-3-ultra-550b-a55b` for arms, simulated triggering (G3, P4), cold run (G4), and repeatability (G11); blind A/B grading on 3 tasks with skill-neutral outcome rubric by two graders: Grader A (`qwen/qwen4-35b-a3b`) and Grader B (`bot/decision`).
- **Results (counts):** G3 30 of 30 (15 TP, 0 FP); P4 30 of 30 (15 TP, 0 FP); G5 4 of 4 planted, 0 clean, 0 lookalike; G6 quick-tier result, `qwen/qwen4-35b-a3b`: 3 of 3 wins, 0 ties, 0 losses (see the grader note below); G11 3 of 3 distinct outputs.
- **Spread across runs (Gate 11):** lengths 2716, 3073, 2258 chars (spread 815 chars).
- **Bugs found and fixed:** None in the browser script; tightened `SKILL.md` output contract before the final NVIDIA run so every report explicitly includes dual-theme non-regression verification and static-fallback limits.
- **Grader disagreements for Shreeraj:** None.
- **Grader note (added 2027-01-02):** Quick-tier result: according to Grader A (`qwen/qwen4-35b-a3b`), the reliable grader, 3 of 3 wins, 0 ties, 0 losses against no skill. Grader B (`bot/decision`) agreed on all 3 tasks, but is unreliable: it was later found to be position-biased, picking whichever answer came second in 17 of 20 pairs in another run. Only 3 tasks were run, so this is not a full Gate 6 result under the 4-of-5 standard.
- **Not run / Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, Cursor, ChatGPT, Windows, macOS, 5 held-out live sites, Gates 7, 14, and 15, P5, P6.
