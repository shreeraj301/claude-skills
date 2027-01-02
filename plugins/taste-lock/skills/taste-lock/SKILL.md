---
name: taste-lock
description: "Keeps a per-project journal of approved and rejected UI choices and catches rejected patterns, even disguised ones, that come back. Use when a project has .taste-lock/ or on request."
license: CC-BY-NC-4.0
metadata:
  author: "Shreeraj Narwade (https://shreerajnarwade.com)"
  version: "1.1.1"
---

# Taste Lock

Maintain a project-scoped **journal** of approved (`LOCKED`) and rejected (`KILLED`) UI decisions, load it before generating any interface code, and stop rejected patterns (direct or disguised) from returning across sessions.

**Preserve existing project rule IDs verbatim:** If the project's `.taste-lock/rules.json` or `.taste-lock/journal.md` uses `TL-001`, `TL-002`, `TL-K01`, or any other ID format, cite those **exact IDs** in every audit, fix, and summary. Never rename `TL-001` to `TL-K01`, and never reference rule IDs that do not exist in the project's files.

Never invent aesthetic bans on your own. Only lock or kill patterns grounded in the project's existing design system or the user's explicit approvals and rejections.

## 1. Choose the active mode

Inspect the workspace for `.taste-lock/journal.md` and `.taste-lock/rules.json`, then run the mode that fits the request (multiple modes can run in one turn, for example, `Pre-Build Load` -> generate UI -> `Post-Gen Check`):

