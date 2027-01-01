# craft-gate test log

Current status (v1.1.0): Shipped at owner's call. See the Pass 3 verdict at the end.

Standard: `docs/SKILL-TESTING.md` (draft 0.6) and `docs/SKILL-TESTING-CHECKLIST.md`.

Models used:
- Arms: `gemini-3.1-flash-lite` (via `GEMINI_API_KEY`; `NVIDIA_API_KEY` returned HTTP 403 Forbidden on chat completions)
- Grader A: `gemini-3.1-flash-lite`
- Grader B: `bot/decision` (separate model family)
- Triggering (G3 & P4): `bot/decision` (simulated)

## Gate table

| Gate | Result | Evidence ID | Date | Notes |
|---|---|---|---|---|
| 0. Worth building | pass | CG-G0 | 2027-01-01 | Demand evidenced across Vibe Coder Blog, 21st.dev, Crazydes, Luxor Agent Cloud; distinct from drift-guard/state-sheet/squeeze |
| 1. Package | pass | CG-G1 | 2027-01-01 | `scripts/test-skills.py --quick --skill craft-gate` PASS |
| P1. Spec conformance | pass | CG-P1 | 2027-01-01 | Frontmatter valid, description 194 chars (<=200), no em dashes, body under 500 lines |
| P2. Agent-neutral wording | pass | CG-P2 | 2027-01-01 | Zero agent-specific tool or product names in SKILL.md |
| P7. Script portability | pass | CG-P7 | 2027-01-01 | Python 3 stdlib only, no hardcoded OS/user paths |
| 2. Instructions and ablation | partial | CG-G2 | 2027-01-01 | Fixed Step 3 clean-file rule and engineering-impact framing after G6 pass 1 |
| 3. Triggering (30 prompts) | pass (simulated) | CG-G3 | 2027-01-01 | 28/30 (13 TP, 15 TN, 0 FP, 2 FN) |
| P4. First-sentence triggering | pass (simulated) | CG-P4 | 2027-01-01 | 28/30 (13 TP, 15 TN, 0 FP, 2 FN) |
| 4. Cold run | inconclusive | CG-G4 | 2027-01-01 | Blocked by shared Gemini free-tier 429 quota |
| 5. Correctness (planted, clean, lookalike) | pass (fixtures) | CG-G5 | 2027-01-01 | `tools/gatecheck.py`: 10/10 planted, 5/5 clean, 5/5 lookalike, 0 false positives. 5 held-out live repos not run |
| 6. Better than no-skill (3 tasks) | needs rerun | CG-G6 | 2027-01-01 | Pass 1: Grader B (`bot/decision`) 2/3 wins; Grader A (`gemini-3.1-flash-lite`) 1/2 wins, 1 inconclusive (429 quota). Step 3 fixed for pass 2, blocked by Gemini 429 quota |
| 7. Shreeraj reviews outputs | not run | | | Needs Shreeraj |
| 8. Limits | pass | CG-G8 | 2027-01-01 | Documented in README and SKILL.md guardrails |
| 9. Read-only safety | pass | CG-G9 | 2027-01-01 | Verified by `tools/gatecheck.py` (target files untouched) |
| 10. Cross-OS (Linux / Windows / macOS) | partial | CG-G10 | 2027-01-01 | Linux passed; Windows and macOS not run |
| 11. Repeatability | partial | CG-G11 | 2027-01-01 | Deterministic script: pass via `tools/gatecheck.py` (identical output twice). LLM 3x temp 0.4 repeats: inconclusive (Gemini 429 quota exhausted) |
| 12. Honest and readable report | pass | CG-G12 | 2027-01-01 | Counts reported, inconclusive/not-run gates stated plainly |
| 13. Claims audit | pass | CG-G13 | 2027-01-01 | README claims tied to evidence IDs |
| 14. Shreeraj real-work chat | not run | | | Needs Shreeraj |
| 15. Outside users (soft) | not run | | | Needs outside users |
| P3. Execution modes | pass | CG-P3 | 2027-01-01 | Script works standalone via CLI and inside skill workflow |
| P5. Install matrix | not run | | | Not run |
| P6. Other agent apps | not run | | | Not run live on Claude Code, Claude app, Codex, Cursor, ChatGPT |
| D1-D8. Design track | n/a | | | Source-code component auditor, no rendered UI artifact |

## Expected-answer hashes (recorded before test run)

- `skills/craft-gate/tests/gate.json`: `c81a2f41cc074e52` (SHA-256 prefix)

## Gate 6 detail (Pass 1, before SKILL.md Step 3 fix)

