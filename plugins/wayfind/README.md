# wayfind

Every screen should answer three questions: where am I, how do I go forward, and what happens if I go back? wayfind walks a real flow in a browser, checks each screen against named rules for those three questions, presses Back to see what survives (the screen, typed text, scroll position), and flags supporting copy that answers none of them. After an approved fix it replays the same flow to prove it.

## What it does

- **Where am I.** One clear heading, a page title that matches it, and the current page marked in the navigation.
- **How do I go forward.** One apparent primary action per screen, or a note for a human when there are several or none.
- **What Back does.** Presses browser Back and any in-app Back control at desktop and phone sizes, with and without the browser's page cache, and checks you land on the right screen with your draft and scroll position intact. It catches redirect traps.
- **Filler copy.** Proposes deleting supporting lines that answer none of the three questions, quoting each line with the rule and the reason. It keeps data, labels and format hints.
- **Proof.** Replays the flow after approved changes and compares screens, controls and behaviour, not just screenshots.

## Who it's for

- Product designers reviewing flows in a coded prototype or live web app.
- Developers fixing "Back lost my form" and redirect-loop bugs.
- UX writers cutting filler from screens that have grown too wordy.

## Why I made it

Navigation bugs are the ones people feel most and report least. You fill half a form, tap Back to check something, and the form is empty. You land on a page and can't tell where you are or what to do next. AI-built screens add a layer of helpful-sounding text that says nothing. A screenshot review can't catch any of the Back problems, because they only show up when you actually press the button. I wanted a check that does press it, and that ties every complaint to a rule and evidence.

## What it solves

- Back buttons that lose typed input or scroll position, or bounce you forward again.
- Screens with no clear heading, current location or next step.
- Filler copy that adds reading without helping anyone decide.
- Navigation fixes that can't be verified.

## How to use it

```text
Use wayfind on http://localhost:3000. Flow: open Projects, search for "Harbour", open the first project, go back.
```

If you give it only a URL, it proposes flows and asks you to confirm them. It works in three modes: browser plus code (audit, propose a patch, wait for approval, re-run), browser read-only (audit and suggest patches), or HTML and screenshots only (Back is marked Not tested).

The runner needs Node 20+, Python 3.9+ and Chromium through Playwright (`npm i -D playwright && npx playwright install chromium`). It only fills dummy fields on local test apps, never submits a form, and on public sites only follows agreed same-site links.

## Install

**Direct download (no CLI):** [Download `wayfind.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/wayfind.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install wayfind@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`wayfind.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/wayfind.zip) and upload it under **Settings → Capabilities → Skills**.
3. **OpenAI Codex:** Copy `skills/wayfind/` into `~/.agents/skills/wayfind/` (user-wide) or `.agents/skills/wayfind/` (project).
4. **Cursor:** Copy `skills/wayfind/` into `~/.cursor/skills/wayfind/` (user-wide) or `.cursor/skills/wayfind/` (project).
5. **Other agents that read `SKILL.md`:**
   - **Gemini CLI:** Copy `skills/wayfind/` into `~/.gemini/skills/wayfind/` (or run `gemini skills install https://github.com/shreeraj301/claude-skills.git`).
   - **OpenCode:** Copy `skills/wayfind/` into `~/.config/opencode/skills/wayfind/` (global) or `.opencode/skills/wayfind/` (project).
   - **GitHub Copilot:** Copy `skills/wayfind/` into `~/.copilot/skills/wayfind/` (personal) or `.github/skills/wayfind/` (project).
6. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill wayfind
   ```

## Tested on

- Synthetic flows for lost input and scroll, a repaired flow, a redirect trap and an in-app Back mismatch, at 1440 × 900 and 390 × 844, with and without the page cache. A paired fixture found eight filler lines and zero on the repaired screen, with zero form submissions.
- A real read-only flow on a live portfolio site (home to a section page and Back). It led to the 1.1.1 fixes for responsive duplicate navs, case-insensitive names, smooth-scroll pages and top-level pages.
- Vercel's MIT-licensed Next.js Learn basics example, read-only.
- Not tested: native mobile gestures, screen readers, Claude.ai upload.

## How it differs

Use [state-sheet](../state-sheet/README.md) to design the states and [agent-legible](../agent-legible/README.md) to check whether AI agents can operate them. Visual review skills such as Hallmark cover how a screen looks; wayfind is scoped to a named human flow, what Back does, supporting copy, and before/after proof.

## Testing and limits

Full automated pass logged in [TESTLOG.md](TESTLOG.md) (v1.1.1, standard `docs/SKILL-TESTING.md` draft 0.6).

- **Verified:** Package, spec, and portability checks (`WF-G1`, `WF-P1`, `WF-P2`, `WF-P7`), unit suite plus real browser eval on Google Chrome at 1440 and 390 px across all 5 flow variants including bfcache off vs available (`WF-G5`, `WF-D1`), simulated triggering and first-sentence check 30 of 30 (`WF-G3`, `WF-P4`), read-only safety (`WF-G9`), and 3 uncached repeat runs at temp 0.4 (`WF-G11`, 622-char spread).
- **Gate 6 (WF-G6): passed.** Each comparison used 5 tasks. Against no skill: 4 wins, 1 tie, 0 losses. Against cheap baseline: 3 wins, 2 ties, 0 losses. 3 disagreements counted as ties, as decided by Shreeraj on 1 Jan 2027. The pass mark is at least 4 of 5 wins against no skill, plus beating or matching the cheap baseline. Raw wins for Grader A: 4 of 5 vs no skill, 3 of 5 vs cheap baseline. Raw wins for Grader B: 5 of 5 vs no skill, 5 of 5 vs cheap baseline. Graders agreed on 7 of 10.
- **Tested on:** Linux, Node 24, Python 3, Google Chrome via Playwright, `gemini-3.1-flash-lite` (arms and Grader A), `bot/decision` (Grader B).
- **Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, ChatGPT, Antigravity, Firefox, WebKit, real phones, screen readers, Windows, macOS, Gates 7, 14, and 15.

## Files

- [`skills/wayfind/SKILL.md`](skills/wayfind/SKILL.md): the workflow
- [`skills/wayfind/references/`](skills/wayfind/references): rules, Back behaviour, browser setup, text rubric and report format
- [`skills/wayfind/scripts/`](skills/wayfind/scripts): browser probe, HTML-only audit, text classifier and report builder
- [`tests/`](tests): fixtures and evaluation scripts
- [`skills/wayfind/CHANGELOG.md`](skills/wayfind/CHANGELOG.md): version history

- [`TESTLOG.md`](TESTLOG.md): Gate table, run logs, and evidence IDs

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
