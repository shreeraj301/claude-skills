# Craft Gate Triage Rubric and Report Template

## Severity tiers

- **Blocker (`hard`):** Must be fixed before merge. Includes dead handlers (`NOOP_HANDLER`, `DEBUG_HANDLER`, `DEAD_HREF`), fake timers (`FAKE_LOADING_DELAY`), leaked placeholders (`PLACEHOLDER_COPY`, `JSX_TODO_VISIBLE`), keyboard/focus traps (`CLICKABLE_DIV`, `OUTLINE_NONE_NO_FOCUS`), layout traps (`Z_INDEX_WAR`, `VIEWPORT_H_SCREEN`, `TRANSITION_ALL`), and decorative AI-slop cliches (`SLOP_GRADIENT_BLOB`).
- **Review (`review`):** Needs author confirmation. Includes `INDEX_KEY_INTERACTIVE` and `IMPORTANT_OVERRIDE`.

## Mechanical fixes vs design calls

- **Mechanical (safe when user asks to fix):** swap `h-screen` -> `min-h-dvh`, replace `transition-all` with explicit properties (`transition-colors`, `transition-transform`), pair `outline-none` with `focus-visible:ring-2`, replace `<div onClick>` with `<button type="button">`, lower `z-[9999]` to the app's layer scale.
- **Design/product calls (do not guess):** what a dead `onClick={() => {}}` should actually trigger, what real copy replaces `Lorem ipsum`, or which API endpoint replaces a fake `setTimeout`.

## Report template

```markdown
## Craft Gate Review: <target>

**Verdict:** Fix before merge (<N> blockers, <M> review items)

### Blockers (fix before merge)
| File:Line | Rule | Issue | Recommended fix |
| --- | --- | --- | --- |
| `src/BillingCard.tsx:42` | `NOOP_HANDLER` | Upgrade button has empty `onClick={() => {}}` | Wire to billing checkout handler or remove dead CTA |

### Review items
| File:Line | Rule | Issue | Question for author |
| --- | --- | --- | --- |

### Mechanical vs product calls
- **Mechanical fixes ready:** ...
- **Needs product/design decision:** ...
```

## Rule column

- Use a scanner rule name only when the scanner reported that rule at that `file:line`.
- For findings from the manual line-by-line pass (unused props, missing prop declarations, unused CSS classes, Vue or Svelte empty handlers the scanner did not report, table caption order, missing table headers, unpositioned ancestors), write `manual`.

## Manual-pass checks worth remembering

- Vue: `@click="() => {}"` and `v-on:click="() => {}"` are dead handlers; a single-file component without a `<script>` block leaves template names undeclared.
- Tables: `<caption>` goes directly after `<table>`; add `<thead>` and `<th scope="col">`.
- Props: a declared prop that is never used often means the component ignores its input.
- CSS: selectors that no element uses mean the intended styles never apply.
