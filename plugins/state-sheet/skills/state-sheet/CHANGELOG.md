# Changelog

## Unreleased

- One rule for which states to include: every state the screen will really meet, and nothing else. No target count, no swapping to fill slots.
- The swap pool is now seven extra states, `P01` to `P07`, added whenever they apply.
- Added environment variants: `V2` narrow width and 400% zoom (WCAG 2.2 reflow at 320 CSS px) on every sheet, plus `V1` dark mode and `V3` right-to-left when the product supports them.
- Replaced em dashes in the skill text. Kept the dash glyph only where it is the suggested UI value for missing data.

## v1.0.1 (2026-11-29)

- Description shortened to 194 characters and written in the third person, so Claude.ai accepts the upload. It no longer promises "~14 states".
- One rule for the state count everywhere: up to 15 core states (`S01`–`S15`, swapping in pool states for any that do not apply, never inventing one), plus the conditional addenda `S16` (forms and inputs) and `S17` (micro-states) when the screen has those controls. The sheet header reports `<core> core + <addenda> conditional`.
- The swap pool now applies to any `N/A` core state, matching SKILL.md (it was limited to `S05`, `S10`, `S11` and `S13`).
- Fixed stress fixtures so the stated lengths are true: the 40-character name is now `Alexandria Featherstone-Montague-Vaughan`, the 90-character title gained `, EU`, and the email and ID show their real lengths.
- Fixed the translation examples: `Save` is `Speichern` (`Änderungen speichern` is `Save changes`), each pair shows its real growth, and the guidance now says about +35% for sentences while short labels can double or more.
- The HTML board instructions no longer name a specific product.
- NOTICE: removed a dead link.

## v1.0.0 (2026-11-29)

- Initial release of `state-sheet`.
- Added pre-build visual grounding workflow from either a single screenshot or a Figma frame (via Figma MCP when connected, with PNG fallback).
- Added 17-entry adaptable state catalog in `references/STATE-CATALOG.md` covering loading, first-use vs filtered empty, full vs partial errors, offline, permissions, partial data, missing avatar/media, 40-char names, 1 vs 1,000 scale, +35% translated copy, success/undo, form validation states, and interactive micro-states.
- Added state-specific UX copy formulas, tone guide, banned cliché table, and test fixtures in `references/COPY-RULES.md`.
- Added Markdown handoff matrix template, self-contained HTML Figma-page contact sheet layout spec, and opt-in Figma canvas guidance in `references/OUTPUT-FORMAT.md`.
- Packaged under CC BY-NC 4.0 for Claude Code marketplace, Claude.ai/Desktop zip upload, OpenAI Codex, Cursor, Gemini CLI, OpenCode, GitHub Copilot, and `npx skills`.