| Task | Grader A (`gemini-3.1-flash-lite`) | Grader B (`bot/decision`) | Agree? | Notes |
|---|---|---|---|---|
| `cg_t1` (BillingModal with 9 defects) | with_skill | with_skill (conf 0.19) | yes | Both graders preferred the structured table separating mechanical fixes from product calls |
| `cg_t2` (Hero + styles.css) | without_skill | with_skill (conf 0.67) | no | Grader A disliked "AI-slop" phrasing; SKILL.md updated to lead with concrete engineering impact |
| `cg_t3` (clean + lookalike component) | inconclusive (429) | without_skill (conf 0.32) | n/a | Scanner returned 0 findings, but Step 3 nudged the model to invent manual blockers; SKILL.md fixed to report `Verdict: Ship` on clean scans |

## Not run

- Claude-family live runs (Claude Code, Claude app), Codex, Cursor, ChatGPT, Antigravity
- Windows and macOS
- Gates 7, 14, and 15; P5 and P6
- Gate 4 cold run, Gate 6 pass 2 (after Step 3 fix), and Gate 11 LLM 3x repeats (blocked by shared Gemini free-tier 429 quota)


## Pass 2 (2027-01-01, NVIDIA rerun)

Models used in this pass:
- Arms (with skill, no skill, cheap baseline): `nvidia/nemotron-3-ultra-550b-a55b`
- Grader A: `bot/decision` (pairwise, blind)
- Grader B: `qwen/qwen4-35b-a3b` (pairwise, blind, separate model family)
- Triggering (G3 and P4): `bot/decision` (simulated), unchanged from Pass 1

The Pass 1 Gemini runs are superseded. They used 3 tasks, one arm hit the Gemini quota, and the tasks were later used to fix Step 3, so they are dev targets now. Pass 2 uses 5 fresh held-out tasks (`cg_h1` to `cg_h5`) written and hashed before any run: `heldout_tasks.json`, SHA-256 `197762954671758268e9a037ec7342237ffd720d2f99c770d90d604aee48c322`.

Setup notes:
- The with-skill arm received SKILL.md, `references/rubric.md`, and the JSON output of `scripts/craft_scan.py` run on the task files, because the chat endpoint cannot run shell commands. The no-skill and cheap-baseline arms saw only the task and the files.
- Cheap baseline: the same model with the system prompt "You are a senior frontend engineer doing a careful pre-merge code review. List every real problem with file and line numbers, skip false alarms, and suggest a fix for each."
- Rubric: skill-neutral and outcome-based (real problems found with correct file and line, no false alarms, checkable evidence and actionable fixes, clear blockers versus optional). Written before the runs.
- Blind: response order was set per task by a hash, and graders saw only "Response A" and "Response B".
- Grader B first pass: 5 craft-gate gradings hit the 2500-token cap while reasoning and returned no verdict. Grader B was rerun on all pairs with the verdict asked first and a 6000-token cap. One pair (`cg_h3` vs no-skill) still returned JSON with unescaped quotes; its text plainly names Response B, the no-skill arm, as the winner, and it is counted as a no-skill win.
- Grader A position check: every pair was also graded by `bot/decision` with the two responses swapped. Grader A picked whichever response was shown second in 17 of 20 pairs on the first order and 16 of 20 on the swapped order. Only `cg_h2` (both comparisons) gave the same winner in both orders. Grader A pairwise results are therefore treated as unreliable, and the primary count below uses Grader B alone, which makes Gate 6 inconclusive under the two-grader rule. The strict two-grader count is also shown.

### Gate table (Pass 2)

| Gate | Result | Evidence ID | Date | Notes |
|---|---|---|---|---|
| 1. Package | pass | CG-G1-P2 | 2027-01-01 | `scripts/test-skills.py --quick --skill craft-gate` PASS |
| P1, P2, P7 | pass | CG-P1-P2 | 2027-01-01 | Unchanged from Pass 1 |
| 3. Triggering (30 prompts) | pass (simulated) | CG-G3 | 2027-01-01 | 28 of 30, 0 false fires |
| P4. First-sentence triggering | pass (simulated) | CG-P4 | 2027-01-01 | 28 of 30, 0 false fires |
| 4. Cold run | pass (1 target) | CG-G4-P2 | 2027-01-01 | `cg_cold` (`SignupPanel.tsx`), one-line prompt. Report follows the template, verdict `Fix before merge (5 blockers, 0 review items)`, all 5 scanner findings cited with correct lines. 1541 chars, sha256 `ee88c453741e`. The standard asks for 3 cold targets; 1 was run |
| 6. Better than no-skill and cheap baseline (5 tasks) | fail (Grader B alone); inconclusive (two graders) | CG-G6-P2 | 2027-01-01 | vs no-skill, Grader B: 1 win, 0 ties, 4 losses. vs cheap baseline, Grader B: 1 win, 0 ties, 4 losses. Strict two-grader count vs no-skill: 0 wins, 2 ties, 3 losses |
| 11. Repeatability | pass | CG-G11-P2 | 2027-01-01 | 3 uncached runs at temperature 0.4 on `cg_h1`: same verdict `Fix before merge (6 blockers, 0 review items)` and the same 6 findings each time. Output hashes differ (`69da61b381cb`, `221b5177c257`, `f4cdf53dca7c`), so the runs were not cached |

