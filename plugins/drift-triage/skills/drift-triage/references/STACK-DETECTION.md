# Stack Detection & System Inventory

Use this reference to map a codebase's design system before auditing a screen or PR. Run `python "<skill-dir>/scripts/drift_scan.py" --root . --inventory` from the project root first when shell execution is available; use this guide to inspect anything the script marks `partial` or when running without Python.

## 1. Optional Project Config (`.drifttriage.json`)

Check the repository root for `.drifttriage.json` (or `drift-triage.config.json`; the pre-rename `.driftguard.json` and `drift-guard.config.json` are read too). Require zero config by default; apply overrides when present:

```json
{
  "tokenFiles": ["src/styles/tokens.css", "tokens/brand.json"],
  "componentDirs": ["src/components/ui", "packages/ds/src"],
  "ignorePaths": ["src/legacy/**", "**/*.stories.*", "**/charts/**"],
  "tailwindAllowDefaultColors": false,
  "tailwindAllowDefaultSpacing": true,
  "remBasePx": 16
}
```

## 2. Token Sources by Styling Stack

Locate and read every active token definition before checking target files.

### Plain CSS, CSS Modules & Tailwind v4
- Search `globals.css`, `app.css`, `index.css`, `tokens.css`, `theme.css`, and `styles/**/*.css`.
- Extract custom properties inside `:root`, `[data-theme="..."]`, `.dark`, and `@theme` / `@theme inline` blocks:
  - Colors: `--color-*`, `--bg-*`, `--fg-*`, `--text-*`, `--border-*`, `--primary*`, `--surface*`, `--accent*`, `--muted*`, `--destructive*`, `--status-*`
  - Spacing / Layout: `--space-*`, `--spacing-*`, `--gap-*`, `--pad-*`
  - Typography: `--font-*`, `--text-*`, `--leading-*`, `--tracking-*`
  - Shape & Elevation: `--radius-*`, `--rounded-*`, `--shadow-*`, `--elevation-*`, `--z-*`
- Resolve simple `var(--other-token)` chains so a raw hex value in a PR can map back to the semantic token (for example `#2563eb` -> `--blue-600` -> `--color-primary`), not just the palette primitive.

### Tailwind v3 (`tailwind.config.{js,ts,mjs,cjs}`)
- Inspect `theme` and `theme.extend` for `colors`, `spacing`, `fontSize`, `fontFamily`, `fontWeight`, `lineHeight`, `borderRadius`, `boxShadow`.
- **Palette strictness rule:**
  - If the project defines custom/semantic color keys (via `theme.colors`, `theme.extend.colors` with semantic names like `primary`/`surface`/`muted`, or `@theme` `--color-*`), treat default Tailwind palette utilities like `bg-blue-500` or `text-gray-600` as **off-system color drift** unless `.drifttriage.json` sets `"tailwindAllowDefaultColors": true`.
  - Default Tailwind spacing (`p-4`, `gap-3`, `mt-6`) is allowed unless `theme.spacing` explicitly replaces the scale or arbitrary brackets (`p-[17px]`) are used.
- When `tailwind.config.*` computes colors via imported functions, plugin presets, or spreads, mark the script's Tailwind extraction as `partial` and read the imported preset directly.

### SCSS / Less
- Check `_variables.scss`, `_tokens.scss`, `styles/abstracts/`, and `.less` variable files for `$color-*`, `$space-*`, `$font-*`, `$radius-*`, `$shadow-*`, plus Sass maps (`$spacers`, `$theme-colors`).

### CSS-in-JS & Zero-Runtime Token Libraries
- **Styled Components / Emotion / Stitches:** check `theme.ts`, `src/theme/`, `createTheme`, `ThemeProvider`, and `stitches.config.ts`.
- **Vanilla Extract:** check `*.css.ts` (`createTheme`, `createGlobalTheme`, `vars`).
- **Panda CSS:** check `panda.config.ts` (`theme.tokens`, `theme.semanticTokens`).
- **Style Dictionary / Tokens Studio:** check `tokens/**/*.json` or `tokens.json` (`$value` / `value`, `$type` / `type`).

## 3. Existing Component & Library Catalog

Build a clean index of what already exists so you never recommend nonexistent components or miss shadow duplicates:

1. **Package dependencies (`package.json`):** check for `@radix-ui/*`, `class-variance-authority`, `@mui/material`, `@chakra-ui/react`, `antd`, `@mantine/core`, `@headlessui/react`, `react-aria-components`, `@ariakit/react`, or workspace packages (`@*/ui`, `@*/design-system`).
2. **Shadcn / CLI registry (`components.json`):** record the configured component alias (for example `@/components/ui`) and style preset.
3. **Local UI primitives:** list exported components in `components/ui/`, `src/components/`, `src/primitives/`, `src/design-system/`, and `packages/ui/`. Note each component's file path, variants/sizes (`cva` keys or TypeScript prop unions), and UI role (action button, badge/tag, modal/dialog, alert/banner, input/field, empty state, card, table).
4. **Theme wrapper rule:** when a repo wraps a third-party library (for example `src/components/AppButton.tsx` wrapping `@mui/material/Button`), the repo's wrapper is the canonical primitive; direct imports of the raw library primitive or inline `sx={{...}}` overrides bypassing tokens count as drift.

## 4. Peer Screen Baselines (For Pattern Non-Reuse)

Pick **2 to 3 existing screens** in the codebase that share the target screen's job before judging composite patterns:
- **List / index / table screens** -> check toolbar layout, filters, search input, table row actions, empty state, loading skeleton.
- **Form / settings screens** -> check section wrappers, label + helper + inline error structure, save bar placement, validation feedback.
- **Detail / dashboard screens** -> check page header, breadcrumbs, KPI/stat cards, tab navigation, action placement.
- **Modal / drawer flows** -> check dialog shell, confirmation footer button order, destructive action variant, close/cancel behavior.

## 5. Manual Fallback (When Python Cannot Run)

If running in a chat-only environment (such as Claude.ai upload) or when no local shell is available:
1. Ask for (or read from pasted context) the project's token file(s), `package.json`, a directory listing or index of `components/`, 1–2 peer screen files, and the PR diff or new screen file.
2. Build a concise in-context **System Inventory** table (Colors, Spacing, Typography, Radius/Shadows, Existing Components, Peer Patterns) before flagging any line in the target code.
3. State clearly under **Checked Scope** which files you directly inspected versus what could not be verified.
