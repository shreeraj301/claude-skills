# Changelog

## Unreleased

- `static_audit.py` flags dialogs with no accessible name (`NAMELESS_DIALOG`). The tree showed `dialog ""` before, but nothing reported it.
- SKILL.md and README now say which agents this models: agents that read and act through the accessibility tree. Screenshot-only agents are out of scope, and the README says so.
- Added fixture tests (`tests/test_scanners.py`) with a broken page and its repaired version, which must audit clean.
- Replaced em dashes in the skill text. The static label now reads `[Simulated A11y Tree: static parse without runtime CSS/JS]`.

## v1.0.1 (2026-11-29)

- Description shortened to 197 characters and written in the third person, so Claude.ai accepts the upload.
- `probe_step.mjs run` now keeps going after a `STUCK` step, so one run lists every blocker in a task. Failures after the first are marked `after_stuck`. `--stop-on-stuck` restores the old behaviour.
- Pages open with `domcontentloaded`, then try `load` and a short network-quiet wait, instead of waiting for `networkidle` only. Sites that poll or keep websockets open no longer crash the run.
- A page that fails to load is logged as an `ERROR` task and the run moves on. `trace.json` is always written, even after a fatal error.
- Controls get up to 2 s (`appearMs`) to render before being called "not exposed", so late async controls are no longer false `STUCK`s.
- Live diagnostics now catch controls revealed only by CSS `:hover` rules.
- `static_audit.py` now flags error text that is not linked to its field (`DISCONNECTED_FIELD_ERROR`) and disabled buttons with no stated reason (`DISABLED_WITHOUT_REASON`), matching `HTML-CHECKLIST.md`.
- The step field for picking one of several matches is `nth` (0-based) in docs and code; `index` is accepted as an alias.
- SKILL.md names the real video files (`run/before/video.webm`, `run/after/video.webm`) and the example counts match what the runner produces.
- Added the Playwright install line, and script commands now use `<skill-dir>/scripts/...` so they work from the project root.
- `build_report.py` labels `after_stuck` steps and treats `WRONG_TARGET`, `LOOP` and `ERROR` as failures.
- NOTICE: removed a dead link.

## v1.0.0 (2026-11-29)

- Initial release of `agent-legible`.
- Added strict Participant Mode workflow: drives live browser tasks strictly via accessibility-tree primitives, pairing per-step screenshots with `ariaSnapshot` / CDP `AXTree` dumps.
- Added `references/FAILURE-TAXONOMY.md`, `references/BROWSER-BACKENDS.md`, and `references/HTML-CHECKLIST.md` for native-first repair recipes and Claude.ai static HTML fallback.
- Added `scripts/probe_step.mjs` (Playwright runner + video recording + DOM-vs-a11y diagnostics), `scripts/static_audit.py` (zero-dependency HTML -> simulated A11y tree analyzer), `scripts/build_report.py` (standalone Before/After side-by-side HTML report), and `scripts/export_comparison.py` (optional FFmpeg split-screen MP4/GIF stitcher).
- Packaged under CC BY-NC 4.0 for Claude Code marketplace, Claude.ai/Desktop zip upload, OpenAI Codex, Cursor, Gemini CLI, OpenCode, GitHub Copilot, and `npx skills`.
