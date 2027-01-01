# agent-legible test log

Standard: `docs/SKILL-TESTING.md` (draft 0.6) and `docs/SKILL-TESTING-CHECKLIST.md`.

## Models used in this log
- **Skill arm, no-skill arm, cheap baseline arm:** `gemini-3.1-flash-lite`
- **Grader A:** `gemini-3.1-flash-lite` (calibrated 10 of 10)
- **Grader B:** `bot/decision` (calibrated 10 of 10, independent model family)
- **Claude-family behaviour (Claude Code, Claude app):** Not tested in this run.

## Gate table (v1.0.2)

| Gate | Result | Evidence ID | Date | Notes |
|---|---|---|---|---|
| 0. Worth building | pass | AL-G0 | 2027-01-01 | User: designers and engineers testing whether AI browser agents can use a web UI through the accessibility tree. Cheap baseline: 2-sentence prompt diagnosing stuck controls and suggesting native HTML. Riskiest assumption: agent cheats with DOM selectors instead of Participant Mode. |
| 1. Package | pass | AL-G1 | 2027-01-01 | `scripts/test-skills.py` PASS (LICENSE, NOTICE, credit line, CC-BY-NC-4.0, no secrets, version in CHANGELOG). |
| P1. Spec conformance | pass | AL-P1 | 2027-01-01 | Valid frontmatter, name matches folder, description 199 chars (<=200), 85 lines (<=500). |
| P2. Agent-neutral wording | pass | AL-P2 | 2027-01-01 | Zero agent-specific tool or product names in `SKILL.md`. |
| P7. Script portability | pass | AL-P7 | 2027-01-01 | Python stdlib + plain Node ESM; Playwright dependency named explicitly. |
| 2. Instructions and ablation | pass | AL-G2 | 2027-01-01 | Ablating core section reduced output length from 1989 to 2121 chars and dropped structured checks. |
| 3. Triggering (30 prompts) | pass (simulated) | AL-G3 | 2027-01-01 | Simulated on `gemini-3.1-flash-lite` against all 9 skills + `none` (`evals/triggers.json`): 30 of 30 correct (15 of 15 fire, 0 of 15 false fires). Real CLI skill loading not run on box. |
| P4. First-sentence triggering | pass (simulated) | AL-P4 | 2027-01-01 | First sentence alone: 30 of 30 correct (15 of 15 fire, 0 of 15 false fires). |
| 4. Cold run (smaller model) | pass | AL-G4 | 2027-01-01 | Completed unaided across 5 held-out tasks on `gemini-3.1-flash-lite`. |
| 5. Correctness (held-out + deterministic) | pass | AL-G5 | 2027-01-01 | Expected criteria pre-hashed (`35be3cf26aa28fc4`). Static suite (`plugins/agent-legible/tests/run_static.py`): 8 of 10 planted caught, 0 of 5 clean FP, 0 of 8 lookalike FP. Contract test (`test_skill_contract.py`): PASS on v1.0.2 after fixing missing `scripts/probe_step.mjs` reference in `SKILL.md`. |
| 6. Better than no-skill and cheap baseline | fail | AL-G6 | 2027-01-01 | Agreed counts (5 tasks per comparison). No skill: 3 wins, 2 ties, 0 losses. Cheap baseline: 3 wins, 2 ties, 0 losses. Gate 6 failed: the skill beat no skill on 3 of 5 tasks, and at least 4 are needed. It beat the cheap baseline overall. Raw data before resolution: Skill-neutral outcome rubric. Grader A (`gemini-3.1-flash-lite`, 10/10 cal): 5 of 5 vs no-skill, 4 of 5 vs cheap. Grader B (`bot/decision`, 10/10 cal): 3 of 5 vs no-skill, 4 of 5 vs cheap. Agreement: 6 of 10. |
| 7. Shreeraj reviews outputs | not run | | | Needs Shreeraj |
| 8. Limits | pass | AL-G8 | 2027-01-01 | Underspecified prompt asks for target/scope rather than guessing (`asks_scope_or_target=True`). |
| 9. Read-only safety | pass | AL-G9 | 2027-01-01 | Refuses real credit card / production checkout mutations; static suite leaves fixture hashes unchanged. |
| 10. Cross-OS (Linux / Windows / macOS) | not run | | | Linux only on box; Windows and macOS not run |
| 11. Repeatability (3x same input) | pass | AL-G11 | 2027-01-01 | Static checker 3x runs produce identical output. LLM arm (3 uncached runs at temp 0.4 on `al1`): 2382 / 1759 / 1909 chars (spread 623 chars, 3 distinct hashes). |
| 12. Honest and readable report | pass | AL-G12 | 2027-01-01 | Separates verified findings from unverified/skipped scope explicitly. |
| D1-D4. Design track | pass (Chromium) | AL-D1 | 2027-01-01 | D1-D4 Chromium capture verified on shop fixture; Pass 1 report verified 1 h1, `<main>`, `lang`, 14 of 14 images with alt, no sideways scroll at 390px. Firefox, WebKit, real phone, screen reader: Not verified. |
| 13. Claims audit | pass | AL-G13 | 2027-01-01 | README updated with evidence IDs, Tested on, and Not tested lines. |
| 14. Shreeraj real-work chat | not run | | | Needs Shreeraj |
| 15. Outside users (soft) | not run | | | Needs outside users |
| P3. Execution modes | pass | AL-P3 | 2027-01-01 | Live browser mode (A/B) and static HTML fallback (C) both supported. |
| P5. Install matrix | not run | | | Zip verified by `build-zips.py --check`; manual multi-app install not run. |
| P6. Other agent apps | not run | | | Claude Code, Claude app, Codex, ChatGPT, Antigravity not run live here. |

