# Pattern signature taxonomy

AI sessions rarely repeat a killed pattern with the exact same class name. When a user rejects a gradient, shadow card, or glass header, they hate the **visual mechanism**, not one Tailwind utility. Expand every `KILLED` entry in `.taste-lock/rules.json` using only the families that match what the user actually rejected.

Never copy unrequested bans into a project.

## 1. Gradient backdrops & ambient glows

**Typical rejection:** *"Kill the purple gradient hero"*, *"no glowing orbs behind the dashboard"*, *"keep backgrounds flat"*.

- **Direct `patterns`:**
  - `\bbg-gradient-to-(?:r|l|t|b|tr|tl|br|bl)\b`
  - `linear-gradient\s*\(`
- **Disguised `disguised_patterns`:**
  - `\b(?:radial|conic)-gradient\s*\(` (CSS radial/conic substitute)
  - `\bbg-(?:linear|radial|conic)-` (Tailwind v4 gradient utilities)
  - `\bblur-(?:2xl|3xl|\[\d{2,}px\])` or `filter:\s*blur\([2-9]\d+px\)` (ambient glow blobs behind sections, including arbitrary values like `blur-[120px]`)
  - `\b(?:drop-)?shadow-\[0_0_\d{2,}px` or `box-shadow:\s*0\s+0\s+\d{2,}px` (zero-offset glow halo, for example `shadow-[0_0_40px_rgba(139,92,246,.5)]`)
  - `<(?:linear|radial)Gradient\b` (SVG mesh/wave backdrop)
  - `\bfrom-(?:indigo|purple|violet|fuchsia|pink|blue|cyan)-\d+` paired with `\b(?:via|to)-(?:indigo|purple|violet|fuchsia|pink|blue|cyan)-\d+` (multi-stop gradient classes wrapped across attributes: `scope: "file"`, bounded `.{0,160}`)

## 2. Gradient text

**Typical rejection:** *"No rainbow/gradient words in headlines"*, *"keep headings solid ink"*.

- **Direct `patterns`:**
  - `bg-clip-text.{0,120}text-transparent|text-transparent.{0,120}bg-clip-text` (`scope: "file"`)
- **Disguised `disguised_patterns`:**
  - `-webkit-background-clip\s*:\s*text`
  - `-webkit-text-fill-color\s*:\s*transparent`

## 3. Elevated drop-shadow & puffy SaaS cards

**Typical rejection:** *"Lose the drop shadows"*, *"stop making big rounded floating cards"*, *"keep surfaces flat with 1px borders"*.

- **Direct `patterns`:**
  - `\bshadow-(?:sm|md|lg|xl|2xl|inner)\b`
  - `\bdrop-shadow-(?:sm|md|lg|xl|2xl)\b`
- **Disguised `disguised_patterns`:**
  - `\bbox-shadow\s*:\s*(?!none\b|0\b|initial\b|unset\b)[^;}\n]+` (inline or CSS shadow; add `allow_line_patterns` if focus rings are permitted)
  - `\bshadow-\[[^\]]+\]` (arbitrary Tailwind shadow)
  - `\brounded-(?:2xl|3xl)\b` (if rounded-card puffiness was explicitly killed alongside shadows)
  - `token_lock.forbidden_properties` entry for `box-shadow`

## 4. Glassmorphism & frosted overlays

**Typical rejection:** *"No frosted glass nav/cards"*, *"make the header solid opaque"*.

- **Direct `patterns`:**
  - `\bbackdrop-blur(?:-(?:xs|sm|md|lg|xl|2xl|3xl))?\b`
  - `backdrop-filter\s*:\s*(?!none\b)[^;}\n]+`
- **Disguised `disguised_patterns`:**
  - `-webkit-backdrop-filter\s*:\s*(?!none\b)[^;}\n]+`
  - Translucent white/slate header surfaces if killed together: `\bbg-(?:white|slate-\d+|zinc-\d+)/[1-9]\d?\b` inside nav/header components

## 5. Icon-in-tinted-box feature grids

**Typical rejection:** *"Kill the 3-column feature cards with icons inside colored rounded squares"*.

- **Direct `patterns`:**
  - `grid-cols-3.{0,220}rounded-(?:lg|xl|full).{0,80}(?:<svg|Icon\b|lucide)` (`scope: "file"`)
- **Disguised `disguised_patterns`:**
  - `\bw-(?:8|9|10|11|12)\s+h-(?:8|9|10|11|12)\b.{0,120}\bbg-(?:indigo|purple|violet|blue|emerald|amber|rose)-\d+/(?:5|10|15|20)\b` (`scope: "file"`)
  - `\bsize-(?:8|9|10|11|12)\b.{0,120}\bbg-[a-z]+-\d+/(?:5|10|15|20)\b` (`scope: "file"`)
  - Also enforce via Stage-2 semantic audit (`REGRESSION-AUDIT.md`) to catch custom component abstractions like `<FeatureTile icon={...} />`.

## 6. Eyebrow pill badges above H1

**Typical rejection:** *"Remove the rounded pill tag above the headline"*, *"no pulsing status dot badge"*.

- **Direct `patterns`:**
  - `\brounded-full\b.{0,180}<h1\b` (`scope: "file"`)
- **Disguised `disguised_patterns`:**
  - `\banimate-ping\b` (status pulse dots inside eyebrow chips)
  - `\btracking-(?:wider|widest)\b.{0,140}\brounded-full\b.{0,220}<h1\b` (`scope: "file"`)

## 7. Palette & pure black/white drift

**Typical rejection:** *"Stop using pure `#ffffff` / `#000000` or default Tailwind indigo/slate. Stick to our warm paper and ink palette"*.

- **Enforcement mechanism:** Enable `token_lock.allowed_colors` in `.taste-lock/rules.json` with every approved hex from `LOCKED` entries, plus direct regex bans for frequently sneaking Tailwind color families (for example `\b(?:indigo|violet|purple|slate)-\d{2,3}\b` if Tailwind utility classes bypass hex checks).

## 8. Default typography drift

**Typical rejection:** *"We settled on Fraunces + Plus Jakarta Sans; stop falling back to Inter or Space Grotesk"*.

- **Enforcement mechanism:** Enable `token_lock.allowed_fonts` in `.taste-lock/rules.json`, plus direct regex rules for named banned fonts (`\b(?:Inter|Space Grotesk|Roboto|Poppins)\b` in CSS/font config files) and unapproved Tailwind arbitrary font classes (`font-\[(?!var\()`).

## 9. Decorative motion theater

**Typical rejection:** *"Kill the bouncing icons, pulsing cards, and hover float lifts"*.

- **Direct `patterns`:**
  - `\banimate-(?:bounce|ping|pulse)\b` (add `allow_paths` or `allow_line_patterns` for actual skeleton loaders if `animate-pulse` is allowed on loading placeholders)
- **Disguised `disguised_patterns`:**
  - `hover:-translate-y-\d+` or `hover:scale-105` on cards
  - `@keyframes\s+(?:float|bounce|pulse|glow|shimmer)`

## 10. Structural & editorial copy patterns (Stage 2 primary)

Some rejections cannot be captured cleanly by regex without noisy false positives, for example:
- *"No centered 3-line SaaS hero with two side-by-side pill buttons"*
- *"No fake testimonial strip or vanity metric row"*
- *"No AI marketing hype ('Elevate', 'Supercharge', 'Seamless')"*

Record these in `rules.json` with `"audit_only": true` (plus optional high-confidence copy/structure triggers if unambiguous) and verify them explicitly during the Stage-2 audit in [`REGRESSION-AUDIT.md`](REGRESSION-AUDIT.md).
