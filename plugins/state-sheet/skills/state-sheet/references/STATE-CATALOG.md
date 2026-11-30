# State catalog

Use this catalog in Step 3 to turn one happy-path screen into every state it will really meet, grounded in what the mockup contains.

## The rule

Include every state that applies to this screen, and nothing else. There is no target count.

- **Core states `S01` to `S15`:** keep each one that matches an element or user path on the screen. Mark the rest `N/A` in one line under the Screen Inventory with the reason (for example, `S11 Missing Media` on a text-only settings modal).
- **Extra states `P01` to `P07`:** add each one that applies. These are common but screen-specific, so they are not in the core set.
- **Addenda `S16` and `S17`:** add `S16` when the screen has inputs, editors, filters or toggles, and `S17` when it has clickable controls. They are compact summaries, not full state cards.
- **Environment variants `V1` to `V3`:** `V2` always; `V1` and `V3` when the product supports them, tagged `[Assumption]` if you can't tell.

---

## Core state set (`S01`–`S15`)

### `S01` · Default (Happy Path)
- **Trigger:** Screen loads with valid permissions, live connection, and typical populated data.
- **Chrome invariant:** Full navigation, headers, filters, and primary CTAs as designed in the mockup.
- **Layout behavior:** Baseline visual reference; confirm dynamic slots have defined max lines, spacing, and alignment rules before designing variants.
- **Recovery / Next action:** Normal primary flow.
- **Dev / A11y note:** Establish landmark regions (`header`, `main`, `nav`) and semantic heading order (`h1` -> `h2`).

### `S02` · Loading (Initial Fetch)
- **Trigger:** User opens the screen before initial API/data payload arrives (`> 100ms`).
- **Chrome invariant:** Static page shell, page title, tab bar, and persistent navigation stay rendered immediately (never a blank screen).
- **Layout behavior:** Skeleton shapes matching exact card heights, avatar radii, and text-line widths of `S01` to avoid Cumulative Layout Shift (CLS). For unknown-duration waits `> 3s`, pair skeleton with calm status text; for `> 10s`, show progress or a cancel/back path.
- **Recovery / Next action:** Wait automatically, or navigate back via persistent chrome.
- **Dev / A11y note:** Announce busy state with `aria-busy="true"` on the loading region; disable shimmer under `prefers-reduced-motion: reduce`.

### `S03` · Loading (Action, Filter, or Refresh)
- **Trigger:** User triggers a mutation (Save, Submit, Delete), changes a filter/sort, or refreshes while existing data is visible.
- **Chrome invariant:** Keep existing content visible on screen rather than wiping back to a full-page skeleton.
- **Layout behavior:** Triggering button swaps to an inline spinner + disabled state at fixed width (so the button does not jitter narrower/wider). Table/list refreshes dim slightly or show a thin top progress bar.
- **Recovery / Next action:** Prevent double submission; allow Cancel on long background tasks.
- **Dev / A11y note:** Keep focus on the active control or move cleanly once resolved; guard against rapid double clicks / Enter-key repeats.

### `S04` · Empty (First Use)
- **Trigger:** Authenticated user with permission opens a collection, feed, or workspace that has zero created records yet.
- **Chrome invariant:** Header, navigation, and page framing stay visible; hide search/sort/bulk-action bars that make no sense with zero items (or disable with clear styling).
- **Layout behavior:** Centered or top-aligned empty state inside the main content area explaining what this view holds and offering one clear primary creation CTA matching the mockup's top action. Never park permanent docs inside an empty state: it disappears on first item creation.
- **Recovery / Next action:** Single verb-first CTA (`Create project`, `Add first member`, `Import CSV`).
- **Dev / A11y note:** Distinguish `items.length === 0 && !hasActiveFilters` from filtered empty (`S05`) and load error (`S06`).

### `S05` · Empty (No Search or Filter Results)
- **Trigger:** User searches, picks tabs, or applies filters and zero items match (`items.length === 0 && hasActiveFilters`).
- **Chrome invariant:** **Search input, active filter chips, and tabs MUST remain visible and editable** so the user is never trapped.
- **Layout behavior:** Compact empty block below the filter bar naming the active query or filter count, suggesting broader terms, and exposing a one-click reset.
- **Recovery / Next action:** Primary button `Clear filters` (or `Reset search`), plus editable search input.
- **Dev / A11y note:** Announce `"0 results"` via polite `aria-live` region so screen-reader users know filtering finished.

