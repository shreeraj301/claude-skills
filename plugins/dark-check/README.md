# dark-check

Audits dark mode in a real browser by rendering light and dark themes to catch invisible text, WCAG contrast regressions, stuck-light surfaces, vanishing input borders, and dark-on-dark SVGs.

## What it does

- **Renders both light and dark themes in Chromium.** Compares `colorScheme: 'light'` against `colorScheme: 'dark'` (plus optional `--dark-class` or `--dark-attr` toggles) and flags text that passed in light mode but regressed in dark mode.
- **Computes true alpha-composited backgrounds.** Walks up translucent ancestor layers instead of assuming opaque backgrounds, then applies exact WCAG 2.1 luminance ratios (4.5:1 normal text, 3.0:1 large text).
- **Catches stuck-light surfaces.** Flags cards, panels, tables, and inputs (>= 120 x 36 px) that stay near-white when the page switches to dark mode.
- **Checks non-text boundaries (WCAG 1.4.11).** Catches dark-mode inputs, selects, and textareas whose border and fill both drop below 3.0:1 contrast against their parent surface.
- **Finds invisible dark SVGs.** Flags inline icon SVGs with hardcoded dark fills or strokes that vanish against dark backgrounds.

## Who it's for

- Designers and frontend developers auditing AI-generated or restyled apps in dark mode.
- Teams catching dark-mode WCAG 1.4.3 and 1.4.11 regressions before release.
- Anyone tired of dark mode shipping with unreadable body copy, white flashbang cards, or disappearing form inputs.

## Why I made it

AI coding tools regularly generate clean light-mode UIs that silently break in dark mode: hardcoded `text-gray-900` text, `bg-white` cards with no `dark:` token, inputs whose borders melt into `#121826`, and inline SVGs stuck on `fill="#111"`. Static token checkers cannot compute effective alpha-composited contrast or compare light vs dark renders. I wanted a real dual-theme browser check that measures every regression and points to semantic token fixes.

## What it solves

- Unreadable dark-on-dark body copy and code blocks.
- Blinding white cards or tables stuck in light mode on a dark page.
- Form inputs whose borders vanish below 3.0:1 contrast in dark mode.
- Inline SVG icons that disappear on dark surfaces.
- One-off hex patches that accidentally break light mode.

## How to use it

```text
Use dark-check on http://localhost:3000. Render both light and dark themes, report every contrast regression, stuck-light surface, vanishing input border, and dark-on-dark SVG with exact ratios, and propose semantic CSS token fixes. Ask before editing anything, then re-run to verify both themes pass.
```

Needs Node 20+ and Playwright with Chromium for dual-theme rendering. Pass `--dark-class dark` or `--dark-attr data-theme=dark` for class/attribute dark toggles. Without a browser, run `node scripts/dark_audit.mjs --static <file-or-dir>` for a static fallback that flags light-only utility classes and hardcoded dark colors. Read-only by default.

## Testing and limits

Quick and Fix-tier automated pass logged in [TESTLOG.md](TESTLOG.md) (v1.0.0, standard `docs/SKILL-TESTING.md` draft 0.6).

- **Verified:** Package, spec, agent-neutral wording, and script portability (`DC-G1`, `DC-P1`, `DC-P2`, `DC-P7`), unit tests and real Google Chrome dual-theme eval (`DC-G5`: 4 of 4 planted failures caught including `regressionFromLight: true`, 0 on clean, 0 on lookalike, expected hash `212bc10be5e2f8db`), simulated triggering and first-sentence check (`DC-G3`: 30 of 30, 0 false fires; `DC-P4`: 30 of 30), cold run (`DC-G4`), 3 uncached repeat runs at temp 0.4 (`DC-G11`: 3 of 3 distinct, 815-char spread).
- **Gate 6 (`DC-G6`):** Quick-tier result: according to Grader A (`qwen/qwen4-35b-a3b`), the reliable grader, 3 of 3 wins, 0 ties, 0 losses against no skill. Grader B (`bot/decision`) agreed on all 3 tasks, but is unreliable: it was later found to be position-biased, picking whichever answer came second in 17 of 20 pairs in another run. Only 3 tasks were run, so this is not a full Gate 6 result under the 4-of-5 standard.
- **Tested on:** Linux, Node 24, Python 3, Google Chrome via Playwright, `nvidia/nemotron-3-ultra-550b-a55b` (arms, triggering, cold run, repeatability), `qwen/qwen4-35b-a3b` (Grader A), `bot/decision` (Grader B, later found unreliable).
- **Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, Cursor, ChatGPT, Firefox, WebKit, canvas/WebGL graphics, raster images, Windows, macOS, Gates 7, 14, and 15, P5 and P6. The full test suite has not run yet.

## Install

**Direct download (no CLI):** [Download `dark-check.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/dark-check.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install dark-check@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`dark-check.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/dark-check.zip) and upload it under **Settings -> Capabilities -> Skills**.
3. **OpenAI Codex:** Copy `skills/dark-check/` into `~/.agents/skills/dark-check/` (user-wide) or `.agents/skills/dark-check/` (project).
4. **Cursor:** Copy `skills/dark-check/` into `~/.cursor/skills/dark-check/` (user-wide) or `.cursor/skills/dark-check/` (project).
5. **Other agents that read `SKILL.md`:**
   - **Gemini CLI:** Copy `skills/dark-check/` into `~/.gemini/skills/dark-check/` (or run `gemini skills install https://github.com/shreeraj301/claude-skills.git`).
   - **OpenCode:** Copy `skills/dark-check/` into `~/.config/opencode/skills/dark-check/` (global) or `.opencode/skills/dark-check/` (project).
   - **GitHub Copilot:** Copy `skills/dark-check/` into `~/.copilot/skills/dark-check/` (personal) or `.github/skills/dark-check/` (project).
6. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill dark-check
   ```

## Files

- [`skills/dark-check/SKILL.md`](skills/dark-check/SKILL.md): the workflow and output contract
- [`skills/dark-check/references/rules.md`](skills/dark-check/references/rules.md): WCAG contrast formulas, thresholds, and false-positive guardrails
- [`skills/dark-check/scripts/dark_audit.mjs`](skills/dark-check/scripts/dark_audit.mjs): Playwright dual-theme Chromium auditor and static fallback
- [`tests/eval.mjs`](tests/eval.mjs): unit and real Chrome planted/clean/lookalike test suite
- [`evals/triggers.json`](evals/triggers.json): 30 trigger prompts (15 should-fire, 15 should-not-fire)
- [`skills/dark-check/CHANGELOG.md`](skills/dark-check/CHANGELOG.md): version history
- [`TESTLOG.md`](TESTLOG.md): gate table, run log, and evidence IDs

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
