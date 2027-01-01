---
name: craft-gate
description: "Audits AI-generated UI component code for fake handlers, placeholder data, fragile focus or layout traps, and visual slop before merge. Use when reviewing agent-built components or frontend PRs."
license: CC-BY-NC-4.0
metadata:
  author: "Shreeraj Narwade (https://shreerajnarwade.com)"
  version: "1.1.0"
---

# Craft Gate

Audit AI-generated UI component code before merge to catch the engineering defects coding agents routinely ship: dead click handlers, placeholder demo copy, fake loading timers, broken keyboard and focus traps, layout problems, invalid markup, and visual-slop tells.

Run read-only by default: deliver the file-and-line review first, and edit component code only if the user explicitly asks to apply fixes. Every finding must cite an exact file and line inspected in this session.

## 1. Pin the review scope

Identify the files to audit:
1. **Changed component files** (git diff or PR branch) if inside a repo with pending changes.
2. **Explicit files or directories** named by the user (JSX, TSX, Vue, Svelte, HTML, or CSS).

Include stylesheets that the components rely on. Exclude test files, mocks, and Storybook fixtures unless the user explicitly asks to scan them.

Done when the exact list of files to review is confirmed.

## 2. Run the scanner as a starting point

Run the bundled Python stdlib scanner from the skill folder:

```bash
python3 scripts/craft_scan.py <target-path> --json
```

Treat its findings as leads, not as the review. The scanner only knows a fixed rule list (`NOOP_HANDLER`, `DEBUG_HANDLER`, `DEAD_HREF`, `FAKE_LOADING_DELAY`, `PLACEHOLDER_COPY`, `JSX_TODO_VISIBLE`, `CLICKABLE_DIV`, `OUTLINE_NONE_NO_FOCUS`, `Z_INDEX_WAR`, `VIEWPORT_H_SCREEN`, `TRANSITION_ALL`, `INDEX_KEY_INTERACTIVE`, `SLOP_GRADIENT_BLOB`, `IMPORTANT_OVERRIDE`), so it misses defects outside that list.

Done when the JSON findings list is captured.

## 3. Do your own line-by-line pass

Read every in-scope file from the first line to the last, including files and lines the scanner did not flag. For each file check at least:

- **Props and data flow:** a declared prop that is never read or rendered (for example a `query` prop while the input is uncontrolled); a prop or variable used in the template but never declared (for example a Vue single-file component with no `<script>` block, or a React component that uses an undeclared name).
- **Handlers in every framework:** empty or debug-only handlers written as JSX `onClick={() => {}}`, Vue `@click="() => {}"` or `v-on:click="() => {}"`, or Svelte `on:click={() => {}}`; handlers that only call `console.log` or `alert`.
- **Cross-file wiring:** a CSS class or id defined in a stylesheet that no element in the components uses, or a class used in markup that no stylesheet defines when the styles clearly belong together.
- **Markup semantics:** `<caption>` must be the first child of `<table>`; data tables need `<thead>` with `<th scope="col">`; repeated identical button labels (such as "Delete" per row) need a name that says which row; lists of interactive rows need stable keys.
- **Forms and controls:** inputs without labels, buttons that submit unintentionally, links that do not navigate.
- **Layout and positioning:** an absolutely positioned element whose ancestors are all unpositioned; fixed viewport heights; extreme z-index values.
- **Placeholders and copy:** demo names, sample data, visible TODO markers. Ignore anything that appears only inside a code comment.

Also confirm each scanner hit against the surrounding code and drop it only when the code clearly shows it is intentional, stating why.

Do not pad the review with preferences (naming style, inline types, missing test ids) or with features the component never claimed to have. Report a missing feature only when the code itself shows it is broken, such as a prop that is accepted but ignored.

Done when every file has been read in full and each candidate finding is confirmed or dropped with a reason.

## 4. Triage and report

Use [references/rubric.md](references/rubric.md) for severity and the report template.

- Overall verdict: `Ship` (0 blockers), `Fix before merge` (1 or more blockers), or `Review needed` (0 blockers, review items only). Say `Ship` only when both the scanner and your own pass found nothing real.
- In the Rule column, use a scanner rule name only when the scanner reported that rule at that location. For anything found in your own pass, write `manual` in the Rule column.
- Cite `file:line` for every finding.
- Separate mechanical fixes (safe to apply when asked) from product or design calls (ask the author).

If the user asks to apply the mechanical fixes, make only the approved edits and re-run the scanner to confirm no hard scanner findings remain.

Done when the report is delivered (and if fixes were requested, the rescan is reported).

## Guardrails

- Never fabricate file paths, line numbers, or defects not present in the inspected code.
- Never attribute a scanner rule name to a finding the scanner did not report.
- Never silently rewrite components during a review request; report first.
- Keep scope focused on component craft and wiring, not design-system token audits or full viewport screenshot sweeps.

---

Skill by Shreeraj Narwade, shreerajnarwade.com
