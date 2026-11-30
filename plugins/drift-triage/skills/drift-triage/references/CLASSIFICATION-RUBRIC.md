# Classification Rubric: New Pattern or Misuse?

Every candidate finding from the token scan, component check, or peer-screen comparison must pass false-positive filtering and land in exactly one triage category.

## 1. The Core Decision Tree

```text
Candidate drift found in target code
  ├── Is it covered by an intentional exception (§3)?
  │     └── Yes -> Suppress (note briefly under Suppressed if helpful)
  ├── Is it a raw token value or off-system utility?
  │     ├── Exact or `near` token exists in system -> Misuse (Drop-in Fix)
  │     └── No existing token fits this semantic role -> New Pattern Candidate (Token Gap)
  ├── Is it a newly created component or hand-rolled UI markup?
  │     ├── Existing primitive already covers role & variants -> Misuse (Drop-in Fix)
  │     ├── Existing primitive covers role, missing 1 variant/prop/size -> Misuse (Extend Existing)
  │     └── Distinct interaction/domain concept with no match -> New Pattern Candidate (Component)
  └── Is it a multi-part screen pattern (header, form field, empty state, toolbar)?
        ├── Canonical composite component or peer-screen pattern exists -> Pattern Non-Reuse
        └── Genuinely new product flow or layout need -> New Pattern Candidate (Pattern)
```

## 2. Category Definitions & Evidence Bar

### 1) Misuse: Drop-in Fix
The author (or AI assistant) bypassed an existing token, primitive, or utility alias that already handles this case without needing system changes.
- **Examples:**
  - `color: #2563eb` or `bg-[#2563eb]` when `--color-primary: #2563eb` (`bg-primary`) exists.
  - `padding: 15px` or `p-[15px]` when spacing scale defines `--space-4: 16px` (`p-4`) and no 15px step exists. This counts as a drop-in only because the gap is within 2px (the scanner labels it `near`). A value more than 2px (up to 8px) from the nearest step (for example `13px` vs `16px`) is labelled `closest only`: do not snap it automatically. Treat it as a New Pattern Candidate (token gap) or ask whether the off-scale value is intentional.
  - `bg-blue-600` when the scanner resolves it to the same or near value as a semantic token (`--color-primary`). Colours count as `near` within an RGB distance of 30; 30–75 is `closest only` and needs a human call.
  - `bg-blue-600 text-white` on a custom button when semantic tokens (`bg-primary text-primary-foreground`) or `<Button variant="default">` exist.
  - Creating `StatusPill.tsx` (`rounded-full px-2.5 py-0.5 text-xs`) when `Badge.tsx` already supports status variants.
  - Hand-rolling `<div className="fixed inset-0 z-50 bg-black/50 ...">` instead of importing `Dialog` / `AlertDialog`.
- **Required citation:** offending `file:line`, raw snippet, and exact existing token/component path.

### 2) Misuse: Extend Existing
An existing shared component handles the core UI job, so building a separate copy or inline lookalike introduces drift when adding a variant/prop/size to the shared component would solve it cleanly.
- **Signals:**
  - The new component shares the same ARIA role (`button`, `dialog`, `alert`, `status`, `tab`), container geometry, or interactive behavior as an existing primitive, differing only by color tone, padding size, icon slot, or border treatment.
  - Inline override hacks (for example `<Button className="bg-amber-100 text-amber-900 rounded-full">`) patching missing variants at call sites across multiple buttons.
- **Required citation:** offending `file:line`, existing component path + its current variants, and the minimal extension proposal (for example "Add `size=\"xs\"` or `variant=\"warning\"` to `Badge`").