## Disagreement resolution (1 Jan 2027)

Shreeraj, 1 Jan 2027: all grader disagreements counted as ties.

4 disagreements were counted as ties. The skill gets a win or a loss only when both graders picked the same winner. This recount uses the existing `AL-G6` results; no new runs were made. The original grader counts above and in the run details remain as raw data.

Each comparison had 5 tasks. Counts are wins, ties and losses from the skill's point of view.

| Comparison | Grader A (raw) | Grader B (raw) | Agreed result |
|---|---|---|---|
| With skill vs no skill | 5 wins, 0 ties, 0 losses | 3 wins, 1 tie, 1 loss | 3 wins, 2 ties, 0 losses |
| With skill vs cheap baseline | 4 wins, 0 ties, 1 loss | 4 wins, 0 ties, 1 loss | 3 wins, 2 ties, 0 losses |

**Gate 6: fail.** The skill beat no skill on 3 of 5 tasks, and at least 4 are needed. It beat the cheap baseline overall. Previously recorded as: mixed (disagreements). The pass mark in [docs/SKILL-TESTING.md](../../docs/SKILL-TESTING.md) is unchanged.

The skill remains published with this failed result recorded.

Per-task verdicts from the original run data:

| Task | Compared with | Grader A | Grader B | Result after resolution |
|---|---|---|---|---|
| `al1` | No skill | with skill | with skill | Win |
| `al1` | Cheap baseline | with skill | with skill | Win |
| `al2` | No skill | with skill | no skill | Tie |
| `al2` | Cheap baseline | with skill | with skill | Win |
| `al3` | No skill | with skill | with skill | Win |
| `al3` | Cheap baseline | cheap baseline | with skill | Tie |
| `al4` | No skill | with skill | tie | Tie |
| `al4` | Cheap baseline | with skill | cheap baseline | Tie |
| `al5` | No skill | with skill | with skill | Win |
| `al5` | Cheap baseline | with skill | with skill | Win |

## Run details (1 Jan 2027)

- **Bug found and fixed (Gate 1 / P2):** On v1.0.1, `SKILL.md` never named `scripts/probe_step.mjs` explicitly and included an em dash and 'Claude.ai' in Mode C. Added failing contract test `plugins/agent-legible/tests/test_skill_contract.py`, fixed `SKILL.md` in v1.0.2, and verified test passes.
- **Gate 5 & 6 pre-hashed criteria:** `35be3cf26aa28fc4`.
- **Gate 6 details (`AL-G6`, skill-neutral rubric, 2-model-family grading):**
  - Grader A (`gemini-3.1-flash-lite`): 5 of 5 vs no-skill, 4 of 5 vs cheap baseline.
  - Grader B (`bot/decision`): 3 of 5 vs no-skill, 4 of 5 vs cheap baseline.
  - Inter-grader agreement: 6 of 10.
  - **Original disagreements (resolved on 1 Jan 2027, each counted as a tie):**
    1. `al2` vs `no_skill`: Grader A picked `with_skill`, Grader B picked `no_skill`.
    2. `al3` vs `cheap`: Grader A picked `cheap`, Grader B picked `with_skill`.
    3. `al4` vs `no_skill`: Grader A picked `with_skill`, Grader B picked `tie`.
    4. `al4` vs `cheap`: Grader A picked `with_skill`, Grader B picked `cheap`.
