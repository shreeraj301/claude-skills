# Agent-Legibility Failure Taxonomy

Use this reference only **after** a step stalls or passes ambiguously during Participant Mode. Match what the human screenshot shows against what appeared in the accessibility tree, then apply the smallest native-first repair that keeps the visual design unchanged.

## 1. Nameless icon button

- **Human sees:** Crisp trash, close (`×`), search, or shopping bag SVG icon inside a clickable button.
- **Agent sees:** `button` (empty name) or `button ""` — indistinguishable when two or more icon buttons share a view.
- **Why agents stall:** Accessibility-tree agents cannot guess which anonymous `button` deletes an item vs closes a modal vs opens the cart.
- **Native-first fix:**
  - Add an `aria-label` matching the action (or visible tooltip), and mark the inner SVG decorative (`aria-hidden="true"`).
  - *Before:* `<button onClick={onRemove}><TrashIcon /></button>`
  - *After:* `<button type="button" aria-label="Remove item from cart" onClick={onRemove}><TrashIcon aria-hidden="true" /></button>`

## 2. Div-soup fake control (custom dropdowns, toggles, cards)

- **Human sees:** Styled dropdown box, pill switch, tab bar, or clickable card.
- **Agent sees:** `generic` text nodes (or plain text with no interactive role, state, or keyboard path).
- **Why agents stall:** `ariaSnapshot` hides or flattens non-interactive `<div>` / `<span>` handlers, or exposes text without `combobox`, `listbox`, `button`, `aria-expanded`, or `aria-selected`.
- **Native-first fix:**
  - Prefer `<select>` + `<option>` for option pickers, `<button type="button">` for actions, `<input type="checkbox">` / `<input type="radio">` for toggles.
  - When custom styling requires a non-native listbox, implement full ARIA APG semantics: trigger `<button aria-haspopup="listbox" aria-expanded={open} aria-controls={menuId}>`, menu `role="listbox"`, items `role="option" aria-selected={selected}`, plus Enter/Space/Arrow/Escape key handlers.

## 3. Hover-gated action or menu

- **Human sees:** "Quick Add", "Edit", row delete buttons, or nested dropdown items appearing when the pointer rests on a card or nav item.
- **Agent sees:** Control completely absent from the accessibility tree (if `display: none` / unmounted until `:hover`) or unreachable without pointer hover.
- **Why agents stall:** Accessibility agents query controls before moving a mouse cursor over parents. Hover-only interactions never appear in the step snapshot.
- **Native-first fix:**
  - Keep primary actions mounted and accessible in the tree, or reveal on **focus/click** rather than pointer hover alone (`focus-within:opacity-100` instead of `opacity-0 hidden group-hover:block`).
  - Replace hover-only dropdowns with click-toggled `<button aria-expanded={open}>` disclosure menus.

## 4. Unlabeled or placeholder-only input

- **Human sees:** Text input showing light grey `"Work email"` or `"MM/YY"` inside the field, or a visual label placed beside an input without `for`.
- **Agent sees:** `textbox` with empty accessible name (or placeholder text ignored/cleared on focus), plus orphaned validation messages.
- **Why agents stall:** `placeholder` is not a reliable accessible label across browsers and disappears once text is typed; disconnected error banners leave agents unsure which field failed validation.
- **Native-first fix:**
  - Pair every `<input>`, `<select>`, and `<textarea>` with a `<label htmlFor="...">` (use `.sr-only` only when visual space forbids a visible label, keeping visible helper text consistent).
  - Bind inline error messages via `aria-invalid={hasError}` and `aria-describedby={errorId}`, and assign `type` + `autocomplete` attributes (`type="email"`, `autocomplete="email"`).

## 5. Fake JavaScript navigation and missing landmarks

- **Human sees:** Top nav items, logo home link, or product cards that route when clicked.
- **Agent sees:** `generic` clickable text instead of `link`, with no `<main>`, `<nav>`, or heading hierarchy (`<h1>`–`<h3>`).
- **Why agents stall:** Agents scan landmarks (`navigation`, `main`) and `link` nodes to orient across multi-step flows.
- **Native-first fix:**
  - Use `<a href="/path">` for every route transition; reserve `<button>` strictly for in-page actions.
  - Wrap primary navigation in `<nav aria-label="...">` and primary content in one `<main>` landmark.

## 6. Uncontained modal or drawer (focus leak)

- **Human sees:** Dimmed backdrop behind a centered checkout modal or slide-over cart drawer.
- **Agent sees:** All background buttons, nav links, and product cards still live and clickable alongside modal controls.
- **Why agents stall:** Without modal containment, agents read dozens of obscured background controls or click elements behind the backdrop.
- **Native-first fix:**
  - Prefer native `<dialog>` opened via `dialogRef.current.showModal()` (automatically applies `modal` semantics, marks background inert, and handles `Escape`).
  - For custom overlays, set `role="dialog"`, `aria-modal="true"`, `aria-labelledby={titleId}`, move focus inside on open, and mark background siblings `inert`.

## 7. Silent async state and disabled-without-reason submit

- **Human sees:** Spinning loader, greyed-out `"Continue"` button, or temporary toast banner.
- **Agent sees:** No change in the accessibility tree, or a `button "Continue" [disabled]` with zero explanation of what field is missing or invalid.
- **Why agents stall:** Agents click disabled submits repeatedly, leave forms prematurely, or miss transient status changes.
- **Native-first fix:**
  - Keep submit buttons enabled and validate on submit (or bind explicit `aria-describedby` explaining incomplete requirements).
  - Mount a persistent `role="status"` live region for non-urgent updates (cart count updated, saving complete) and `role="alert"` for submission failures; set `aria-busy="true"` while an action is pending.

## 8. Occlusion, overlapping hit areas, and pointer traps

- **Human sees:** Button sitting under a sticky cookie banner, floating chat widget, or decorative gradient glow.
- **Agent sees:** Control present in the accessibility tree, yet clicks intercept the wrong layer or time out.
- **Why agents stall:** Playwright / browser agents check hit-test target visibility before clicking; invisible decorative wrappers (`inset-0` overlays without `pointer-events: none`) swallow pointer events.
- **Native-first fix:**
  - Add `pointer-events: none` to decorative glows, scrims, and icon overlays.
  - Add `scroll-padding-top` matching sticky header height so scrolled/focused targets never hide beneath fixed bars.
