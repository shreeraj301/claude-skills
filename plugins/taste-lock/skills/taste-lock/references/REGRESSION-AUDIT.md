# Stage-2 semantic and visual regression audit

Static signatures catch utility classes, CSS properties, and token drift. Stage 2 catches what static rules miss: structural layout clones, inline JS/SVG workarounds, and tone drift.

Complete this pass after `scripts/check_taste.py` exits `0`, or alongside its findings before handoff.

## 1. Entry-by-entry ledger check

For every active `KILLED` entry (`TL-Kxx`) in `.taste-lock/journal.md`, inspect the generated or modified UI code and verify all four angles:

1. **Direct repeat:** Did the exact class, token, property, or markup structure reappear?
2. **Disguised mechanism:** Did a different technique recreate the same rejected visual effect?
   - Killed linear gradient -> check for SVG gradients, multi-layer transparent overlays, large soft-blurred `div`s, or canvas/CSS shader fills.
   - Killed drop-shadow card -> check for `ring-1` + outer translucent border halos, elevated background contrast tricks, or hover translate lifts.
   - Killed 3-column icon cards -> check for a bento grid or 2x2 tile grid carrying the exact same icon-title-blurb repetition.
   - Killed pill eyebrow -> check for a small uppercase border-boxed tag or pulsing dot above the H1.
3. **Positive alignment (`TL-Lxx`):** Does the new component reuse the project's locked CSS variables, typography roles, spacing rhythm, and surface tokens instead of inventing one-off local constants?
4. **Copy & content tone:** If copy tone or fake-proof rules are locked/killed, scan headings, labels, CTAs, and placeholder data for banned hype words, dual competing buttons, or unrequested vanity numbers.

## 2. Browser / DOM inspection (when preview tools are available)

If the project runs locally and you have a browser or screenshot tool:
- Inspect computed styles on touched surfaces (`backgroundImage`, `boxShadow`, `backdropFilter`, `fontFamily`, `borderRadius`, `color`) to verify no runtime CSS, theme preset, or Tailwind plugin injected a killed visual property.
- Inspect at desktop and mobile widths to confirm layout rules (such as left-aligned hero vs centered template) hold visually.
- If no browser tool is available, mark visual inspection as `"code-only (not rendered)"` in the check block—never claim visual verification you did not run.

## 3. Mandatory output block (`Taste Lock Check`)

Include this compact verdict block at the end of every UI generation or audit response:

```markdown
### Taste Lock Check
- **Files checked:** `src/app/pricing/page.tsx`, `src/components/PlanTier.tsx`
- **Stage 1 (`check_taste.py`):** Passed (0 findings across 2 files)
- **Stage 2 (Ledger audit):**
  - `TL-K01` (gradients/glows): Clear — solid `#fbf8ef` and `#f6f2ea` surfaces only.
  - `TL-K02` (shadowed icon cards): Clear — comparison uses flat 1px bordered rows (`TL-L01`).
  - `TL-K03` (pill eyebrow): Clear — H1 opens directly with editorial subhead.
- **Verification scope:** Static scan + code review (not rendered in browser).
```

If any rule fails or conflicts with the user's prompt, replace `Passed` / `Clear` with `FLAGGED`, cite the exact `file:line`, quote the offending code, and propose the `TL-Lxx` replacement or ask to record an explicit exception.
