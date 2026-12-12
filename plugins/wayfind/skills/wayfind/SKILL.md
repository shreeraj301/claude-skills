---
name: wayfind
description: "Audits each screen in a flow for where am I, how do I go forward and what Back does, tests Back in a real browser and flags filler copy. Use when reviewing navigation in a web app."
license: CC-BY-NC-4.0
metadata:
  author: "Shreeraj Narwade (https://shreerajnarwade.com)"
  version: "1.1.1"
---

# wayfind

1. **Choose the mode.** A: browser plus editable source; B: browser with read-only audit and suggested patches; C: HTML or screenshots only. Audit before modifying anything. Use only dummy test state on approved non-mutating flows, never submit a form, send, pay, or delete. Do not audit real customer data or expose private evidence.

   *Done when:* the mode, target and limits are stated.

2. **Agree the flow.** Accept one to three plain-language flows. If there is only a URL, propose flows and confirm once. Name each expected screen by path/query and heading or visible state. Explicitly identify any safe dummy fields and in-app Back control to test.

   *Done when:* each action has one trusted target and an expected destination.

3. **Measure orientation and forward progress.** Read [the rules](references/RULES.md) and [browser backends and input](references/BROWSER-BACKENDS.md). Run [the browser probe](scripts/probe_flow.mjs) for desktop and phone-sized viewports. In mode C, run [the HTML-only audit](scripts/static_audit.py) or review the screenshots. Screenshot-only input cannot prove ARIA, document titles, or behavior.

   *Done when:* title, current location and primary-action evidence is attached to each screen; ambiguous controls are marked Needs human check.

4. **Press Back.** Use both cache configurations and follow [Back behavior](references/BACK-BEHAVIOUR.md). Check the stable previous screen, dummy fields, scroll, and explicitly named focus. Recreate the same history before comparing an explicit in-app control. Keep the actual cache lifecycle separate from navigation results. Note unsupported cache and gesture coverage; in mode C print “W3: Not tested, needs a browser” for each screen.

   *Done when:* each history transition has an observed destination or a reason it was not tested.

5. **Read supporting copy.** Use [the text rubric](references/TEXT-RUBRIC.md); detector suggestions are not decisions. Quote each line, name its rule, and explain why removing it is safe. Keep data, accessible names, functional copy and format/limit hints.

   *Done when:* every proposed deletion has an exact quote and a reason.

6. **Report.** Follow [the report format](references/REPORT-FORMAT.md) and run [the report builder](scripts/build_report.py). Explain each failure in plain terms and suggest the smallest repair. Keep pass counts separate from N/A, Needs human check, and Not tested. Do not present a style score.

   *Done when:* every failure is backed by evidence and the untouched baseline is recorded.

7. **Fix with approval.** In A, wait for approval of the proposed changes. Make the smallest diff per screen. In B, supply patches but do not apply them. Do not drop a link, control, input, heading, status, required accessible name, or behavior just to remove filler.

   *Done when:* approved changes are scoped and the original controls are still reachable.

8. **Prove it.** Replay the same flow. Compare inventories and key behavior, not just appearance. Use the same viewport and scroll position for before/after pairs. Mark any exceptions only after owner approval.

   *Done when:* the rerun report distinguishes verified fixes, remaining failures, exceptions and untested rules.

9. **Check grounding.** Every failed row has a rule and observed evidence. Every removed line is quoted. Any numbers reconcile with the runs. Use no em dashes in the report.

   *Done when:* the reader can point to what failed, what changed, and what was tested again.

Licensed under [CC BY-NC 4.0](LICENSE). Skill by Shreeraj Narwade, shreerajnarwade.com. See [NOTICE](NOTICE).
