# Changelog

## Unreleased

- Renamed from `drift-guard` to `drift-triage`, so it no longer shares a name with another plugin's always-on agent, and the name says what it does: sorts each difference into misuse or new pattern. Install it again as `drift-triage@claude-skills`. Existing `drift-guard-ignore` comments and `.driftguard.json` files still work; new ones can use `drift-triage-ignore` and `.drifttriage.json`.
- Inline styles now report colours inside shorthands: `background`, `border`, `borderTop` and the other sides, `outline`, `boxShadow`, `fill` and `stroke`. Before, `style={{ background: "#2564eb" }}` was not flagged at all.
- Tokens and CSS declarations written several to a line (`:root{--a:#fff;--b:16px}` or `.promo{color:#f00;padding:17px}`) are all read. Before, only the first one counted, so compact or minified CSS lost most of its tokens.
- CSS comments no longer shift the line numbers of the tokens after them.
- Added fixture tests (`tests/test_scanners.py`) that fail on v1.0.1 and pass now.
- README explains how drift-triage and taste-lock differ and work together.
- Replaced em dashes in the skill text. The bucket labels now read `Misuse: Drop-in Fix` and `Misuse: Extend Existing`.

## v1.0.1 (2026-11-29)

- Description shortened to 188 characters and written in the third person, so Claude.ai accepts the upload.
- Script commands now read `python "<skill-dir>/scripts/drift_scan.py" --root . ...`, so they work from the project root. The script also stops with a clear message if `--root` points at the skill folder itself.
- Clear one-line errors (exit code 2) instead of tracebacks or git usage text: not a git repo, git missing, a bad `git diff` range, a missing `--paths` entry, or a bad `--root`.
- Files being checked are no longer listed as their own peer screens.
- Added fixed rules for the four verdicts (High Drift, Needs Design Review, Minor Drift, Clean), so two runs on the same diff reach the same verdict.
- Tailwind default palette classes (for example `bg-blue-600`) are now resolved to their hex value and matched to the nearest token. A project token that redefines the step wins; otherwise the v3 or v4 default palette is used, matching the detected stack. The palette lives in `scripts/tailwind-default-palette.json`, read from next to the script.
- Defined "near": within 2px for lengths and an RGB distance of 30 for colours. Values further away (up to 8px or 75) are labelled `closest only` and are not drop-in fixes.
- NOTICE: removed a dead link.

## v1.0.0 (2026-11-29)

- Initial release, as `drift-guard`.
- Added hybrid inventory and diff scanner (`scripts/drift_scan.py`, Python 3 stdlib only) supporting CSS custom properties, Tailwind v3/v4 (`@theme`), SCSS variables, W3C/Style Dictionary JSON tokens, and component catalogs across React/JSX/TSX, Vue, and Svelte.
- Added multi-stack discovery and manual fallback rules (`references/STACK-DETECTION.md`).
- Added the "New pattern or misuse of an existing one?" classification rubric (`references/CLASSIFICATION-RUBRIC.md`).
- Added the UX-lead triage report template (`references/REPORT-TEMPLATE.md`).
- Packaged under CC BY-NC 4.0 for Claude Code marketplace, Claude.ai/Desktop zip upload, OpenAI Codex, Cursor, Gemini CLI, OpenCode, GitHub Copilot, and `npx skills`.
