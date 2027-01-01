# tab-trap rules and thresholds

## Rule codes

| Code | Severity | WCAG | Measured condition |
|---|---|---|---|
| `KB_TRAP` | Hard | 2.1.2 No Keyboard Trap | Consecutive `Tab` presses stay on the same element twice or repeat a short cycle (<= 3 elements) 3+ times without advancing. |
| `SHIFT_TAB_TRAP` | Hard | 2.1.2 No Keyboard Trap | Pressing `Shift+Tab` from a reached element stays stuck on the same element. |
| `UNREACHABLE_CONTROL` | Hard | 2.1.1 Keyboard | Visible interactive element (native button/link/input or fake clickable `div`/`span` with `onclick` or `cursor: pointer`) is never focused during the full `Tab` sweep. |
| `FOCUS_INVISIBLE` | Hard | 2.4.7 Focus Visible | Computed `outline` (width > 0 and non-transparent), `box-shadow`, `border-color`, `background-color`, and `text-decoration-line` are all identical before and during focus. |
| `FOCUS_OBSCURED` | Hard | 2.4.11 Focus Not Obscured | `document.elementsFromPoint(cx, cy)` at the focused element's center has a non-ancestor, non-descendant opaque fixed/sticky element stacked in front of it. |
| `FOCUS_ORDER_JUMP` | Review | 2.4.3 Focus Order | Element has positive `tabindex > 0`, or focus jumps upward vertically by > 120 px while staying in the same horizontal column (excluding deliberate multi-column sidebar-to-main transitions). |

## False-positive guardrails

- Removing `outline: none` is NOT flagged when the element supplies another visible focus indicator (such as `box-shadow` ring, border color change, or background fill change).
- Decorative `<div>` or `<span>` elements without click listeners, `onclick`, `role="button"`, or `cursor: pointer` are ignored.
- Disabled native controls (`disabled` attribute) and `aria-hidden="true"` / `display: none` / `visibility: hidden` elements are excluded from reachable candidates.
- Elements inside a scrollable container or sticky header itself are not flagged as obscured by their own ancestor.

## Smallest native fixes

1. **Keyboard trap:** Remove `e.preventDefault()` on `Tab` outside an open modal; use native `<dialog>.showModal()` for modals and restore focus to the trigger on `Escape`.
2. **Unreachable control:** Swap `<div onclick>` for `<button type="button">` or `<a href>`. Remove `tabindex="-1"` from controls users must reach.
3. **Invisible focus:** Never ship bare `outline: none`. Use `:focus-visible { outline: 2px solid currentColor; outline-offset: 2px; }`.
4. **Obscured focus:** Set `scroll-margin-top` (and `scroll-margin-bottom`) on focusable targets or `html` to at least the height of any sticky bar plus 16 px.
5. **Focus order jump:** Replace `tabindex="1..N"` with `0` or omit it, and match DOM order to visual reading order.
