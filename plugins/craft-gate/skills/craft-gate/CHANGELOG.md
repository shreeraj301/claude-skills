# Changelog

## 1.0.0 - 2027-01-01
- Initial release of `craft-gate`.
- Added deterministic Python stdlib scanner `scripts/craft_scan.py` checking 14 AI-generated UI component engineering defects across JSX/TSX/Vue/Svelte/HTML/CSS.
- Added severity rubric and PR-ready review template.

## 1.1.0 - 2027-01-02
- Scanner output is now a starting point; the skill adds its own line-by-line pass for unused props, missing prop declarations, unused CSS, Vue and Svelte empty handlers, table semantics, and unpositioned ancestors.
- Rule names may be used only when the scanner reported them; manual findings are marked `manual`.
- `scripts/craft_scan.py` now flags Vue empty-arrow handlers (`@click="() => {}"`, `v-on:click="() => {}"`) as `NOOP_HANDLER`; fixture `p11_vue_empty_arrow_handler.vue` added.
