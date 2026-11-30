# Static HTML Checklist (Claude.ai & No-Browser Fallback)

Use this checklist when no live browser can open the target URL (for example on Claude.ai chat). Label every reconstructed tree clearly as **`[Simulated A11y Tree — static parse without runtime CSS/JS]`**.

If Python execution is available in the environment, run [`../scripts/static_audit.py`](../scripts/static_audit.py) first for deterministic parsing. Otherwise apply the rules below directly to the pasted HTML, JSX, TSX, Vue, or Svelte code.

## 1. Reconstruct the Simulated Accessibility Tree

Walk the markup top-to-bottom and map only what exposes semantics:

1. **Skip non-exposed nodes:** `<script>`, `<style>`, `aria-hidden="true"`, `hidden`, `display: none`, `visibility: hidden`.
2. **Map element roles:**
   - `<a href="...">` → `link "<name>"` (`<a>` without `href` is `generic`)
   - `<button>` / `<input type="button|submit|reset">` → `button "<name>"`
   - `<input>` (text/email/password/search/tel/url) or `<textarea>` → `textbox "<name>"`
   - `<input type="checkbox">` → `checkbox "<name>"`
   - `<input type="radio">` → `radio "<name>"`
   - `<select>` → `combobox "<name>"`
   - `<h1..h6>` → `heading "<text>" [level=N]`
   - `<nav>`, `<main>`, `<header>`, `<footer>`, `<dialog>` → `navigation`, `main`, `banner`, `contentinfo`, `dialog`
   - `<div>`, `<span>` without explicit `role` → `generic` (even if `onClick` or `cursor-pointer` is attached!)
3. **Compute accessible name (in priority order):**
   1. `aria-labelledby` referenced text
   2. `aria-label`
   3. Associated `<label for="...">` or wrapping `<label>` text (for form controls)
   4. Visible inner text (excluding `aria-hidden="true"` icons) + child `<img alt="...">`
   5. **Never count `placeholder` as a valid form label** — mark `<input placeholder="Email">` with no `<label>` / `aria-label` as `textbox "" [placeholder-only]`.

## 2. Check Every Item Against the Agent-Legibility List

Flag each match with its element snippet and task step impact:

- [ ] **Icon-only button / link without name:** `<button>` or `<a href>` containing only `<svg>`, `<i class="icon-...">`, or `<img>` with empty `alt`, and no `aria-label` or `.sr-only` text.
- [ ] **Clickable non-semantic container:** `<div onClick>`, `<span onClick>`, `<li onClick>`, or `cursor-pointer` element with no `<button>` / `<a href>` and no `role` + `tabIndex` + `onKeyDown`.
- [ ] **Custom dropdown / toggle built from `<div>`:** Menu/select trigger lacking `aria-haspopup`, `aria-expanded`, `role="combobox"`/`listbox`, or native `<select>`.
- [ ] **Hover-only disclosure:** `group-hover:opacity-100`, `group-hover:block`, `hover:visible`, `opacity-0` without `focus-within:`, `:hover` CSS rules toggling `display`/`visibility`/`pointer-events`, or `onMouseEnter`-only menus.
- [ ] **Unlabeled or placeholder-only form fields:** `<input>`, `<select>`, or `<textarea>` missing `<label for>` / wrapping `<label>` / `aria-label`.
- [ ] **Disconnected form errors:** Error text (`text-red-*`, `.error`) not linked to its input via `aria-describedby` and `aria-invalid="true"`.
- [ ] **Uncontained modal / overlay:** Visual modal/drawer `<div>` lacking `<dialog>` or `role="dialog" aria-modal="true"`.
- [ ] **Nameless dialog:** `<dialog>` or `role="dialog"` with no `aria-labelledby` or `aria-label`, so the tree shows `dialog ""` and the agent cannot tell which modal opened.
- [ ] **Disabled submit without explanation:** `<button disabled={!isValid}>` hiding why submission is blocked.
- [ ] **Silent loading / toast states:** Spinner or status toast missing `aria-busy="true"` or `role="status"` / `role="alert"`.
- [ ] **Missing `<main>` landmark:** Page lacks a primary `<main>` landmark.

## 3. Side-by-Side Walkthrough Output Format

Present findings in two columns for each task step before and after your rewrite:

```markdown
### Task: Checkout with test email

| Step | Visual Intent (What Designer Built) | Simulated A11y Tree (What Agent Reads) | Verdict |
|---|---|---|---|
| 1 | Trash icon to remove extra item | `button ""` | STUCK — anonymous icon button |
| 2 | Size dropdown ("Select size") | `generic "Size" -> generic "M"` | STUCK — div dropdown, not selectable |
| 3 | Email field with `"you@company.com"` hint | `textbox "" [placeholder="you@company.com"]` | STUCK — placeholder-only input |
```

Then provide the corrected semantic HTML/JSX and re-show the updated `[Simulated A11y Tree]` proving every step resolves cleanly.
