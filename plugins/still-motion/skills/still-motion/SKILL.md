---
name: still-motion
description: Audits UI animations in a real browser under reduced-motion preferences to find ignored prefers-reduced-motion, unpausable infinite loops, layout-thrashing keyframes, and forced smooth scroll.
license: CC-BY-NC-4.0
metadata:
  author: "Shreeraj Narwade (https://shreerajnarwade.com)"
  version: "1.0.0"
---

# still-motion

Audits CSS and Web Animations in a real headless browser under both default and `prefers-reduced-motion: reduce` settings. Catches the motion bugs AI-generated frontends ship most often: animations that ignore reduced-motion preferences, infinite marquees or auto-playing videos with no pause control, large vestibular-triggering motion, layout-thrashing keyframes, and forced smooth scrolling.

Read-only by default: renders both motion preferences without clicking controls or submitting forms.

## When to use

- After generating an animated landing page, hero, marquee, or dashboard with an AI coding assistant.
- When verifying WCAG 2.2.2 (Pause, Stop, Hide) and WCAG 2.3.3 (Animation from Interactions) before launch.
- When checking whether animations trigger layout thrashing (`width`, `height`, `top`, `left`, `margin`, `padding`) instead of GPU-composited `transform` and `opacity`.

Do not use this skill for responsive overflow sweeps (use `squeeze`), keyboard focus audits (use `tab-trap`), or dark mode contrast checks (use `dark-check`).

## Workflow

Follow these steps in order. Report measured animations and stylesheets, not guesses.

### Step 1: Run the dual-preference browser audit (or static fallback)

1. If a live URL or local dev server is available, run the bundled Chromium script:
   ```bash
   node scripts/motion_audit.mjs <url> [output-dir]
   ```
2. If no headless browser is available, run the static CSS/HTML fallback:
   ```bash
   node scripts/motion_audit.mjs --static <file-or-dir>
   ```
   State clearly at the top of your report which mode ran. Static CSS scanning catches missing `@media (prefers-reduced-motion: reduce)` blocks, `scroll-behavior: smooth`, and layout-thrashing `@keyframes`, but CANNOT measure runtime Web Animations API calls, JS-driven `requestAnimationFrame` loops, or rendered viewport coverage (>= 25% area).

**Done when:** You have a JSON evidence report comparing `no-preference` against `reduce`, or a static findings list with file and keyframe references.

### Step 2: Classify every finding by severity, rule code, and WCAG / performance impact

Read `references/rules.md` for exact thresholds and false-positive guardrails. Group findings under:

- **Hard failures (must fix before shipping):**
  - `REDUCED_MOTION_IGNORED` (OS pref / WCAG 2.3.3): Under `prefers-reduced-motion: reduce`, a visible animation still runs with duration > 50 ms or infinite iterations.
  - `UNPAUSABLE_INFINITE` (WCAG 2.2.2 Pause, Stop, Hide): Under normal motion, an infinite animation or auto-playing `<video>` runs without a keyboard-accessible pause/stop control or native `controls`.
  - `VESTIBULAR_LARGE_MOTION` (WCAG 2.3.3): A large element (>= 25% viewport width or height) animates `transform`/`translate`/`scale`/`rotate` and stays active under `reduce`.
  - `FORCED_SMOOTH_SCROLL` (OS pref): `html` or `body` keeps `scroll-behavior: smooth` active under `reduce`.
- **Review findings (performance / jank):**
  - `LAYOUT_THRASH`: Keyframes or active animations animate layout properties (`width`, `height`, `top`, `left`, `right`, `bottom`, `margin`, `padding`, `font-size`, `border-width`) instead of GPU-composited `transform` and `opacity`.

**Done when:** Every finding cites its selector or keyframe name, rule code, WCAG/performance impact, and measured duration/properties.

### Step 3: Provide minimal safe motion fixes that preserve state feedback

Never break visibility or state cues when disabling motion:

- Wrap decorative or large-area motion in `@media (prefers-reduced-motion: no-preference)` or add a targeted `@media (prefers-reduced-motion: reduce)` reset (`animation: none !important; transition-duration: 0.01ms !important; scroll-behavior: auto !important;`). Ensure elements that animate from `opacity: 0` default to `opacity: 1` when animation is disabled so content never stays hidden.
- Add a keyboard-accessible `<button type="button">Pause animation</button>` (or native `controls` on `<video>`) that toggles `animation-play-state: paused` / `video.pause()` for any infinite marquee or loop lasting over 5 seconds.
- Rewrite `top`/`left`/`width`/`height`/`margin` keyframes to GPU-composited `transform: translate3d(...)` / `scale(...)` and `opacity`.

**Done when:** Every finding has a concrete, minimal CSS/HTML diff that preserves readable final states.

### Step 4: Verify under both preferences

After approved fixes are applied, re-run `node scripts/motion_audit.mjs <url>` and confirm:
1. `reducedActiveCount` drops to 0 (or <= 50 ms essential state feedback only) and all hard findings drop to 0.
2. Content that previously faded or slid in remains immediately visible (`opacity: 1`, on-screen) under `reduce`.
3. Pause controls work via both pointer and keyboard (`Enter`/`Space`).

## Output contract

Structure every audit response with these five sections:
1. **Audit mode & scope** (Dual-preference browser render vs Static CSS fallback; what static cannot prove).
2. **Findings table** (Rule code, Severity, WCAG / Perf, Selector / Keyframe, Evidence).
3. **Minimal safe fixes** (Concrete CSS/HTML diffs for reduced motion, pause controls, and GPU-composited keyframes).
4. **Dual-preference verification steps** (Exact re-run command, final-state visibility check under `reduce`, keyboard pause check).
5. **Not tested** (Explicit limits: scroll-triggered JS animations requiring user scroll, WebGL/canvas loops, animated GIFs/Lottie unless DOM-driven).

## References

- `references/rules.md`: Rule codes, thresholds, WCAG mappings, and fix patterns.
- `scripts/motion_audit.mjs`: Portable Playwright dual-preference Chromium auditor and static CSS fallback.

Skill by Shreeraj Narwade, shreerajnarwade.com
