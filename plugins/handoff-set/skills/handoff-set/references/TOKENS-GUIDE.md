# Tokens and tolerances

Use [DTCG 2025.10](https://www.designtokens.org/tr/2025.10/format/) $type and $value. Observed property values get scale names and usage locations. Review compound shadows, raw values, breakpoints, aliases and dark modes manually. Avoid automatically merging near-duplicates.

Compare approved key visibility, text after whitespace normalization, font properties, painted text/background/top-border colors, box dimensions and simple sibling spacing at the same viewport, data, browser and font environment. CSS RGB uses ΔE00 ≤ 2 and exact alpha based on [Sharma's reference](https://www.ece.rochester.edu/~gsharma/ciede2000/); unsupported color spaces compare as strings. Width, height and sibling gap allow ±2 CSS px; a border without paint is not a color snag.

See [Document.getAnimations](https://developer.mozilla.org/en-US/docs/Web/API/Document/getAnimations). Combine runtime samples with source review because reduced motion and unexercised triggers can hide animations.
