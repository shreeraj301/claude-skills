# dark-check rules and thresholds

## Rule codes

| Code | Severity | WCAG | Measured condition |
|---|---|---|---|
| `NO_DARK_ADAPTATION` | Hard | Theme | Root effective background luminance stays > 0.85 in dark mode. |
| `DARK_TEXT_CONTRAST` | Hard | 1.4.3 Contrast (Minimum) | Visible text contrast ratio < 4.5:1 (normal) or < 3.0:1 (large: >= 24 px regular, or >= 18.66 px bold >= 700). Tagged `regressionFromLight` when it passed in light mode. |
| `STUCK_LIGHT_SURFACE` | Hard | Theme | On a dark root (luminance < 0.25), a visible container/card/input/table (>= 120 x 36 px) keeps an effective background luminance > 0.80. |
| `VANISHING_BOUNDARY` | Hard | 1.4.11 Non-Text Contrast | In dark mode, an `input`, `textarea`, or `select` has both border-vs-parent contrast < 3.0:1 and fill-vs-parent contrast < 3.0:1. |
| `INVISIBLE_SVG` | Hard | 1.4.11 Non-Text Contrast | In dark mode, an inline `<svg>` icon (max dimension <= 64 px) has computed fill/stroke luminance < 0.15 on a dark background (luminance < 0.15) with contrast < 3.0:1. |

## False-positive guardrails

- Small brand pills or badges (< 120 px wide or < 36 px tall) are excluded from `STUCK_LIGHT_SURFACE`, provided their text contrast passes.
- Effective background walks up the ancestor chain and alpha-composites translucent `rgba()` layers rather than assuming opaque backgrounds.
- Borderless ghost buttons are not flagged as `VANISHING_BOUNDARY` unless they are form inputs (`input`, `textarea`, `select`) or explicitly declare a visible border width > 0.
- SVG icons with `fill="currentColor"` or high-contrast accent colors (>= 3.0:1 against effective background) are not flagged.
