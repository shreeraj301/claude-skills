# Output formats

Always produce **Deliverable 1 (Markdown State Sheet + Master Matrix)**. Produce **Deliverable 2 (Visual HTML Figma-Page Contact Sheet)** whenever running in a visual/artifact environment or when requested, and perform **Deliverable 3 (Figma Canvas Writeback)** only on explicit request.

---

## Deliverable 1: Markdown State Sheet + Master Matrix *(Always Default)*

Follow this exact structure so designers can review copy cleanly and AI coding agents can implement every state directly:

```markdown
# State Sheet: <Screen Name>

**Input:** <Screenshot / Figma frame URL & node> · **Platform:** <Web / iOS / Android> · **States covered:** <n> states: <core> core, <extra> extra, <addenda> addenda, <variants> variants

## 1. Screen Anatomy Inventory
- **Role & primary goal:** <1 sentence describing what the user does here>
- **Observed regions & controls:** <header, filters, list/cards/table, media/avatars, CTAs, inputs>
- **Dynamic data slots:** <exact text/number/image slots seen on screen>
- **Marked N/A:** <e.g., "S11 Missing Avatar: N/A (no user imagery)">

## 2. Master Handoff Matrix

| ID | Category | State | Trigger | What It Shows | Suggested Copy | User Recovery | Dev / Handoff Notes |
|---|---|---|---|---|---|---|---|
| S01 | Baseline | Default (Happy Path) | ... | ... | ... | ... | ... |

## 3. Detailed State Specs & Copy (`S01` to `S15`, then `P01` to `P07`, `S16`/`S17` addenda, `V1` to `V3` variants)

### S02 · Loading (Initial)
- **Trigger:** ...
- **Layout & chrome:** ...
- **Copy:** Title `...` · Body `...` · Primary CTA `...` · Secondary `...`
- **Recovery:** ...
- **Handoff / A11y:** ...

## 4. Form & Interactive Addendum *(include when inputs/buttons exist)*
- Input states (`Pristine`, `Focus`, `Dirty/Unsaved`, `Blur Error`, `Submitting`, `Server 422`) + Interactive micro-state table (`Hover`, `Pressed`, `Focus-Visible`, `Selected`, `Disabled`).

## 5. Handoff Edge Cases & Open Decisions
- **Truncation & overflow rules:** <slot-by-slot single-line ellipsis vs max-line wrap + `min-w-0` / `overflow-wrap`>
- **Formatting & resilience:** <`tabular-nums`, `Intl.PluralRules`, broken image fallback, double-submit lock>
- **Open design decisions (`[Assumption]`):**
  - `[Assumption]` <e.g., Read-only viewers see disabled Save button with tooltip rather than hidden button. Confirm with PM/design.>
```

---

## Deliverable 2: Visual HTML Contact Sheet (`<screen>-state-sheet.html`)

Use this when the user wants to **"review it like a Figma page"** or when running in an artifact/HTML-preview environment (an artifact or HTML preview panel in the chat app, or a local HTML file opened in a browser on request). In CLI-only coding repos where the user did not ask for an HTML file, complete Deliverable 1 and offer to generate `<screen>-state-sheet.html` so no unrequested files clutter their codebase.

### Layout & Visual Rules for the HTML Sheet
1. **Zero external dependencies:** Self-contained single `.html` file with inline `<style>` and minimal inline `<script>` only for category filter pills, board/table view toggle, and click-to-copy state copy buttons. Never reference external CDNs, icon fonts, or remote images.
2. **Figma-page canvas aesthetic:**
   - Canvas background: subtle light gray `#F3F4F6` with faint radial dot grid (`16px` pitch, `#D1D5DB`).
   - Top sticky studio toolbar: Screen title, state count badge, category filter pills (`All`, `Lifecycle`, `Empty & Error`, `Access & Data`, `Stress & Scale`, `Forms`), and quick jump to the Master Matrix table below.
3. **Artboard grid (the core visual review):**
   - Responsive CSS grid (`repeat(auto-fill, minmax(300px, 1fr))` for mobile frames; `minmax(380px, 1fr)` for desktop/modal frames) with generous `28px` canvas gaps.
   - Each artboard sits inside a wrapper holding:
     - **Frame label bar (Figma style):** Monospace ID + name (`S04 · Empty (First Use)`) + category pill + copy-text button.
     - **Miniature screen frame:** Faithfully mirrors the mockup's actual structure (same header, sidebar/tabs, card/row silhouette, palette/accent color, and proportion: mobile ~`9:16`, desktop ~`16:10`), rendered for **that exact state** (skeleton pulse bars for `S02`, crisp empty box + primary button for `S04`, red inline alert + Retry for `S06/S07`, yellow/amber offline banner for `S08`, initials circle `SP` for `S11`, overflowing/ellipsized 40-char name `Alexandria Featherstone-Monta...` for `S12`, `1` row vs `1,248` rows + `99+` badge for `S13`, expanded German/French button wrapping for `S14`).
     - **Spec footer strip:** Concise `Trigger` and `Recovery` lines directly beneath the frame so reviewers see picture + behavior together.
4. **Master Handoff Matrix & Edge Notes below the grid:** Include the full searchable/scannable Trigger -> What It Shows -> Suggested Copy -> Recovery table inside the same HTML page so engineering handoff lives in one file.
5. **Contrast & readability:** Minimum `11px` labels on canvas tags, `12–13px` body inside frames, crisp `#111827` text on `#FFFFFF` artboards, clear semantic state accents (amber for offline/warning, red for error, green for success, slate for skeleton/disabled).

---

## Deliverable 3: Figma Canvas Writeback *(Explicit Request Only)*

Do **not** create or modify Figma nodes unless the user explicitly asks to push or draw the state sheet in Figma.
When requested and Figma MCP write tools (`use_figma`, `create_session`) are available:
1. Load the connected Figma authoring skills (`figma-use` and `figma-generate-design`) before any write call.
2. Reuse the file's existing variables, text styles, and component instances discovered from the source frame.
3. Place labeled state frames in a single `"State Sheet: <Screen Name>"` section cleanly offset to the right of existing canvas content, and return a screenshot for visual check.