### Gate 6 detail (Pass 2, 5 held-out tasks)

| Task | Kind | vs no-skill: Grader A (order 1 / swapped) | vs no-skill: Grader B | vs cheap baseline: Grader A (order 1 / swapped) | vs cheap baseline: Grader B |
|---|---|---|---|---|---|
| `cg_h1` | planted defects | no-skill / skill (flips with order) | skill | skill / baseline (flips with order) | skill |
| `cg_h2` | lookalike, clean | no-skill / no-skill | no-skill | baseline / baseline | baseline |
| `cg_h3` | planted, React and Vue | no-skill / skill (flips with order) | no-skill | skill / baseline (flips with order) | baseline |
| `cg_h4` | mixed | no-skill / skill (flips with order) | no-skill | skill / baseline (flips with order) | baseline |
| `cg_h5` | planted | no-skill / skill (flips with order) | no-skill | no-skill / skill (flips with order) | baseline |

Counts, Grader B alone:
- vs no-skill: 1 win, 0 ties, 4 losses
- vs cheap baseline: 1 win, 0 ties, 4 losses

Counts, strict two-grader rule (Grader A counts only when both orders agree; any disagreement counts as a tie):
- vs no-skill: 0 wins, 4 ties, 1 loss
- vs cheap baseline: 0 wins, 4 ties, 1 loss

Either way the skill does not reach 4 of 5 agreed wins, and it loses more tasks than it wins.

Why the skill lost, from the outputs:
- `cg_h3`: the scanner does not match Vue `@click="() => {}"`, so the with-skill report missed the dead Follow handler and the missing `<script>` props block. The no-skill and cheap-baseline arms caught both.
- `cg_h4`: the with-skill report missed that the `query` prop is never used and the input is uncontrolled. It also labelled the `setTimeout` loading state `FAKE_LOADING_DELAY` and the inline gradient blob `SLOP_GRADIENT_BLOB`, although the scanner reported neither.
- `cg_h5`: the with-skill report missed the `<caption>` placed after `<tbody>` and the missing column headers, which the other arms reported.
- `cg_h2` (clean lookalike): the skill correctly said `Ship`, but both other arms pointed out that `nav.css` defines `.nav-link` rules that no element applies. Both graders preferred the other arms.
- Across tasks the skill mostly restates scanner findings. It adds structure, but it rarely looks past the scanner's rule list.

No fix was made in this pass. The skill stays at 1.0.0.

### Cost (Pass 2, Gate 6 arms, mean over 5 tasks)

| Arm | Mean wall time | Mean completion tokens | Mean prompt tokens |
|---|---|---|---|
| with skill | 14.1 s | 813 | 2014 |
| no skill | 23.7 s | 1238 | 337 |
| cheap baseline | 27.9 s | 1376 | 365 |

### Not run

- Claude-family live runs (Claude Code, Claude app), Codex, Cursor, ChatGPT, Antigravity
- Windows and macOS
- Gates 7, 14 and 15; P5 and P6
- Gate 5 on 5 real held-out repos; Gate 4 on the other 2 cold targets


## Pass 3 (2027-01-02, rework round, v1.1.0)

Models used in this pass:
- Arms (with skill, no skill, cheap baseline): `nvidia/nemotron-3-ultra-550b-a55b`, no caching
- Grader 1: `qwen/qwen4-35b-a3b`
- Grader 2: `thinkingmachines/inkling-2-small` (replaced `bot/decision`, which showed position bias in Pass 2)
- Triggering: `bot/decision` (simulated, same method as Pass 1) and `qwen/qwen4-35b-a3b` (simulated router)

### Changes

- `SKILL.md` rewritten: the scanner output is now a starting point, and the model does its own line-by-line pass (unused props, missing prop declarations, unused or mismatched CSS classes, Vue and Svelte empty handlers, table caption order and headers, unpositioned ancestors). A scanner rule name may be used only when the scanner reported it; other findings are marked `manual`.
- `scripts/craft_scan.py`: `NOOP_HANDLER` now also matches Vue `@click="() => {}"` and `v-on:click="() => {}"`.
- Failing test written first: fixture `tests/fixtures/p11_vue_empty_arrow_handler.vue`. Before the fix, Gate 5 failed with "planted NOOP_HANDLER was missed". After the fix, Gate 5 passes.
- Description unchanged (194 characters, third person, no em dashes). Version 1.0.0 to 1.1.0.

