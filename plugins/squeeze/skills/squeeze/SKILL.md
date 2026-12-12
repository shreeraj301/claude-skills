---
name: squeeze
description: "Sweeps a page from 1920 to 320 px, measures overflow, overlap and clipped text, names the failing widths and likely CSS cause, and re-tests after fixes. Use for responsive layout bugs."
license: CC-BY-NC-4.0
metadata:
  author: "Shreeraj Narwade (https://shreerajnarwade.com)"
  version: "1.1.1"
---

# squeeze

Use for responsive layout bugs between common viewport sizes. The fast run samples widths; the exhaustive mode tests every integer CSS width. This is not a content, token, navigation, or WCAG conformance audit.

1. **Choose the mode.** A: browser and local code. B: read-only browser. C: no browser; run [static_scan.py](scripts/static_scan.py) on supplied CSS/HTML and mark S1–S7 not tested.
   *Done when:* Scope and capabilities are stated.
2. **Agree the target once.** Default to one page, 1920 to 320 px, 8 px steps at height 900. Do not accept cookies or sign in. Ask before hiding overlays or interacting with menus.
   *Done when:* Pages and authorized interactions are clear.
3. **Prepare the page.** Use [SWEEP-NOTES.md](references/SWEEP-NOTES.md) to settle fonts, lazy content and motion.
   *Done when:* The browser and skipped scope are recorded.
4. **Sweep.** From the project containing Playwright run node /path/to/squeeze/scripts/sweep.mjs URL --out before. Read [RULES.md](references/RULES.md).
   Use --breakpoint-aware or repeat --breakpoint PX for focused probes; use --browser webkit for a separate desktop engine run.
   *Done when:* The run has observed widths and measurements.
5. **Narrow and explain.** Review refined bounds, use --exhaustive when gaps matter, and check [CAUSES.md](references/CAUSES.md) for CSS attribution.
   *Done when:* Each hard issue has a selector, evidence, width/range and a grounded or explicitly likely cause.
6. **Stress text spacing.** Review S6 at 1440, 768 and 390 when in scope; count only new losses.
   *Done when:* Normal and stress findings are separate.
7. **Render the report.** Run [build_report.py](scripts/build_report.py) and optionally [render_sweep.py](scripts/render_sweep.py) following [REPORT-FORMAT.md](references/REPORT-FORMAT.md).
   *Done when:* The user can see the measured ranges and actual evidence.
8. **Propose fixes.** In A, show the smallest relevant diff and wait for approval. In B, show a copyable patch if source is available or a marked fix candidate. Never hide or delete content to pass.
   *Done when:* Approved edits and unexecuted suggestions are clearly separated.
9. **Prove it.** Rerun with identical settings and --compare before/squeeze.json --out after. Compare the findings, reachable inventory, and same-width evidence.
   For CI, run [gate.mjs](scripts/gate.mjs) on two same-scope reports and treat inconclusive results as unfinished, not a pass.
   *Done when:* Remaining findings, signed-off exceptions, and anything missing are explicit.
10. **Ground every claim.** State counts from JSON; put untested scope in its own section. Never invent a score or claim WCAG conformance.
    *Done when:* Another person can reproduce the measurement.

Licensed under [CC BY-NC 4.0](LICENSE). Skill by Shreeraj Narwade, shreerajnarwade.com. See [NOTICE](NOTICE).
