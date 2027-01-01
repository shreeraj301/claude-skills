# still-motion rules and thresholds

## Rule codes

| Code | Severity | WCAG / Perf | Measured condition |
|---|---|---|---|
| `REDUCED_MOTION_IGNORED` | Hard | 2.3.3 / OS pref | Under `prefers-reduced-motion: reduce`, a visible element has a running animation with duration > 50 ms or infinite iterations. |
| `UNPAUSABLE_INFINITE` | Hard | 2.2.2 Pause, Stop, Hide | Under default motion, a visible element has an infinite animation (or `<video autoplay>`) with no pause/stop button or native video controls on the page/container. |
| `VESTIBULAR_LARGE_MOTION` | Hard | 2.3.3 | A visible element covering >= 25% of viewport width or height animates `transform` / `translate` / `scale` / `rotate` and remains active under `reduce`. |
| `FORCED_SMOOTH_SCROLL` | Hard | OS pref | `html` or `body` keeps `scroll-behavior: smooth` when `prefers-reduced-motion: reduce` is active. |
| `LAYOUT_THRASH` | Review | Performance | A `@keyframes` rule or active Web Animation animates layout-triggering properties (`width`, `height`, `top`, `left`, `right`, `bottom`, `margin`, `padding`, `font-size`, `border-width`). |

## False-positive guardrails

- One-shot short transitions/animations (<= 5 seconds total, finite iterations) that properly stop or shorten to <= 50 ms under `reduce` are not flagged as `UNPAUSABLE_INFINITE` or `REDUCED_MOTION_IGNORED`.
- Auto-playing `<video autoplay controls>` with native controls or an explicit pause/stop `<button>` is not flagged as `UNPAUSABLE_INFINITE`.
- Animations on `display: none`, `visibility: hidden`, or zero-size elements are ignored.