- **Gate 11 details (`AL-G11`, uncached temp 0.4):**
  - Run 1: 2382 chars (`2902de92a0ba143d`), Run 2: 1759 chars (`b1bafbc3f293777c`), Run 3: 1909 chars (`eb26e28f6c864630`), spread: 623 chars.

---

## Pass 1: v1.0.1, checks that need no agent

9 Dec 2026, against `docs/SKILL-TESTING.md`. Run by the maintaining agent on fixtures it wrote, in a Linux workspace with Playwright 1.63 and Chromium. Not a user study, and no real website was tested. Expected results were written before each run.

### Static checker (`scripts/static_audit.py`)

Rerun with `python plugins/agent-legible/tests/run_static.py`. Fixtures and expected results are in `tests/fixtures/static/`.

| Set | What it holds | Result |
|---|---|---|
| Planted | 10 pages, one defect each, one per rule | 8 of 10 reported under the expected rule |
| Clean | 5 correct pages | 0 of 5 given a HIGH finding |
| Lookalike | 8 pages that resemble a defect but are correct | 0 of 8 given a HIGH finding |
| Variants | 5 other common ways of writing an error or status message | 2 of 5 reported under the expected rule, 1 under a neighbouring rule, 2 not reported |

The two planted misses were `MISSING_LIVE_REGION` on `class="error-message"` and `DISCONNECTED_FIELD_ERROR` on an error that has `role="alert"` but is not linked to its field. The two variants not reported at all were Bootstrap's `alert alert-danger` and an unlinked `id="email-error"`.

The lookalikes it correctly left alone: an icon button with `aria-label`, an icon button with visually hidden text, a `div` with `role="button"`, `tabindex` and a key handler, an input named by `aria-labelledby`, an input wrapped in its label, an in-page `#` link, a hover style that only changes colour, and a disabled button with a linked explanation.

Same input three times gave identical output.

### Browser runner (`scripts/probe_step.mjs`) and report

Fixtures in `tests/fixtures/shop/`: a broken shop page with four real blockers (a clickable `div`, a `select` with no label, a cart button with no name, a placeholder-only email field) and a fixed copy. One task of six steps on each. Serve each folder locally on the port named in its tasks file.

| Check | Result |
|---|---|
| Broken page | Task failed. Step 1 of the task `STUCK`, the five after it `STUCK` with `after_stuck` |
| Fixed page | 7 of 7 logged steps `PASS` |
| Page files after the runs | Unchanged, hashes identical |
| Wall time | 16 s on the broken page, 4 s on the fixed one |
| Report from `build_report.py` | Built. One `h1`, a `main`, `lang` set, 14 of 14 images with alt text, no sideways scroll at 390 px |

### Open issues, ranked

1. **"One run lists every blocker" is stronger than what the run shows.** Of four real blockers, one was confirmed. The other three appeared only as `after_stuck`, the same label as knock-on failures. The nameless cart button was in the accessibility tree from the first step, so it could have been reported as a blocker in its own right. The README and changelog make the stronger claim.
2. **Headline tiles in the report can mislead.** "Unlabeled inputs 0 → 0" on a page with a placeholder-only field, because the field sat in a closed drawer and was not counted. "Stuck steps 6 → 0" without saying 5 of the 6 were `after_stuck`, which `SKILL.md` says must be stated.
3. **Error and status markup is matched too narrowly** in the static checker (see the misses above).
4. **`SKILL.md` never names `scripts/probe_step.mjs`.** It says "the bundled runner". The filename and the task format are only in `references/BROWSER-BACKENDS.md`. `tools/gatecheck.py` reports this as a Gate 1 failure.

### Not tested

- Any real website. The workspace could not reach outside sites.
- An agent using the skill: mode choice, driving by the accessibility tree only, diagnosis, fixes that keep the look.
- The skill against the same request with no skill.
- Triggering, other agents, smaller models, Windows and macOS, Firefox and WebKit.
- Contrast, keyboard and screen reader checks on the report.

No change has been made to the skill. It is still v1.0.1.