### `S06` · Error (Load Failed)
- **Trigger:** Primary screen data request fails (`500`, `502`, timeout, malformed response) and nothing cached can render.
- **Chrome invariant:** Top navigation / back button / page title remain usable.
- **Layout behavior:** Inline panel or centered error card in the content slot (never an unstyled browser alert or raw stack trace). Explains what failed in plain words without blaming the user.
- **Recovery / Next action:** `Try again` button (re-runs fetch) + secondary escape (`Go back` or `Open status page` / `Contact support` only if real).
- **Dev / A11y note:** Distinguish transient server/network error (`S06`) from offline (`S08`) and `403` permission error (`S09`); focus or announce alert clearly.

### `S07` · Error (Action Failed or Partial Section Failure)
- **Trigger:** A single mutation fails (`Save`, `Invite`, `Archive`), or one secondary widget/panel fails while the main screen loads.
- **Chrome invariant:** Preserve everything already visible and **never wipe unsaved user input**.
- **Layout behavior:** Inline alert banner near the failed section or non-auto-dismissing error toast for a failed action; unaffected widgets keep rendering normally.
- **Recovery / Next action:** `Retry` action or exact field fix; let user edit and resubmit immediately.
- **Dev / A11y note:** Use `role="alert"` / `aria-live="assertive"` for blocking action failures; log correlation/request ID quietly for support if applicable.

### `S08` · Offline / Disconnected
- **Trigger:** Device loses network connectivity (`navigator.onLine === false`) or requests fail due to unreachable network.
- **Chrome invariant:** Persistent non-blocking top banner or inline status pill across the screen.
- **Layout behavior:** If cached/local data exists, keep it readable with a stale timestamp (`Showing saved data from 14:20`) and disable network-only actions with tooltip/helper note; if nothing is cached, render offline recovery panel.
- **Recovery / Next action:** Auto-retry when connection returns + manual `Retry connection` trigger; preserve local draft edits if forms exist.
- **Dev / A11y note:** Revalidate stale views silently on `online` reconnect without discarding scroll position or unsaved typing.

