# agent-legible test log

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
