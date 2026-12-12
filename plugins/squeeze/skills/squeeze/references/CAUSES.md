# Diagnose the CSS causing each break

Computed geometry proves the symptom, not the source of the declaration. In a local workspace, inspect the matched CSS and media/container query in DevTools or search the source using the selector and computed property. Cite the authored file/line only after finding it. Confirm a suspected declaration by toggling it in the local test browser and rechecking the same two neighboring widths. If attribution is uncertain, say “likely” and keep the geometry and selector.

| Symptom | Check at the failing width | Smallest candidate fix to verify |
| --- | --- | --- |
| Rigid width or minimum | The used width exceeds the available inline size; check authored width or min-width, not merely the computed pixel value. | Replace a fixed width with max-inline-size: 100%; preserve the intended maximum. |
| Oversized image/video | Intrinsic or authored width exceeds its parent; effective max-width is none or too large. | Add max-inline-size: 100% and preserve aspect ratio. |
| Unbroken text | Text rect exceeds the padding box, even though box width fits; check the actual token and wrapping rules. | Apply overflow-wrap: anywhere to that content, not word-break everywhere. |
| Flex item will not shrink | Parent is flex; item min-width is auto, or flex-shrink is 0; compare min-content to available size. | Try min-inline-size: 0 on the item, then confirm that its content can wrap. |
| Grid track will not shrink | Authored 1fr track has an automatic minimum; compare child min-content width with track. | Use minmax(0,1fr) on the affected track where safe. |
| Full-width box plus padding | Authored 100vw, or width: 100% on a content-box element, plus scrollbar/padding/border. | Use available container width and border-box; verify with vertical scrolling. |
| Negative margins/off-canvas | Box crosses either edge; inspect inset, margins, transform, intended menu state, and root scroll. | Bound the local animation or positioning; do not hide overflow on the whole page. |
| Nav wraps into fixed header | Additional navigation line intersects hero; nav flex-wrap and header height determine if it can grow. | Allow header to grow, or use an accessible menu before collision. |
| Absolute-positioned overlap | Same-coordinate collision; inspect containing block and fixed left/right/inset. | Prefer flow or constrain the offset to its container. |
| Type is rigid at narrow width | Inspect authored font-size, line-height, and box dimension, especially fixed height. | Let the box grow or choose tested rem/clamp values without disabling zoom. |
| Label nowrap or ellipsis | Text rect spills or clips; inspect white-space, text-overflow and available accessible name. | Permit wrapping or provide the whole name and room at narrow widths. |
| Sticky overlay covers a control | Compare hit-test winner with geometry and stacking at centered/top scroll. | Reserve vertical space, reposition overlay, or use scroll-margin for anchor/focus landings. |

Primary references: [MDN min-width](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/min-width), [minmax](https://developer.mozilla.org/en-US/docs/Web/CSS/minmax), [overflow-wrap](https://developer.mozilla.org/en-US/docs/Web/CSS/overflow-wrap), [overflow](https://developer.mozilla.org/en-US/docs/Web/CSS/overflow), [clamp](https://developer.mozilla.org/en-US/docs/Web/CSS/clamp), [container queries](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_containment/Container_queries). See practical overflow diagnoses by [viewport.al](https://viewport.al/guides/fix-horizontal-scroll-on-iphone) and [Polypane](https://polypane.app/blog/strategies-for-dealing-with-horizontal-overflows/).
