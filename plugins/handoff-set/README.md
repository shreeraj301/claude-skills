# handoff-set

Turns a coded prototype into a handoff a developer can build from. It lists every screen, separates real data from mock data and stubs, finds buttons that do nothing, accounts for every state, pulls out token and motion values, and freezes the approved design as a Playwright acceptance test. Later it checks the real build against that test and gives numbered snags with paired screenshots.

## What it does

- **Maps the screens.** A source scan lists the routes defined by files, the links in code, orphan screens nobody links to, and links that point at no screen. It never invents URLs for dynamic routes.
- **Separates real from fake.** Flags mock arrays, fixtures, faker data, fake latency, local storage and stubbed calls, so the developer knows what to wire up and what to throw away.
- **Finds dead controls.** Clicks the agreed controls in a sandboxed local browser. A blocked request is not a working button; unfinished controls go in a Not built list.
- **Accounts for states.** Uses the same 15 state names as [state-sheet](../state-sheet/README.md): built, designed elsewhere, not needed, or missing.
- **Pulls tokens and motion.** Measured colours, type, spacing and animations become token candidates with trigger, timing and reduced-motion notes.
- **Writes the acceptance test.** Generates a Playwright spec, runs it against the prototype first, and only issues the handoff when it passes.
- **Checks the build.** Replays the frozen baseline against a separate local build and lists each difference with expected, found, tolerance and a screenshot pair at 1440 and 390 px.

## Who it's for

- Designers who prototype in code (Cursor, Claude Code, v0, Lovable) and hand it to engineers.
- Design engineers and developers who inherit a prototype and need to know what is real.
- Small teams without a separate QA pass between design and build.

## Why I made it

A coded prototype looks finished, which is the problem. Half the data is hardcoded, some buttons log to the console, the error state was never built, and the spacing values live in one file nobody will read. The developer has to reverse-engineer all of that, and the designer finds the gaps only after the build ships. I wanted the handoff to say plainly what is real, what is fake and what is missing, and to come with a test that proves the build matches.

## What it solves

- Mock data and stubbed calls shipping as if they were real.
- Dead buttons and unbuilt states discovered in QA, or by users.
- Arguments about whether the build matches the design, replaced by a test that passes or fails.
- Token and motion values lost between prototype and production.

## How to use it

```text
Use handoff-set on this local prototype flow with dummy data. Tell me what's real and what's unfinished, what the developer needs, and write a test for the prototype and the build. Ask before changing anything.
```

Later:

```text
Run the match check on my separate dummy-data build at http://localhost:4000.
```

Browser mode needs Node 20+, Playwright, Playwright Test and Chromium (`npm i -D playwright @playwright/test && npx playwright install chromium`). Without a browser it runs a static source scan only and does not issue a handoff. It only works against local servers with dummy data, never real accounts or credentials, and it never changes the prototype without approval.

## Install

**Direct download (no CLI):** [Download `handoff-set.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/handoff-set.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install handoff-set@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`handoff-set.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/handoff-set.zip) and upload it under **Settings → Capabilities → Skills**.
3. **OpenAI Codex:** Copy `skills/handoff-set/` into `~/.agents/skills/handoff-set/` (user-wide) or `.agents/skills/handoff-set/` (project).
4. **Cursor:** Copy `skills/handoff-set/` into `~/.cursor/skills/handoff-set/` (user-wide) or `.cursor/skills/handoff-set/` (project).
5. **Other agents that read `SKILL.md`:**
   - **Gemini CLI:** Copy `skills/handoff-set/` into `~/.gemini/skills/handoff-set/` (or run `gemini skills install https://github.com/shreeraj301/claude-skills.git`).
   - **OpenCode:** Copy `skills/handoff-set/` into `~/.config/opencode/skills/handoff-set/` (global) or `.opencode/skills/handoff-set/` (project).
   - **GitHub Copilot:** Copy `skills/handoff-set/` into `~/.copilot/skills/handoff-set/` (personal) or `.github/skills/handoff-set/` (project).
6. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill handoff-set
   ```

## Tested on

- A purpose-built two-state fixture at 1440 and 390 px: the self-test passed with 148 comparisons, a second build with six planted changes produced exactly six snags with screenshot pairs, and zero write requests reached the server.
- A static scan of Vercel's MIT-licensed Next.js Learn dashboard (`next-learn`, `dashboard/final-example`).
- Not tested: a live handoff to a real engineering team, Claude.ai upload.

## Related work

[dev-handoff](https://github.com/ishaksyed1905/dev-handoff-skill) is an adjacent inspection workflow and [screen-by-screen](https://github.com/KondratevDenis/screen-by-screen) does measured design review. handoff-set focuses on separating real from mock data and turning the approved prototype into an acceptance test.

## Testing and limits

Automated tests logged in [TESTLOG.md](TESTLOG.md) (v1.0.1, standard `docs/SKILL-TESTING.md` draft 0.6).

- **Verified:** Package, spec, and portability checks (`HS-G1`, `HS-P1`, `HS-P2`, `HS-P7`), real browser eval on Google Chrome at 1440 and 390 px with 148 self-assertions, 6 paired drift snags, and 0 writes (`HS-G5`, `HS-G9`), simulated 30-prompt triggering and first-sentence check 29 of 30 (`HS-G3`, `HS-P4`), and 3 uncached repeat runs at temp 0.4 (`HS-G11`, 607-char spread).
- **Gate 6 (HS-G6): failed.** Each comparison used 5 tasks. Against no skill: 3 wins, 2 ties, 0 losses. Against cheap baseline: 3 wins, 2 ties, 0 losses. 4 disagreements counted as ties, as decided by Shreeraj on 1 Jan 2027. The pass mark is at least 4 of 5 wins against no skill, plus beating or matching the cheap baseline. Raw wins for Grader A: 4 of 5 vs no skill, 3 of 5 vs cheap baseline. Raw wins for Grader B: 4 of 5 vs no skill, 5 of 5 vs cheap baseline. Graders agreed on 6 of 10.
- **Tested on:** Linux, Node 24, Python 3, Google Chrome via Playwright, `gemini-3.1-flash-lite` (arms and Grader A), `bot/decision` (Grader B).
- **Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, ChatGPT, Antigravity, Firefox, WebKit, Windows, macOS, Gates 7, 14, and 15.

## Files

- [`skills/handoff-set/SKILL.md`](skills/handoff-set/SKILL.md): the workflow
- [`skills/handoff-set/references/`](skills/handoff-set/references): routers, data patterns, rules, tokens guide and report format
- [`skills/handoff-set/scripts/`](skills/handoff-set/scripts): source scan, browser inventory, click-through, spec generator, match check and report builder
- [`tests/`](tests): fixture server and evaluation scripts
- [`skills/handoff-set/CHANGELOG.md`](skills/handoff-set/CHANGELOG.md): version history

- [`TESTLOG.md`](TESTLOG.md): Gate table, run logs, and evidence IDs

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