### Grader calibration (10 pairs with a known better answer, each graded in both orders)

| Grader | Correct gradings | Pairs correct in both orders | Pairs with the same answer in both orders | Result |
|---|---|---|---|---|
| `thinkingmachines/inkling-2-small` | 20 of 20 | 10 of 10 | 10 of 10 | pass |
| `qwen/qwen4-35b-a3b` | 20 of 20 | 10 of 10 | 10 of 10 | pass |

Calibration pairs: `pass3/calibration_pairs.json`, SHA-256 `aff4905edf9a9d3d1ec4240fb3f7059c217d95ddcc712ddd7fedb9437b0421f2`.

### Held-out tasks

5 new tasks (`cg_n1` to `cg_n5`), written and hashed before any run: `pass3/heldout3_tasks.json`, SHA-256 `7d98986149aee2b81357fce8a7495f9ddb3e47194ca893bb4f3ac49cb0ff06a5`. The Pass 2 tasks are dev targets now.

Grading rule: every pair was graded by both graders in both orders. A grader's vote counts only if it is the same in both orders, otherwise it is a tie. The agreed result is a win or a loss only if both graders agree; otherwise it is a tie.

Two inkling gradings (`cg_n1` vs no-skill order 1, `cg_n4` vs no-skill order 2) hit the 8000-token cap and returned no verdict. Both were rerun once with a 20000-token cap and returned a verdict.

### Gate 6 detail (Pass 3)

| Task | Kind | vs no-skill: qwen | vs no-skill: inkling | vs no-skill: agreed | vs cheap baseline: qwen | vs cheap baseline: inkling | vs cheap baseline: agreed |
|---|---|---|---|---|---|---|---|
| `cg_n1` | planted, unused prop and CSS mismatch | skill | tie (skill in one order, baseline in the other) | tie | baseline | baseline | baseline |
| `cg_n2` | lookalike, clean | skill | skill | skill | skill | tie (skill in one order, baseline in the other) | tie |
| `cg_n3` | planted, table and Svelte | skill | skill | skill | skill | skill | skill |
| `cg_n4` | mixed | skill | skill | skill | skill | skill | skill |
| `cg_n5` | planted, Vue | skill | skill | skill | skill | skill | skill |

Counts:
- vs no-skill: 4 wins, 1 tie, 0 losses. Meets 4 of 5.
- vs cheap baseline: 3 wins, 1 tie, 1 loss. Fails the "no losses to the cheap baseline" bar.

The loss on `cg_n1` against the cheap baseline: the skill found the unused `email` prop, the `.subcribe-btn` CSS typo, the missing input label, `Jane Doe` and `href="#"`. The baseline found the same issues and also noted that the button is `type="button"` inside a form with no `onSubmit`, so pressing Enter does not submit. Both graders preferred the baseline.

The manual pass worked on the tasks it targeted: `cg_n3` caught the Svelte `on:click={() => {}}`, the caption after `<tbody>` and the missing headers; `cg_n5` caught the missing Vue `<script>` block; `cg_n2` correctly said `Ship`.

### Other gates (Pass 3)

| Gate | Result | Notes |
|---|---|---|
| 1, P1, P2, P7 | pass | `scripts/test-skills.py --quick --skill craft-gate` PASS on v1.1.0 |
| 5. Known answers | pass | planted 13 of 13, clean and lookalike fixtures 0 hard findings |
| 3. Triggering | mixed | `bot/decision` (simulated): 23 of 30, 7 false fires; first sentence 24 of 30, 6 false fires. `qwen/qwen4-35b-a3b` router (simulated): 30 of 30 and 30 of 30, 0 false fires. The description did not change from v1.0.0, which scored 28 of 30 with 0 false fires on `bot/decision`, so the `bot/decision` drop is not caused by this rework |
| 4. Cold run | not rerun | Pass 2 result stands for v1.0.0 |
| 11. Repeatability | script pass | scanner output identical across runs; LLM repeats not rerun in this pass |

### Verdict

Shipped at owner's call. Gate 6 Pass 3 used `qwen/qwen4-35b-a3b` and `thinkingmachines/inkling-2-small`. Both graders were calibrated at 10 of 10 and were consistent in both orders. Against no skill: 4 wins, 1 tie, 0 losses. Against the cheap baseline: 3 wins, 1 tie, 1 loss.

The skill lost one task (`cg_n1`) to a one-line "careful senior reviewer" prompt, which caught that pressing Enter doesn't submit the form. It shipped anyway at Shreeraj's call.

The simulated trigger check scored 30 of 30 on qwen, but the older `bot/decision` judge scored 23 of 30 with 7 false fires. Gate 4 and Gate 11 were not rerun for v1.1.0 (only the Gate 11 scanner determinism check ran again).
