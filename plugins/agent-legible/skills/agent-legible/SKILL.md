---
name: agent-legible
description: "Runs real user tasks on a website through a browser agent's accessibility tree, shows what people see next to what the agent sees, fixes blockers and re-runs. Use to test if AI agents can use a UI."
license: CC-BY-NC-4.0
metadata:
  author: "Shreeraj Narwade (https://shreerajnarwade.com)"
  version: "1.0.1"
---

# Agent Legible

Test a web interface the way a tree-reading AI browser agent experiences it: run real user tasks through the accessibility tree, capture each step's human screenshot beside the agent's accessibility snapshot, fix broken controls with native-first HTML/ARIA, and re-run the same tasks to prove they pass.

**Scope:** this models agents that read and act through the accessibility tree (Playwright MCP snapshots, CDP `AXTree`). Agents that act only on screenshots by coordinates are out of scope; say so in the report instead of implying a pass covers them.

## 1. Detect mode and safety boundaries

Determine which runtime mode applies before touching the page or code:

- **Mode A (Live browser + editable codebase):** Playwright or a browser MCP is available and the interface source lives in the workspace. Run → diagnose → fix → re-run → generate Before/After proof.
- **Mode B (Live browser, read-only URL):** Browser tooling is available without editable source. Run → diagnose → deliver copy-pasteable patches anchored to each stuck element.
- **Mode C (Static HTML fallback — Claude.ai / no browser):** No browser tool can open the URL, or the user pasted HTML/JSX markup. Analyze pasted code with [`scripts/static_audit.py`](scripts/static_audit.py) (run as `python "<skill-dir>/scripts/static_audit.py" --input snippet.html --format both`) or [`references/HTML-CHECKLIST.md`](references/HTML-CHECKLIST.md) and output a clearly labeled `[Simulated A11y Tree]`.

Read [`references/BROWSER-BACKENDS.md`](references/BROWSER-BACKENDS.md) when choosing between Playwright scripts and browser MCP tools. `<skill-dir>` below means the folder that contains this SKILL.md; call scripts by that full path so they work from the project root.

The bundled runner needs Node 18+ and Playwright in the project or globally: `npm i -D playwright && npx playwright install chromium`.

**Safety boundaries:**
- Use synthetic test credentials and dummy inputs (for example `test+agent@example.com`).
- Stop before irreversible production mutations (real payments, order placement, account deletion) unless explicitly targeting staging or local dev with test accounts.
- Redact tokens, session values, and PII before saving screenshots or reports.
- If a CAPTCHA or anti-bot gate blocks a step, report the block honestly and stop.

Ask only what is missing: target URL (or pasted HTML) plus 1–3 concrete tasks (such as *"Sign up"* or *"Filter shoes, select size 10, add to cart, open checkout"*). If the user passes only a URL, propose 2–3 core tasks inferred from the page and confirm before running.

*Done when:* runtime mode, target, safety boundary, and concrete task list are settled.

## 2. Run tasks in strict Participant Mode

Drive every task as a usability participant who sees the page **only through the accessibility tree**. Keep source code, CSS selectors, `data-testid` attributes, and raw DOM queries unread while executing tasks.

For each step in a task:
1. Capture the **Human View** (viewport screenshot `.png`) and the **Agent View** (accessibility snapshot `.yml` via Playwright `ariaSnapshot()`, CDP `Accessibility.getFullAXTree`, or MCP `browser_snapshot`).
2. Locate and trigger the next control strictly by accessible role, name, label, state, or keyboard (`Tab`, `Enter`, `Space`, `Escape`, arrow keys).
3. Log the step result (`PASS`, `STUCK`, `WRONG_TARGET`, or `LOOP`) plus exact observation notes.

**Stall rule:** When a needed control has an empty accessible name (`button ""`), renders as `generic` div-soup instead of a real control, appears only on pointer hover, or lacks a programmatic label, log `STUCK` rather than working around it via coordinate guessing or DOM selector hacks. Give late-rendering controls a short wait (the bundled runner waits up to 2 s) before calling them missing.

**Keep going after a stall:** log the `STUCK` step, then attempt the remaining steps so one run lists every blocker in the task. Mark failures after the first one as `after_stuck` (they may only fail because of the earlier step). The bundled runner does this by default; pass `--stop-on-stuck` to stop at the first blocker instead.

In **Mode C**, run [`scripts/static_audit.py`](scripts/static_audit.py) on the HTML snippet (or walk [`references/HTML-CHECKLIST.md`](references/HTML-CHECKLIST.md) inline if code execution is unavailable) and trace each task step against the `[Simulated A11y Tree]`.

*Done when:* every step of every task has been attempted and logged (`PASS`, `STUCK`, or `STUCK` marked `after_stuck`) with a paired screenshot (or simulated screen notes) and accessibility tree data. A task whose page fails to load is logged as `ERROR` with the reason.

## 3. Diagnose stuck points

Read [`references/FAILURE-TAXONOMY.md`](references/FAILURE-TAXONOMY.md) once any step stalls or passes only via fragile ambiguity.

Leave Participant Mode only for failed or ambiguous steps. Inspect DOM nodes, computed styles, event listeners, and matching source components to classify each blocker against the taxonomy (nameless icon button, div-soup control, hover-gated action, unlabeled/placeholder input, fake JS navigation, uncontained modal, silent async feedback, or pointer occlusion).

*Done when:* every `STUCK` or fragile step maps to a concrete root cause and exact element/component location, and each `after_stuck` failure is labelled either as its own blocker or as caused by an earlier one.

## 4. Propose and apply native-first fixes

Favor native HTML elements (`<button>`, `<select>`, `<input>`, `<label for>`, `<a href>`, `<dialog>`) over custom ARIA overlays on `<div>`/`<span>`. Preserve existing visual styling, tokens, and layout so the human UI stays intact.

- **Mode A:** Present the minimal diff for approval (or apply directly if the user requested end-to-end autonomous repair).
- **Mode B:** Deliver ready-to-apply HTML/CSS/component patches alongside each stuck step.
- **Mode C:** Deliver the repaired markup and walk the simulated task steps again to show the updated `[Simulated A11y Tree]`.

*Done when:* all diagnosed blockers are fixed in code (Mode A) or answered with exact patches (Modes B/C) without unintended visual drift.

## 5. Re-run tasks and deliver Before/After proof

In **Mode A**, reload from a clean initial state and re-run the **exact same task steps** in strict Participant Mode. If a fix uncovers a new blocker that the earlier failure was hiding, go back to Step 3 and loop until every task passes. Compare before/after screenshots for visual parity.

Generate the side-by-side HTML report with [`scripts/build_report.py`](scripts/build_report.py): `python "<skill-dir>/scripts/build_report.py" --before run/before --after run/after --out agent-legible-report.html`. Optionally export a split-screen video with [`scripts/export_comparison.py`](scripts/export_comparison.py) (needs FFmpeg) when the runner was called with `--record-video`; it writes `run/before/video.webm` and `run/after/video.webm`.

Deliver:
1. **Task outcomes:** exact observed counts from the runs (for example `Tasks passed: 0/1 -> 1/1`, `Stuck steps: 5 -> 0`), saying how many of the stuck steps were `after_stuck`, never an arbitrary numeric score. Count blockers across every fix-and-re-run loop.
2. **Step-by-step diagnosis & fixes:** what the human saw vs what the agent saw, root cause, and change made.
3. **Artifacts:** path to `agent-legible-report.html` (and video comparison if recorded).

---

Licensed under [CC BY-NC 4.0](LICENSE). Skill by Shreeraj Narwade, shreerajnarwade.com. See [NOTICE](NOTICE).