### 3) Pattern Non-Reuse
The screen solves a recurring composite UX job differently from established peer screens or composite components.
- **Check against peer screens for:**
  - Page header + title + primary CTA placement (`PageHeader` vs raw `<h1>` + ad-hoc flex row).
  - Form fields (`FormField` / `Field` wrapper with label, description, `aria-invalid`, and error message vs raw `<label>` + `<p className="text-red-500">`).
  - Empty, loading, and error states (`EmptyState`, `Skeleton`, `ErrorBanner` vs bespoke inline text/spinners).
  - Destructive confirmation (shared `ConfirmDialog` vs `window.confirm` or bespoke inline modal).
  - Data table / list toolbars (search, filter pills, row action menu placement).
- **Required citation:** target `file:line` plus 1–2 concrete peer screen paths showing the established pattern.

### 4) New Pattern Candidate (Needs Design Review)
No existing token, primitive, or peer-screen pattern adequately represents this need. **Do not treat a genuine product need as an accidental bug, and do not invent a fake match.**
- **Examples:**
  - A new split-pane pricing comparison drawer (`PricingComparisonDrawer.tsx`) with no drawer/comparison precedent in the app.
  - A missing semantic token role (for example a chart/callout surface tint or compact `10px` micro-badge radius not represented in the scale).
  - A new workflow layout (for example inline diff stepper) not present in peer screens.
- **Required framing:** state *why* existing primitives/patterns fall short and pose a concrete question for the UX lead:
  - *Option A (Promote):* name, tokenize, and promote into `components/ui/` or design tokens.
  - *Option B (Simplify):* reshape the UI to reuse existing `[Component/Pattern]`.

### 5) Suppressed / Intentional Exception
Exclude from the main action queue (or summarize briefly under `Suppressed`) so design reviewers do not drown in noise.

## 3. False-Positive Guardrails (Always Check Before Flagging)

Do **not** flag these as drift unless `.drifttriage.json` explicitly opts in:
1. **Token definition files themselves** (`tokens.*`, `globals.css` `:root`/`@theme`, `tailwind.config.*`, theme provider files).
2. **Token-backed Tailwind arbitrary syntax:** `p-[var(--card-pad)]`, `text-[length:var(--fs-title)]`, `bg-[color:var(--surface)]`.
3. **SVG & data-visualization geometry:** `<svg>`, `<path>`, `viewBox`, `d="..."`, `strokeWidth`, chart series palettes inside chart configs (unless hardcoded UI chrome wraps the chart).
4. **Zero & standard CSS hairlines/layout constants:** `0`, `0px`, `100%`, `50%`, `1px solid`, `100vh`/`100dvh`, `9999px` / `rounded-full` pill radii, CSS reset/normalize rules.
5. **Explicitly suppressed lines:** comments containing `drift-triage-ignore` (for example `// drift-triage-ignore: third-party widget embed` or `/* drift-triage-ignore */`).
6. **Legacy untouched lines in PR mode:** when auditing a git diff, never report pre-existing drift in unchanged context lines as new PR drift (you may note pre-existing sibling drift only if relevant to peer-screen comparison).

## 4. Duplicate Component Structural Heuristics

When scanning newly added files or local components inside a screen file, suspect duplication whenever **two or more** signals match an existing primitive:
- **Role / Tag match:** same native interactive element or ARIA role (`<button>`, `role="dialog"`, `role="tablist"`, `role="alert"`, `role="status"`).
- **Name family overlap:** suffixes/synonyms like `Pill`/`Tag`/`Chip`/`Badge`, `Modal`/`Popup`/`Dialog`/`Sheet`, `Alert`/`Banner`/`Callout`, `Btn`/`ActionButton`/`PrimaryButton`, `Card`/`Panel`/`Tile`/`Box`.
- **Style signature overlap:** bordered rounded box (`rounded-* border p-* shadow-*` -> `Card`), small inline rounded label (`inline-flex items-center rounded-full text-xs font-medium px-* py-*` -> `Badge`), fixed backdrop + centered surface (`fixed inset-0 z-* flex items-center justify-center` -> `Dialog`).
- **Prop overlap:** accepts `variant`, `size`, `tone`, `open`/`onClose`, `disabled`, `loading` matching an existing shared component's API.
