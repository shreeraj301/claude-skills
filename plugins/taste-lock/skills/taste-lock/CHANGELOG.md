# Changelog

## 1.1.1 (2027-01-02)

- The checker accepts both `TL-001` and `TL-K01` rule IDs, and the instructions keep existing project rule IDs unchanged.
- Replaced em dashes in the skill instructions, references, and changelog with plain punctuation.

## v1.1.0 - 2026-11-29

- Description shortened to 182 characters and written in the third person, so Claude.ai accepts the upload. It now triggers only when a project has `.taste-lock/` or the user asks, not on every UI task.
- Init runs only when the user opts in (asks to set up Taste Lock, or asks to remember a design decision in a project with UI code). Without `.taste-lock/` and without a request, the skill does nothing and creates no files.
- Superseding works as documented: `--validate` accepts `[SUPERSEDED by TL-xxx]` as well as `[SUPERSEDED]`, `[ARCHIVED]` and `[RETIRED]`, in any case. It warns when a superseded entry still has an enabled rule, or an active entry's rule is disabled.
- New `--hook` mode for the Claude Code `PostToolUse` hook: reads the hook JSON on stdin, scans only the edited file, prints regressions to stderr and exits 2 so Claude sees them. It stays silent in projects without `.taste-lock/`. The hook matcher now includes `MultiEdit`.
- New `--since <ref>` option for `--diff`, so files already committed on the branch are checked, not only uncommitted ones. `--diff` without it now says what it skipped.
- `forbidden_properties` now also catches React inline styles (`style={{ boxShadow: ... }}`), not only CSS `box-shadow:`.
- Added a chat-only mode for Claude.ai and other chats without a shell: the user pastes the journal, new entries come back as Markdown to save, and only the manual audit runs.
- NOTICE: removed a dead link.

## v1.0.0 - 2026-11-29

- Initial release of `taste-lock`.
- Added `.taste-lock/journal.md` and `.taste-lock/rules.json` project schema (`references/JOURNAL-SCHEMA.md`) with `LOCKED`, `KILLED`, and `EXCEPTION` entries anchored to code snippets and positive replacements.
- Added visual-mechanism family taxonomy (`references/PATTERN-SIGNATURES.md`) to catch disguised variants of rejected patterns (for example, `radial-gradient`, blurred orbs, `bg-clip-text`, and SVG gradients when a linear gradient is killed).
- Added two-stage post-generation regression gate: zero-dependency Python scanner (`scripts/check_taste.py`) plus structured semantic audit (`references/REGRESSION-AUDIT.md`).
- Added cross-tool session bootstrap templates (`references/CROSS-TOOL-SETUP.md`) for `CLAUDE.md`, `AGENTS.md`, `.cursor/rules/taste-lock.mdc`, and an opt-in Claude Code `PostToolUse` hook.
- Packaged under CC BY-NC 4.0 for Claude Code marketplace, Claude.ai/Desktop zip upload, OpenAI Codex, Cursor, Gemini CLI, OpenCode, GitHub Copilot, and `npx skills`.
