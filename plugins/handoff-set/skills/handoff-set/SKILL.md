---
name: handoff-set
description: "Turns a coded prototype into a developer handoff: screens, real vs mock data, dead buttons, states, tokens and a Playwright acceptance test. Use when handing a vibe-coded prototype to engineers."
license: CC-BY-NC-4.0
metadata:
  author: "Shreeraj Narwade (https://shreerajnarwade.com)"
  version: "1.0.1"
---

# handoff-set

Make a construction set for a coded web prototype, separate what to implement from scaffolding, and turn the approved design into a replayable acceptance test. Never modify the prototype or add handoff attributes without approval.

1. **Set scope and safety.** Confirm the app root, disposable loopback server with dummy data, exact scope, and approved controls. Never test with real accounts or service credentials. Static-only mode is supported.
   *Done when:* Scope, operating mode and permissions are explicit.
2. **Inventory screens.** Run [static_inventory.py](scripts/static_inventory.py) on the selected source; read [ROUTERS.md](references/ROUTERS.md). Confirm candidate routes and links, list orphans, and do not invent URLs for dynamic routes. Use [REPORT-FORMAT.md](references/REPORT-FORMAT.md) for the manifest.
   *Done when:* Each scoped screen has a URL, purpose, entry and planned evidence.
3. **Classify data.** Check candidates in [PATTERNS.md](references/PATTERNS.md). For mocks or stubs, record a type, harmless sample, using screens and endpoint or decision.
   *Done when:* RAW source labels have been reviewed and actual REAL, MOCK and STUB classifications recorded.
4. **Audit declared controls.** Use [inventory.mjs](scripts/inventory.mjs) to capture the baseline; use [clickthrough.mjs](scripts/clickthrough.mjs) for interaction-only evidence. A blocked request is not a working control. List unfinished or untested controls in Not built.
   *Done when:* Every observed control has a measured outcome or written disposition.
5. **Account for states.** Use the 15 state-sheet state names in [RULES.md](references/RULES.md). Record triggers and readiness for BUILT, references for DESIGNED ELSEWHERE, reasons for NOT NEEDED, and MISSING in Not built.
   *Done when:* State inventory is complete in scoped routes.
6. **Review tokens and motion.** Interpret generated candidates and raw values. Record trigger, range, timing and reduced-motion behavior in the manifest. See [TOKENS-GUIDE.md](references/TOKENS-GUIDE.md).
   *Done when:* All measured values and known motion have dispositions.
7. **Self-test.** Generate the [acceptance spec](scripts/gen_spec.py), run it against the prototype with Playwright Test, then run [match_check.mjs](scripts/match_check.mjs) on it to save comparison proof.
   *Done when:* Both tests pass against complete observed baseline evidence.
8. **Issue or report blockers.** Render via [build_handoff.py](scripts/build_handoff.py). Do not issue from static mode, untested routes/states or synthetic evidence.
   *Done when:* Measured, source-reviewed, and unverified items are distinguished.
9. **Check the build.** Replay the frozen baseline against a separate local dummy-data build. Read the numbered snags at both widths and rerun after fixes.
   *Done when:* Each snag states expected/found, tolerance, evidence and next action.

Licensed under [CC BY-NC 4.0](LICENSE). Skill by Shreeraj Narwade, shreerajnarwade.com. See [NOTICE](NOTICE).
