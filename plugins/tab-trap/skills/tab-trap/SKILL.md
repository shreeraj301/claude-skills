---
name: tab-trap
description: Audits keyboard navigation in a real browser by pressing Tab and Shift+Tab to find keyboard traps, unreachable controls, invisible focus rings, obscured focus, and broken focus order.
license: CC-BY-NC-4.0
metadata:
  author: "Shreeraj Narwade (https://shreerajnarwade.com)"
  version: "1.0.0"
---

# tab-trap

Audits real keyboard navigation on a web page by stepping through `Tab` and `Shift+Tab` in a headless browser, measuring what static linters miss: keyboard traps, unreachable clickable elements, stripped focus rings, focus hidden under sticky bars, and broken reading-order jumps.

Read-only by default: never submits forms, clicks destructive buttons, or mutates account data.

## When to use

- After building or restyling a page, form, navbar, or modal with an AI coding assistant.
- When keyboard users get stuck in a widget, lose track of focus, or cannot reach a control.
- Before shipping a frontend PR to verify WCAG 2.1.1 (Keyboard), 2.1.2 (No Keyboard Trap), 2.4.3 (Focus Order), 2.4.7 (Focus Visible), and 2.4.11 (Focus Not Obscured).

Do not use this skill for responsive width overflow sweeps (use `squeeze`), browser Back/history audits (use `wayfind`), or AI browser-agent accessibility-tree naming audits (use `agent-legible`).

## Workflow

Follow these steps in order. Keep every finding grounded in measured evidence.

### Step 1: Run the browser keyboard sweep (or static fallback)

1. If a live URL or local dev server is available, run the bundled Chromium script:
   ```bash
   node scripts/tab_audit.mjs <url> [output-dir]
   ```
   Pass `--max-steps <n>` for large pages (default: auto-scaled from interactive elements, minimum 60).
2. If no headless browser is available, run the static HTML/CSS fallback on source files:
   ```bash
   node scripts/tab_audit.mjs --static <file-or-dir>
   ```
   State clearly at the top of your report which mode ran. Static analysis can catch bare `outline: none`, positive `tabindex > 0`, and `<div onclick>` without `tabindex`, but CANNOT prove runtime keyboard traps, computed focus visibility from inherited styles, or sticky-header focus occlusion.

**Done when:** You have a JSON evidence report with the step trace and rule findings, or a static findings list with file and line numbers.

### Step 2: Classify every finding by severity, rule code, and WCAG criterion

Read `references/rules.md` for exact thresholds and false-positive guardrails. Classify every issue:

- **Hard failures (must fix before shipping):**
  - `KB_TRAP` (WCAG 2.1.2): Pressing `Tab` stays stuck on one element or loops inside a small subset without advancing.
  - `SHIFT_TAB_TRAP` (WCAG 2.1.2): Pressing `Shift+Tab` fails to move backward.
  - `UNREACHABLE_CONTROL` (WCAG 2.1.1): A visible native control (e.g. blocked by `tabindex="-1"`) or fake clickable `<div>`/`<span>` (`onclick` or `cursor: pointer`) is never reached by `Tab`.
  - `FOCUS_INVISIBLE` (WCAG 2.4.7): Focusing the element produces zero measurable visual change in `outline`, `box-shadow`, `border`, `background`, or `text-decoration`.
  - `FOCUS_OBSCURED` (WCAG 2.4.11): The focused element's center is covered by a fixed or sticky header, footer, toast, or backdrop.
  - `FOCUS_ORDER_JUMP` with positive `tabindex > 0` (WCAG 2.4.3): Positive `tabindex` values (`tabindex="1"`+) always override natural DOM reading order and must be removed.
- **Review findings (verify intent):**
  - `FOCUS_ORDER_JUMP` without positive `tabindex` (WCAG 2.4.3): Heuristic upward vertical jump > 120 px in the same layout column.

**Done when:** Every finding has a rule code, severity, WCAG criterion, selector, and exact measured or code evidence.

### Step 3: Provide minimal native HTML/CSS fixes

Always prefer native HTML and CSS over JavaScript focus patches:

- Replace clickable `<div>`/`<span>` controls with native `<button type="button">` or `<a href>` (native semantics give `Tab` reachability, `Enter`/`Space` activation, and accessible roles for free).
- Never ship bare `outline: none` or `outline: 0`. Provide a high-contrast `:focus-visible` ring (`outline: 2px solid currentColor; outline-offset: 2px;` or a >= 3:1 `box-shadow` ring).
- Prevent sticky-bar occlusion with `scroll-margin-top: <sticky-height + 16>px` (and `scroll-margin-bottom` for fixed footers) on focusable elements or `html`.
- Remove every positive `tabindex` attribute and reorder DOM elements to match visual reading order.
- Remove `e.preventDefault()` on `Tab` outside open modals; for real modals, use native `<dialog>.showModal()` so focus stays inside while open, `Escape` closes it, and focus returns to the trigger.

**Done when:** Every finding has a concrete, copy-pasteable minimal diff that fixes the root cause.

### Step 4: Verify the fix without silently dropping controls

After approved fixes are applied, re-run `node scripts/tab_audit.mjs <url>` with the same settings and verify all three:
1. Every targeted hard finding dropped to 0.
2. `visitedCount` (total keyboard-reachable controls) stayed the same or increased (never dropped because controls were hidden or stripped to pass).
3. Manual spot-check any interactive modals or popovers (open via keyboard, confirm `Tab` cycles inside, press `Escape`, confirm focus returns to the trigger).

## Output contract

Structure every audit response with these five sections:
1. **Audit mode & scope** (Browser sweep vs Static fallback; what is proven vs what needs a live browser).
2. **Findings table** (Rule code, Severity, WCAG SC, Selector, Evidence).
3. **Minimal native fixes** (Concrete HTML/CSS diffs for each finding).
4. **Verification steps** (Exact re-run command, before/after count check, `visitedCount` guard, and manual modal/Escape check).
5. **Not tested** (Explicit limits: screen readers, canvas/WebGL widgets, closed modals unless opened, cross-browser differences).

## References

- `references/rules.md`: Rule codes, thresholds, WCAG mappings, and fix patterns.
- `scripts/tab_audit.mjs`: Portable Playwright Chromium sweep and static HTML/CSS fallback.

Skill by Shreeraj Narwade, shreerajnarwade.com
