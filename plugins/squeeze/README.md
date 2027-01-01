# squeeze

Sweeps a page across every common width from 1920 to 320 px and measures where the layout breaks: sideways scrolling, elements overlapping, text spilling out of its box or getting clipped, and controls too small to tap. It shows the exact failing width range, the element, the likely CSS cause and the smallest fix, then sweeps again after an approved change to prove it.

## What it does

- **Sweeps the in-between widths.** 202 sampled widths by default, refined around every change, or every integer width with `--exhaustive`. Breakpoints you declare, or that it reads from your CSS, get their neighbours tested too.
- **Measures, not guesses.** Page overflow, overlap, text containment, clipping, tap targets and line length come from real browser geometry, with screenshot evidence at the worst width.
- **Explains the cause.** Each hard finding names a selector and a grounded or explicitly likely CSS cause (fixed widths, flex minimum widths, nowrap, grid tracks).
- **Stress-tests text spacing.** Applies the W3C text-spacing values at 1440, 768 and 390 px and counts only new failures.
- **Proves the fix.** Re-runs with the same settings, compares ranges and checks that no heading, link, image or control disappeared. A CI gate fails only on new hard findings measured in both runs.

## Who it's for

- Designers and developers shipping responsive sites, especially AI-built ones checked only at a few preview sizes.
- Front-end reviewers who want width ranges and causes instead of "it looks broken on my phone".
- Teams that want a responsive regression check in CI.

## Why I made it

Most layouts get checked at three widths: desktop, tablet, phone. The bugs live in between, at 713 px or 862 px, where a nav wraps into the logo or a row of buttons pushes the page sideways. AI-built pages make this worse, because they look right in the one preview they were generated for. I wanted a sweep that measures every width, tells me exactly where and why it breaks, and proves the fix without hiding content to pass.

## What it solves

- Horizontal scrolling and overlaps at widths nobody previewed.
- Labels and text clipped or spilling out of buttons and cards.
- "Fixed" layouts that quietly removed content to stop overflowing.
- Responsive regressions slipping into production.

## How to use it

```text
Use squeeze on http://localhost:3000. Sweep from 1920 to 320 px. Where the page scrolls sideways, overlaps or spills text, show me the element, the CSS that caused it and the fix. Ask before you change anything, then sweep again to prove it.
```

Needs Node 20+, Python 3.9+ and Playwright with Chromium in the project you run it from (`npm i -D playwright && npx playwright install chromium`). Add `--browser webkit` for a second engine. Without a browser it reads pasted HTML and CSS for likely causes only and says nothing was measured. It never accepts cookie banners, signs in or deletes content to pass.

## Install

**Direct download (no CLI):** [Download `squeeze.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/squeeze.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install squeeze@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`squeeze.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/squeeze.zip) and upload it under **Settings → Capabilities → Skills**.
3. **OpenAI Codex:** Copy `skills/squeeze/` into `~/.agents/skills/squeeze/` (user-wide) or `.agents/skills/squeeze/` (project).
4. **Cursor:** Copy `skills/squeeze/` into `~/.cursor/skills/squeeze/` (user-wide) or `.cursor/skills/squeeze/` (project).
5. **Other agents that read `SKILL.md`:**
   - **Gemini CLI:** Copy `skills/squeeze/` into `~/.gemini/skills/squeeze/` (or run `gemini skills install https://github.com/shreeraj301/claude-skills.git`).
   - **OpenCode:** Copy `skills/squeeze/` into `~/.config/opencode/skills/squeeze/` (global) or `.opencode/skills/squeeze/` (project).
   - **GitHub Copilot:** Copy `skills/squeeze/` into `~/.copilot/skills/squeeze/` (personal) or `.github/skills/squeeze/` (project).
6. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill squeeze
   ```

## Tested on

- Synthetic fixtures in [`tests/`](tests/README.md): five planted break ranges found exactly, zero on the repaired version with all content kept, plus clean, clipped, carousel, delayed-resize, one-pixel and text-spacing cases.
- A real read-only sweep of a live, well-built portfolio page. Version 1.1.0 reported 71 hard findings that a visual check showed were not visible problems (tight leading, `text-box-trim` and long headlines). Version 1.1.1 reports 1, a text-spacing overlap at 768 px.
- The MIT-licensed Start Bootstrap Landing Page, read-only.
- Not tested: real devices, browser zoom, content inside frames or canvas, Claude.ai upload.

## How it differs

[phonefix](https://github.com/kp6801-ai/phonefix) and [mobile-ux-fixer](https://github.com/mediawave-dev/mobile-ux-fixer) test a fixed set of device widths. Emil Kowalski's [break-ui](https://github.com/emilkowalski/skills/tree/main/skills/break-ui) stress-tests components with worst-case data. squeeze sweeps the whole width range and measures every failure in between. It does not audit navigation, tokens or content; pair it with [wayfind](../wayfind/README.md) for navigation.

## Testing and limits

Full automated pass logged in [TESTLOG.md](TESTLOG.md) (v1.1.1, standard `docs/SKILL-TESTING.md` draft 0.6).

- **Verified:** Package, spec, and portability checks (`SQ-G1`, `SQ-P1`, `SQ-P2`, `SQ-P7`), real browser eval on Google Chrome across 7 fixture scenarios with 5 to 0 hard ranges on repair and 0 form attempts/navigations (`SQ-G5`, `SQ-G9`), Chromium Design Track audit on `squeeze-strip.html` at 1440 and 390 px (`SQ-D1`: 0 console errors, 0 sideways scroll, 16px body, 1 small target on range slider), simulated triggering and first-sentence check 30 of 30 (`SQ-G3`, `SQ-P4`), and 3 uncached repeat runs at temp 0.4 (`SQ-G11`, 566-char spread).
- **Gate 6 (SQ-G6): passed.** Each comparison used 5 tasks. Against no skill: 4 wins, 1 tie, 0 losses. Against cheap baseline: 3 wins, 2 ties, 0 losses. 3 disagreements counted as ties, as decided by Shreeraj on 1 Jan 2027. The pass mark is at least 4 of 5 wins against no skill, plus beating or matching the cheap baseline. Raw wins for Grader A: 5 of 5 vs no skill, 4 of 5 vs cheap baseline. Raw wins for Grader B: 4 of 5 vs no skill, 4 of 5 vs cheap baseline. Graders agreed on 7 of 10.
- **Tested on:** Linux, Node 24, Python 3, Google Chrome via Playwright, `gemini-3.1-flash-lite` (arms and Grader A), `bot/decision` (Grader B).
- **Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, ChatGPT, Antigravity, Firefox, WebKit, real phones, screen readers, Windows, macOS, Gates 7, 14, and 15.

## Files

- [`skills/squeeze/SKILL.md`](skills/squeeze/SKILL.md): the workflow
- [`skills/squeeze/references/`](skills/squeeze/references): rules, causes, sweep notes and report format
- [`skills/squeeze/scripts/`](skills/squeeze/scripts): sweep, checks, CI gate, report and video builders, static fallback
- [`tests/`](tests): fixtures and evaluation scripts
- [`skills/squeeze/CHANGELOG.md`](skills/squeeze/CHANGELOG.md): version history

- [`TESTLOG.md`](TESTLOG.md): Gate table, run logs, and evidence IDs

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
