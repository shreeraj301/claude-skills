---
name: dark-check
description: Audits dark mode in a real browser by rendering light and dark themes to catch invisible text, WCAG contrast regressions, stuck-light surfaces, vanishing input borders, and dark-on-dark SVGs.
license: CC-BY-NC-4.0
metadata:
  author: "Shreeraj Narwade (https://shreerajnarwade.com)"
  version: "1.0.0"
---

# dark-check

Audits dark mode by rendering the same page in light and dark themes in a real headless browser, computing true alpha-composited effective backgrounds, and catching the regressions AI-built UIs ship most often: invisible dark-on-dark text, stuck-light white cards, vanishing input borders, and dark SVG icons that disappear on dark surfaces.

Read-only by default: renders both themes without clicking buttons or submitting forms.

## When to use

- After adding or restyling dark mode on a web app, landing page, or component library.
- When users report unreadable text, blinding white panels, missing icons, or invisible inputs in dark mode.
- Before merging a frontend PR to verify WCAG 1.4.3 (Contrast Minimum) and 1.4.11 (Non-Text Contrast) in dark mode.

Do not use this skill for design-system token drift in PR diffs without rendering (use `drift-guard`) or responsive layout overflow sweeps (use `squeeze`).

## Workflow

Follow these steps in order. Report exact measured ratios and thresholds, not guesses.

### Step 1: Run the dual-theme browser audit (or static fallback)

1. If a live URL or local dev server is available, run the bundled Chromium script:
   ```bash
   node scripts/dark_audit.mjs <url> [output-dir]
   ```
   Pass `--dark-class dark` (or `--dark-attr data-theme=dark`) when the app toggles dark mode via a class or attribute on `<html>` instead of `prefers-color-scheme: dark`.
2. If no headless browser is available, run the static CSS/HTML fallback:
   ```bash
   node scripts/dark_audit.mjs --static <file-or-dir>
   ```
   State clearly at the top of your report which mode ran. Static scanning can flag light-only utilities (`bg-white`, `text-gray-900` without `dark:`) and hardcoded hex colors, but CANNOT compute true alpha-composited effective backgrounds over translucent layers, inherited CSS custom properties, or real WCAG contrast ratios.

**Done when:** You have a JSON evidence report with light vs dark root luminance and every measured rule finding, or a static findings list with file and line references.

### Step 2: Classify findings by rule code and light-to-dark regression

Read `references/rules.md` for exact WCAG 2.1 luminance formulas, thresholds, and false-positive guardrails. Group findings under:

- `NO_DARK_ADAPTATION`: Root effective background luminance stays > 0.85 in dark mode.
- `DARK_TEXT_CONTRAST` (WCAG 1.4.3): Visible text in dark mode falls below 4.5:1 (normal) or 3.0:1 (large: >= 24 px regular or >= 18.66 px bold >= 700). Prioritize items flagged `regressionFromLight: true`, which passed in light mode and broke in dark mode.
- `STUCK_LIGHT_SURFACE`: A large card, panel, table, or input (>= 120 x 36 px) stays near-white (luminance > 0.80) on a dark page (root luminance < 0.25).
- `VANISHING_BOUNDARY` (WCAG 1.4.11): An `input`, `textarea`, or `select` has both border-vs-parent and fill-vs-parent contrast < 3.0:1 in dark mode.
- `INVISIBLE_SVG` (WCAG 1.4.11): An inline `<svg>` icon (<= 64 px) uses dark fill/stroke (luminance < 0.15) on a dark background with contrast < 3.0:1.

**Done when:** Every finding cites its selector, rule code, WCAG criterion, measured ratio vs required threshold, and regression status.

### Step 3: Recommend semantic token fixes (never brittle one-off hex patches)

Fix the root token layer so both themes stay aligned:

- Define semantic CSS custom properties (`--bg`, `--surface`, `--text-primary`, `--text-muted`, `--border-control`) in `:root` and override them once in `@media (prefers-color-scheme: dark)` or `.dark` / `[data-theme="dark"]`.
- In utility-first CSS, pair every `bg-white`/`text-gray-900`/`border-gray-300` with semantic tokens or explicit `dark:` counterparts verified against WCAG 1.4.3 / 1.4.11.
- Set inline SVG icons to `fill="currentColor"` or `stroke="currentColor"` so icons inherit accessible text contrast automatically.
- Give dark-mode form inputs either a visible border (>= 3.0:1 against the parent surface, e.g. `#94a3b8` on `#121826`) or a distinct elevated fill (>= 3.0:1).

**Done when:** Each finding has a concrete, minimal token or CSS diff that fixes the whole class of breakage without breaking light mode.

### Step 4: Verify both themes together

After approved fixes are applied, re-run `node scripts/dark_audit.mjs <url>` (with `--dark-class` / `--dark-attr` if used) and confirm:
1. Dark-mode hard findings drop to 0.
2. Light-mode contrast did not regress (zero new light-theme failures).
3. Both OS preference (`prefers-color-scheme: dark`) and manual theme toggle (if present) stay consistent.

## Output contract

Structure every audit response with these five sections:
1. **Audit mode & theme summary** (Browser dual-theme vs Static fallback; light/dark root luminance; what static cannot prove).
2. **Findings table** (Rule code, WCAG SC, Selector, Measured contrast / luminance vs Threshold, Regression from light).
3. **Semantic token fixes** (Concrete CSS custom property / utility / SVG diffs).
4. **Dual-theme verification steps** (Exact re-run command, light-mode non-regression check, class/media toggle check).
5. **Not tested** (Explicit limits: canvas/WebGL, raster logos/photos, cross-origin iframes, forced-colors/high-contrast OS modes).

## References

- `references/rules.md`: Contrast formulas, surface/boundary thresholds, and fix patterns.
- `scripts/dark_audit.mjs`: Portable Playwright dual-theme Chromium auditor and static fallback.

Skill by Shreeraj Narwade, shreerajnarwade.com
