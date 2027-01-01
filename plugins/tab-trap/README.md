# tab-trap

Audits keyboard navigation in a real browser by pressing Tab and Shift+Tab to find keyboard traps, unreachable controls, invisible focus rings, obscured focus, and broken focus order.

## What it does

- **Presses Tab and Shift+Tab for real.** Steps through every focusable control in Chromium instead of guessing from static HTML.
- **Catches keyboard traps.** Flags widgets where Tab loops inside a small subset of controls or Shift+Tab stops moving backward (WCAG 2.1.2).
- **Finds unreachable controls.** Detects visible native buttons/links blocked by `tabindex="-1"` and fake clickable `<div>`/`<span>` controls with `onclick` or `cursor: pointer` (WCAG 2.1.1).
- **Measures real focus visibility and occlusion.** Compares computed styles before and during focus to catch stripped `outline: none` rings with zero visual delta (WCAG 2.4.7), and checks `document.elementsFromPoint` to catch focused controls hidden under fixed or sticky bars (WCAG 2.4.11).
- **Proves the fix without hiding controls.** Re-runs after approved native HTML/CSS fixes and checks that total keyboard-reachable controls did not silently drop.

## Who it's for

- Product designers and design engineers reviewing AI-built frontends before shipping.
- Frontend developers tired of static linters passing pages that break the moment someone presses Tab.
- Teams verifying WCAG 2.1.1, 2.1.2, 2.4.3, 2.4.7, and 2.4.11 in local dev or CI.

## Why I made it

Static accessibility linters like axe-core miss the exact keyboard failures AI coding assistants ship most often: `outline: none` with no replacement ring, clickable `<div>` cards that look like buttons, sticky headers covering focused links, and custom widgets that trap Tab. I wanted a read-only browser sweep that actually presses Tab and Shift+Tab, reports exact selectors and causes, and verifies native HTML/CSS fixes.

## What it solves

- Keyboard traps in custom inputs, menus, and sidebars.
- Clickable `<div>` and `<span>` controls unreachable by keyboard.
- Invisible focus states from bare `outline: none`.
- Sticky headers or banners covering focused elements on scroll.
- Positive `tabindex` values breaking natural DOM reading order.

## How to use it

```text
Use tab-trap on http://localhost:3000. Step through Tab and Shift+Tab, list every keyboard trap, unreachable control, invisible focus ring, obscured focus target, and focus order jump, then propose minimal native HTML/CSS fixes. Ask before editing anything, then re-run to verify.
```

Needs Node 20+ and Playwright with Chromium for live browser sweeps. Without a browser, run `node scripts/tab_audit.mjs --static <file-or-dir>` for a static HTML/CSS fallback that clearly discloses what cannot be proven without a browser. Read-only by default: never submits forms or clicks destructive buttons.

## Testing and limits

Quick and Fix-tier automated pass logged in [TESTLOG.md](TESTLOG.md) (v1.0.0, standard `docs/SKILL-TESTING.md` draft 0.6).

- **Verified:** Package, spec, agent-neutral wording, and script portability (`TT-G1`, `TT-P1`, `TT-P2`, `TT-P7`), unit tests and real Google Chrome fixture eval (`TT-G5`: 5 of 5 planted failures caught, 0 on clean, 0 on lookalike, expected hash `aef04a69daf396cf`), simulated triggering and first-sentence check (`TT-G3`: 30 of 30, 0 false fires; `TT-P4`: 30 of 30), cold run (`TT-G4`), 3 uncached repeat runs at temp 0.4 (`TT-G11`: 3 of 3 distinct, 536-char spread).
- **Gate 6 (`TT-G6`):** Quick-tier result: according to Grader A (`qwen/qwen4-35b-a3b`), the reliable grader, 3 of 3 wins, 0 ties, 0 losses against no skill. Grader B (`bot/decision`) agreed on all 3 tasks, but is unreliable: it was later found to be position-biased, picking whichever answer came second in 17 of 20 pairs in another run. Only 3 tasks were run, so this is not a full Gate 6 result under the 4-of-5 standard.
- **Tested on:** Linux, Node 24, Python 3, Google Chrome via Playwright, `nvidia/nemotron-3-ultra-550b-a55b` (arms, triggering, cold run, repeatability), `qwen/qwen4-35b-a3b` (Grader A), `bot/decision` (Grader B, later found unreliable).
- **Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, Cursor, ChatGPT, Firefox, WebKit, screen readers, Windows, macOS, Gates 7, 14, and 15, P5 and P6. The full test suite has not run yet.

## Install

**Direct download (no CLI):** [Download `tab-trap.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/tab-trap.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install tab-trap@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`tab-trap.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/tab-trap.zip) and upload it under **Settings -> Capabilities -> Skills**.
3. **OpenAI Codex:** Copy `skills/tab-trap/` into `~/.agents/skills/tab-trap/` (user-wide) or `.agents/skills/tab-trap/` (project).
4. **Cursor:** Copy `skills/tab-trap/` into `~/.cursor/skills/tab-trap/` (user-wide) or `.cursor/skills/tab-trap/` (project).
5. **Other agents that read `SKILL.md`:**
   - **Gemini CLI:** Copy `skills/tab-trap/` into `~/.gemini/skills/tab-trap/` (or run `gemini skills install https://github.com/shreeraj301/claude-skills.git`).
   - **OpenCode:** Copy `skills/tab-trap/` into `~/.config/opencode/skills/tab-trap/` (global) or `.opencode/skills/tab-trap/` (project).
   - **GitHub Copilot:** Copy `skills/tab-trap/` into `~/.copilot/skills/tab-trap/` (personal) or `.github/skills/tab-trap/` (project).
6. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill tab-trap
   ```

## Files

- [`skills/tab-trap/SKILL.md`](skills/tab-trap/SKILL.md): the workflow and output contract
- [`skills/tab-trap/references/rules.md`](skills/tab-trap/references/rules.md): rule codes, thresholds, WCAG mappings, and fix patterns
- [`skills/tab-trap/scripts/tab_audit.mjs`](skills/tab-trap/scripts/tab_audit.mjs): Playwright Chromium Tab/Shift+Tab auditor and static fallback
- [`tests/eval.mjs`](tests/eval.mjs): unit and real Chrome planted/clean/lookalike test suite
- [`evals/triggers.json`](evals/triggers.json): 30 trigger prompts (15 should-fire, 15 should-not-fire)
- [`skills/tab-trap/CHANGELOG.md`](skills/tab-trap/CHANGELOG.md): version history
- [`TESTLOG.md`](TESTLOG.md): gate table, run log, and evidence IDs

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