### `S09` · No Permission / Role-Restricted / Plan-Gated
- **Trigger:** User lacks view or action permission (`403`), holds a read-only viewer role, or hits a plan/seat limit.
- **Chrome invariant:** Explain context within the app frame so users know where they landed rather than showing a generic `404`.
- **Layout behavior:** Choose between two explicit UX patterns per mockup:
  - *Screen-level block:* Restricted state card stating which role or plan is required.
  - *Read-only view:* Data renders normally while restricted action buttons hide or show a disabled/lock state with explanation. (Flag the choice as `[Assumption]` if role rules aren't stated.)
- **Recovery / Next action:** `Request access`, `Switch account`, `View upgrade options`, or `Back to [parent]`.
- **Dev / A11y note:** Enforce permission server-side too; avoid disabled buttons with zero accessible explanation (`aria-describedby` pointing to reason).

### `S10` · Partial / Missing Optional Data
- **Trigger:** Record returns with null/empty optional fields (missing subtitle, empty bio, unset due date, zero `$0` price, unverified badge absent).
- **Chrome invariant:** Row/card geometry and baseline alignment stay intact.
- **Layout behavior:** Collapse optional blocks cleanly without leaving giant blank gaps or broken punctuation (`" · "` with nothing after it), or display an explicit neutral token (`—`, `No due date`, `Free` for `$0` vs `Price unavailable` for `null`).
- **Recovery / Next action:** Inline prompt to fill missing info if editable (`Add bio`), otherwise silent clean layout.
- **Dev / A11y note:** Never display raw `"null"`, `"undefined"`, `"NaN"`, or `"Invalid Date"` strings; separate `0` (valid zero) from `null` (missing).

### `S11` · Missing Media / Broken Image / Avatar Fallback
- **Trigger:** User has no uploaded avatar, organization has no logo, thumbnail URL returns `404`, or slow image is still decoding.
- **Chrome invariant:** Avatar circle, thumbnail container, and aspect ratio stay locked (`1:1`, `16:9`, etc.) so rows never jump or collapse.
- **Layout behavior:**
  - *Avatars:* Deterministic 1–2 character initials on a high-contrast muted tint, or generic person glyph when name is also absent.
  - *Content thumbnails:* Neutral surface placeholder with subtle object/image glyph (never broken browser image icon).
- **Recovery / Next action:** Passive graceful fallback; if profile/settings screen, allow `Upload photo`.
- **Dev / A11y note:** Handle `onError` once without infinite retry loops; set meaningful `alt` text (`""` for decorative fallback avatars paired with adjacent text name).

### `S12` · Text Stress (40-Character Name & Unbroken Strings)
- **Trigger:** Long person/company name (40+ chars), multi-line card title, or unbroken token (email address, tracking ID, URL with no spaces).
- **Chrome invariant:** Card widths, button edges, badges, and neighboring columns never collide, push off-screen, or trigger horizontal page scroll.
- **Layout behavior:** Define an explicit rule per text slot in the mockup:
  - Single-line headers/nav/chips: `truncate` (`text-overflow: ellipsis`, `min-width: 0` inside flex/grid!) + accessible full text on hover/focus or detail view.
  - Card titles/descriptions: `line-clamp: 2` or wrap cleanly (`overflow-wrap: anywhere` for unbroken emails/IDs).
- **Recovery / Next action:** User can inspect full text via tooltip/focus or detail drawer without clipped controls.
- **Dev / A11y note:** Flex children need `min-w-0` / `overflow: hidden` so ellipsis actually triggers instead of blowing out parent row width.

### `S13` · Scale Extremes (1 Item vs 1,000+ Items)
- **Trigger:** Screen renders with minimum count (`1` item) versus production scale (`1,000+` items, 5-digit numbers, high badge counts).
- **Chrome invariant:** Summary headers, action bars, and pagination/scroll framing adapt cleanly across both extremes.
- **Layout behavior:**
  - *1 item:* Correct singular grammar (`1 member`, not `1 members`), hide unnecessary pagination/filter chrome if appropriate, ensure single card does not stretch awkwardly across a wide desktop container.
  - *1,000+ items:* Defined container scroll or pagination (`Page 1 of 40`, `Load more`, or virtualized list), sticky table/list headers, `tabular-nums` on dynamic totals (`1,248`), and badge caps (`99+`).
- **Recovery / Next action:** Jump/search/filter when scale exceeds ~20 items so users aren't stuck scrolling forever.
- **Dev / A11y note:** Use locale-aware plural rules (`Intl.PluralRules`) and number formatting (`Intl.NumberFormat`), never hardcoded `+ "s"`.

### `S14` · Long Translated Copy (i18n Expansion)
- **Trigger:** UI rendered in longer languages (German, French, Portuguese, Russian). Plan for roughly +35% on full sentences; short strings (buttons, tabs, badges, labels) expand far more and can double or triple (`Save` -> `Speichern` is +125%).
- **Chrome invariant:** Header, tab strip, modal footer buttons, and pill badges stay readable without overlap or mid-word clipping.
- **Layout behavior:** Buttons grow in padding/height or stack vertically at narrow widths instead of fixed pixel widths; nav/tab bars allow scroll or wrap; status pills avoid wrapping into awkward 3-line slivers (`white-space: nowrap` only when container can accommodate or scroll).
- **Recovery / Next action:** Full label remains legible; critical CTAs never clip off-screen.
- **Dev / A11y note:** Test RTL mirroring (`dir="rtl"`) for directional icons (back arrows, chevrons) if product supports RTL locales.

### `S15` · Success / Confirmation & Undo
- **Trigger:** User completes a create, save, archive, send, or delete action from this screen.
- **Chrome invariant:** Immediate state transition on the affected item/list plus clear feedback.
- **Layout behavior:**
  - *Reversible actions (archive, move, soft-delete, settings save):* Act immediately and show concise toast/inline status with `Undo` (`Project archived · Undo`).
  - *Irreversible / high-impact destructive actions (delete workspace, revoke keys, bulk delete):* Pre-action confirmation dialog naming the exact object, consequence, and count before `S15` completes.
- **Recovery / Next action:** `Undo` window (`5–8s` or manual dismiss) for reversible changes; clear next step after creation (`View item` or land directly on updated view).
- **Dev / A11y note:** Announce toast via `aria-live="polite"`; never auto-dismiss toasts that hold the only `Undo` control faster than users can reach it via keyboard.

---

## Conditional & micro-interaction extensions

### `S16` · Form & Input States *(include whenever screen contains inputs, editors, filters, or settings)*
Cover each applicable sub-state grounded in the visible fields:
- **Pristine vs Filled:** Visible persistent labels (never placeholder-only), clear example placeholders.
- **Focus-Visible:** Clear keyboard focus ring (`>= 3:1` contrast) distinguishable from hover.
- **Dirty / Unsaved Changes:** Sticky save bar or dirty indicator + guard dialog (`Discard unsaved changes?`) on Back/Close navigation.
- **Inline Validation Error:** Triggered on blur or submit (never shouting red on first keystroke while typing); placed directly under field, keeping user's typed text intact; error summary anchor at top if multi-field form.
- **Submitting Lock & Server Field Error (`422` / `409`):** Disable double submit while keeping field values editable after server rejection (e.g., `"Email already taken"` mapped inline to email field).

### `S17` · Interactive Micro-States *(condensed table/notes for visible controls)*
Summarize for every clickable/tappable element on the screen:
- **Hover / Active (Pressed):** Subtle elevation/tint shift (never layout-shifting scale jumps).
- **Focus-Visible:** Keyboard ring order matching visual reading order.
- **Selected / Active Tab / Expanded:** Distinct visual + `aria-selected` / `aria-expanded` state.
- **Disabled:** Visually distinct and paired with nearby helper text explaining why (`Select at least 1 item to export`) rather than silent mystery.

---

## Extra states `P01` to `P07` *(add each one that applies)*

- **`P01` Zero-value metric / empty chart:** Valid zero vs uncollected baseline (`$0.00` vs `No data yet for this period`).
- **`P02` Stale / concurrent edit conflict (`409`):** Another teammate updated the record while you viewed or edited it (`Reload latest` vs `Overwrite`).
- **`P03` Session expired / re-auth prompt (`401`):** Preserve unsaved state or return-to-URL after sign-in.
- **`P04` Export / file upload limits:** Unsupported file type, file too large, or background export ready to download.
- **`P05` Truncated/overflowing tags or multi-select chips:** 8+ tags on one card (`+5 more` popover instead of wrapping card into 4 rows).
- **`P06` Unverified / pending status:** Invited user not yet accepted (`Invite pending · Resend`), unverified email banner.
- **`P07` Time-zone / date boundary edge:** Today / relative timestamps (`Just now`, `Yesterday`) vs older formatted dates (`29 Nov 2026`).

---

## Environment variants `V1` to `V3`

These are not new states. Each one re-checks the happy path (`S01`) and the riskiest one or two states under a different environment. Write each as a short block: what changes, what breaks first, the fix.

### `V1` · Dark mode *(when the product has a dark theme)*
- **Check:** every surface, border and text colour has a dark-theme token; no hard-coded white cards or black text left behind.
- **Breaks first:** shadows that vanish on dark surfaces (use a lighter surface step or a border instead), brand colours that drop below 4.5:1 on dark backgrounds, images and logos with white boxes around them.
- **Dev / A11y note:** re-check contrast for text (4.5:1) and for focus rings and control borders (3:1) in both themes. Respect `prefers-color-scheme` unless the user picked a theme.

### `V2` · Narrow width and zoom *(always)*
- **Check:** the screen at 320 CSS px wide, which is also what 1280 px looks like at 400% zoom (WCAG 2.2, 1.4.10 Reflow), and with text spacing increased (1.4.12).
- **Breaks first:** multi-column rows that don't stack, fixed-width buttons and modals, sticky headers and footers that cover most of the viewport, tables with no scroll container.
- **Layout behaviour:** content reflows into one column with no sideways page scroll; only content that needs two dimensions (data tables, maps, code) may scroll inside its own container.
- **Dev / A11y note:** sticky bars must not hide the focused element (2.4.11 Focus Not Obscured).

### `V3` · Right-to-left *(when the product supports RTL locales)*
- **Check:** the screen with `dir="rtl"` (Arabic, Hebrew, Persian, Urdu).
- **Breaks first:** left/right margins and padding that should be logical (`margin-inline-start`), directional icons (back arrows, chevrons, progress) that must mirror, and icons that must not mirror (play, clocks, logos, checkmarks).
- **Dev / A11y note:** numbers, emails and code stay left-to-right inside RTL text; wrap them in `<bdi>` or set `dir="ltr"` on the span.
