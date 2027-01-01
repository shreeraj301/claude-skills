# state-sheet

Turns one happy-path design, a Figma frame or a screenshot, into a sheet of every state that screen will need in real use, before anyone writes code. Each state comes with ready-to-use copy, what stays on screen, how the user recovers, and a handoff table developers can build from.

## What it does

- **Reads only what's there.** It lists the screen's regions, controls and data slots first, and every state it writes attaches to one of them. It doesn't invent features.
- **Covers the full set of states.** Up to 15 core states: default, loading, refreshing, first-use empty, no results, full and partial errors, offline, no permission, missing data, missing images, long text, 1 vs 1,000+ items, translated text and success with undo. States that don't apply are marked N/A or swapped for one that fits (session expired, edit conflict, upload limits and more). Form and control states are added when the screen has them.
- **Writes the copy.** Each error, empty, offline and permission state gets a calm sentence about what happened and a clear way forward, in the mockup's own wording. No "Oops!", no "Something went wrong".
- **Adds stress fixtures.** It uses real test strings: a 40-character name, a 90-character title, long unbroken emails, singular vs plural counts, and translations that show how much short labels grow.
- **Hands off cleanly.** A `Trigger → What it shows → Recovery` table, per-state notes, and open decisions tagged `[Assumption]` for design or PM to confirm. Where the chat can render HTML, it also builds a visual board laid out like a Figma page.

## Who it's for

- Product designers who hand off happy-path screens and want the edge cases covered.
- Developers who get a single mockup and need to know what to build for empty, error and loading.
- PMs and UX writers who want state copy reviewed before the build.

## Why I made it

Most screens are designed in their best moment: the data loaded, the names are short, everything worked. The states people actually hit, like a slow network, an empty account, a failed save, a long name or a German button label, get decided on the spot during the build, often by whoever is coding. That's where products feel unfinished. I wanted a quick way to get all of them on one sheet, with real copy, before the first line of code.

## What it solves

- Missing empty, error, loading and offline states found late in QA, or by users.
- Placeholder copy shipping as final copy.
- Layouts that break with real data: long names, big numbers, translated labels.
- Handoff guesswork: each state says what triggers it and how the user recovers.

## How to use it

Attach a screenshot or paste a Figma frame URL:

```text
Make a state sheet for this screen. (attach screenshot)
```

With the Figma MCP connected it reads the frame directly; otherwise it asks once for an exported image. It starts straight away and lists its assumptions at the end instead of interviewing you first. It doesn't need any scripts or installs.

## Install

**Direct download (no CLI):** [Download `state-sheet.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/state-sheet.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install state-sheet@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`state-sheet.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/state-sheet.zip) and upload it under **Settings → Capabilities → Skills**.
3. **OpenAI Codex:** Copy `skills/state-sheet/` into `~/.agents/skills/state-sheet/` (user-wide) or `.agents/skills/state-sheet/` (project).
4. **Cursor:** Copy `skills/state-sheet/` into `~/.cursor/skills/state-sheet/` (user-wide) or `.cursor/skills/state-sheet/` (project).
5. **Other agents that read `SKILL.md`:**
   - **Gemini CLI:** Copy `skills/state-sheet/` into `~/.gemini/skills/state-sheet/` (or run `gemini skills install https://github.com/shreeraj301/claude-skills.git`).
   - **OpenCode:** Copy `skills/state-sheet/` into `~/.config/opencode/skills/state-sheet/` (global) or `.opencode/skills/state-sheet/` (project).
   - **GitHub Copilot:** Copy `skills/state-sheet/` into `~/.copilot/skills/state-sheet/` (personal) or `.github/skills/state-sheet/` (project).
6. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill state-sheet
   ```

## Testing and limits

Full automated pass logged in [TESTLOG.md](TESTLOG.md) (v1.0.1, standard `docs/SKILL-TESTING.md` draft 0.6).

- **Verified:** Package and spec checks (`SS-G1`, `SS-P1`, `SS-P2`), simulated triggering and first-sentence check 30 of 30 (`SS-G3`, `SS-P4`), 5 held-out screen specs (`SS-G5`), read-only spec safety (`SS-G9`), and 3 uncached repeat runs at temp 0.4 (`SS-G11`, 35-char spread).
- **Gate 6 (SS-G6): passed.** Each comparison used 5 tasks. Against no skill: 4 wins, 1 tie, 0 losses. Against cheap baseline: 5 wins, 0 ties, 0 losses. 1 disagreement counted as a tie, as decided by Shreeraj on 1 Jan 2027. The pass mark is at least 4 of 5 wins against no skill, plus beating or matching the cheap baseline. Raw wins for Grader A: 5 of 5 vs no skill, 5 of 5 vs cheap baseline. Raw wins for Grader B: 4 of 5 vs no skill, 5 of 5 vs cheap baseline. Graders agreed on 9 of 10.
- **Tested on:** Linux, `gemini-3.1-flash-lite` (arms and Grader A), `bot/decision` (Grader B).
- **Not tested:** Figma MCP canvas rendering, Claude-family live runs (Claude Code, Claude app), Codex, ChatGPT, Antigravity, Windows, macOS, Gates 7, 14, and 15.

## Files

- [`skills/state-sheet/SKILL.md`](skills/state-sheet/SKILL.md): the workflow
- [`skills/state-sheet/references/`](skills/state-sheet/references): state catalog, copy rules and fixtures, output format
- [`skills/state-sheet/CHANGELOG.md`](skills/state-sheet/CHANGELOG.md): version history

- [`TESTLOG.md`](TESTLOG.md): Gate table, run logs, and evidence IDs

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