- **No `.taste-lock/` and the user has not asked for Taste Lock:** do nothing. Never create `.taste-lock/` files just because a task touches UI.
- **Init:** The user asks to set up Taste Lock, or asks you to remember a design decision in a project that has UI code but no `.taste-lock/`. Ask once before creating the folder.
- **Capture:** `.taste-lock/` exists (or Init just ran) and the user approves, keeps, tweaks, or rejects a visual, layout, typographic, color, motion, or copy choice (*"kill that gradient"*, *"lose the shadows"*, *"keep this card style"*).
- **Pre-Build Load:** Any task that designs, builds, restyles, or edits UI files in a project with `.taste-lock/journal.md`.
- **Post-Gen Check:** Immediately after writing or modifying UI code in a project with `.taste-lock/`, or when asked to audit files against the journal.
- **Chat-only (no shell or project files, for example Claude.ai):** follow [Chat-only mode](#6-chat-only-mode-no-shell-or-project-files) instead of writing files.

`<skill>` below is the directory holding this `SKILL.md`. Scripts need Python 3.9+ and no other packages.

## 2. Init: bootstrap project memory

1. Confirm the project has UI code (components, pages, stylesheets) and the user has opted in. Read [`references/JOURNAL-SCHEMA.md`](references/JOURNAL-SCHEMA.md).
2. Inspect existing design tokens, CSS/Tailwind config, and core UI components in the project to draft an initial `.taste-lock/journal.md` and `.taste-lock/rules.json` (seeding any clear existing palette, fonts, and surface choices as `LOCKED` entries, or leaving sections ready if starting greenfield).
3. Run validation from the project root (`<skill>` is the directory holding this `SKILL.md`):
   ```bash
   python "<skill>/scripts/check_taste.py" --project . --validate
   ```
4. Read [`references/CROSS-TOOL-SETUP.md`](references/CROSS-TOOL-SETUP.md) and ask the user once whether to add lightweight session pointers to `CLAUDE.md`, `AGENTS.md`, or `.cursor/rules/taste-lock.mdc`. Edit those files only if the user agrees.

*Done when:* `.taste-lock/journal.md` and `.taste-lock/rules.json` exist and `--validate` exits `0`.

## 3. Capture: record approved and rejected decisions

1. Read [`references/JOURNAL-SCHEMA.md`](references/JOURNAL-SCHEMA.md) and inspect the target component, stylesheet, or `git diff` so the entry captures concrete code or tokens rather than vague adjectives.
2. Classify each decision:
   - **`LOCKED` (`TL-Lxx`):** Positive specification, exact code/token anchor (`file:line` or fenced snippet), and rationale. If locking a project palette or typeface, update `token_lock` (`allowed_colors` / `allowed_fonts`) in `.taste-lock/rules.json` only after confirming existing files won't break or scoping `allow_paths` for legacy/vendor code.
   - **`KILLED` (`TL-Kxx`):** Rejected pattern + concrete bad snippet, **mandatory positive replacement (`Use instead -> TL-Lxx` or concrete alternative)**, and rationale.
   - **`EXCEPTION` (`TL-Exx`):** Scoped allowance (exact paths or `rule_ids`) when an intentional exception should bypass a rule.
3. For every `KILLED` entry, read [`references/PATTERN-SIGNATURES.md`](references/PATTERN-SIGNATURES.md) and write both direct `patterns` and `disguised_patterns` into `.taste-lock/rules.json` (for example, expanding a killed `linear-gradient` hero to also catch `radial-gradient`, `bg-clip-text`, blurred glow orbs, and SVG gradients). Set `"audit_only": true` only if the rule is purely structural or editorial with no reliable static signature.
4. If a new decision reverses an older `LOCKED` or `KILLED` entry, mark the old heading `[SUPERSEDED by TL-xxx]` in `journal.md` and either remove its rule from `rules.json` or set `"enabled": false` on it, rather than leaving contradictory active rules. The validator accepts `[SUPERSEDED]`, `[SUPERSEDED by TL-xxx]`, `[ARCHIVED]` and `[RETIRED]`, and warns if a superseded entry still has an enabled rule.
5. Run `python "<skill>/scripts/check_taste.py" --project . --validate` and confirm exit `0`.

*Done when:* Every captured decision has a unique ID, concrete anchor, positive target, matching `rules.json` signature (when static), and passing validation.

## 4. Pre-Build Load: load locked baseline and catch prompt conflicts

Run this step **before** proposing layouts or writing UI code whenever `.taste-lock/journal.md` exists:

1. Read `.taste-lock/journal.md` in full.
2. Extract the active **Locked Baseline** (palette, fonts, surfaces, radii, layout rules, copy tone) and frame generation around those positive targets rather than repeating killed terms while coding.
3. Check the user's new request for an **intent conflict** against `KILLED` entries (for instance, *"make the pricing card pop"* when shadows, gradients, or glows are `KILLED`).
4. If a conflict exists, **stop before coding** and tell the user:
   - Which `TL-Kxx` entry conflicts and why.
   - 2–3 ways to achieve their goal using `LOCKED` primitives (e.g., border weight, typographic contrast, paper tint step).
   - Ask whether to stay compliant or explicitly supersede/add a scoped `TL-Exx` exception.

*Done when:* The locked baseline is in context and any prompt-vs-journal conflict is resolved or explicitly approved by the user.

## 5. Post-Gen Check: two-stage regression gate

Run this step **after every UI generation or edit** before presenting work as complete:

1. **Stage 1: Deterministic scan:**
   ```bash
   python "<skill>/scripts/check_taste.py" --project . --diff --since main
   ```
   `--diff` alone only sees uncommitted and untracked files. Add `--since <base>` (the branch or commit the work started from) so files already committed in this task are checked too. Pass `--files <paths...>` for specific files or directories, or `--all` for a full-repo audit.
2. **Stage 2: Semantic & visual audit:** Read [`references/REGRESSION-AUDIT.md`](references/REGRESSION-AUDIT.md). Walk every active `TL-Kxx` and `TL-Lxx` entry in `journal.md` against the touched files (and rendered screenshots/DOM if a browser tool is available) to catch disguised equivalents that static patterns miss (layout templates, inline styles such as React `style={{ boxShadow: ... }}`, SVG workarounds, copy tone drift).
3. If either stage flags a regression:
   - Fix violations introduced in the current task using each rule's `LOCKED` replacement, then re-run `check_taste.py` until clean.
   - If fixing would violate an explicit user instruction in the prompt, flag the conflict (`TL-Kxx`, `file:line`, and replacement option) instead of silently shipping or overriding it.
   - Never add an inline `taste-lock-allow` comment unless an existing `TL-Exx` entry in `journal.md` authorizes it.
4. End your response with the **`Taste Lock Check`** summary block defined in [`references/REGRESSION-AUDIT.md`](references/REGRESSION-AUDIT.md).

*Done when:* `check_taste.py` exits `0` (or remaining items are explicitly flagged user-approved exceptions), every `KILLED` entry is audited, and the `Taste Lock Check` summary is reported.

## 6. Chat-only mode (no shell or project files)

On Claude.ai or any chat without a shell or persistent project files, the regex gate and saved files are not available. Say so once, then:

1. Ask the user to paste their `journal.md` (or keep it as a Project knowledge file) at the start of UI work. If they have none, offer to start one in the chat.
2. **Pre-Build Load** and the intent-conflict check work as written, from the pasted journal.
3. **Capture:** write new or updated `TL-Lxx` / `TL-Kxx` / `TL-Exx` entries in [`references/JOURNAL-SCHEMA.md`](references/JOURNAL-SCHEMA.md) format as one Markdown block the user can copy back into their journal. Never claim a decision was saved.
4. **Post-Gen Check:** run only Stage 2 by hand. Read [`references/PATTERN-SIGNATURES.md`](references/PATTERN-SIGNATURES.md) and check the generated code for direct and disguised forms of every `KILLED` entry, then report the `Taste Lock Check` block, marking Stage 1 as `not run (no shell)`.

*Done when:* the user has the updated journal text to save, and the check states that only the manual audit ran.

---

Licensed under [CC BY-NC 4.0](LICENSE). Skill by Shreeraj Narwade, shreerajnarwade.com. See [NOTICE](NOTICE).
