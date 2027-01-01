# taste-lock

Gives a project a memory for design decisions. It keeps a journal of what you approved (`LOCKED`) and what you rejected (`KILLED`) in `.taste-lock/`, loads it before any UI work, and after the AI writes UI it checks that rejected patterns haven't come back, including in disguise.

## What it does

- **Records decisions with evidence.** When you say "keep this card style" or "kill that gradient", it writes an entry with the actual code, the reason, and for every rejection a "use this instead".
- **Loads the journal before UI work** and warns you before coding if a new request clashes with something you rejected ("make it pop" when glows are killed), with options that stay within what you approved.
- **Checks the result in two stages:**
  1. **A deterministic scan** (`check_taste.py`): regex rules for each rejected pattern and its disguises. A killed `linear-gradient` hero also catches `radial-gradient`, gradient text, blurred glow blobs and SVG gradients. It can also lock the palette and fonts, and flag properties like `box-shadow`, including React inline styles.
  2. **A meaning-level review** against every journal entry, for what regex can't see, such as layout templates and tone of copy.
- **Works across tools.** Optional pointers for `CLAUDE.md`, `AGENTS.md` and Cursor rules load the journal in every session, and an optional Claude Code hook checks each edited file automatically.

## Who it's for

- Designers and developers who build UI with AI assistants across many sessions.
- Projects with a deliberate visual direction that keeps sliding back to generic defaults.
- Teams who want design feedback to stick, not repeat it every session.

## Why I made it

AI tools forget. You reject a purple gradient on Monday, and on Wednesday a new session brings it back, sometimes as a radial gradient or a blurred blob, so it slips past a simple search. Saying "no gradients" in a prompt doesn't last, and the taste and style skills I found mostly keep notes for the AI to read. I wanted the rejections to be checkable: written down once, with what to use instead, and caught automatically when they return in any form.

## What it solves

- Repeating the same design feedback in every AI session.
- Rejected patterns coming back in disguise.
- Design decisions that live only in someone's head or a chat history.

## How to use it

Taste Lock stays quiet until you opt in. Set it up in a project that has UI code:

```text
Set up taste-lock for this project.
```

Then just give design feedback as usual ("lose the shadows, keep the hairline borders") and it logs the decision. Before and after UI work in that project it loads and checks the journal. To check committed work on a branch:

```bash
python "<skill-dir>/scripts/check_taste.py" --project . --diff --since main
```

The scanner needs Python 3.9+ and nothing else. **On Claude.ai** (no shell, no saved project files) it runs in chat-only mode: you paste your journal, new entries come back as Markdown for you to save, and only the manual review runs.

## Install

**Direct download (no CLI):** [Download `taste-lock.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/taste-lock.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install taste-lock@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`taste-lock.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/taste-lock.zip) and upload it under **Settings → Capabilities → Skills**.
3. **OpenAI Codex:** Copy `skills/taste-lock/` into `~/.agents/skills/taste-lock/` (user-wide) or `.agents/skills/taste-lock/` (project).
4. **Cursor:** Copy `skills/taste-lock/` into `~/.cursor/skills/taste-lock/` (user-wide) or `.cursor/skills/taste-lock/` (project).
5. **Other agents that read `SKILL.md`:**
   - **Gemini CLI:** Copy `skills/taste-lock/` into `~/.gemini/skills/taste-lock/` (or run `gemini skills install https://github.com/shreeraj301/claude-skills.git`).
   - **OpenCode:** Copy `skills/taste-lock/` into `~/.config/opencode/skills/taste-lock/` (global) or `.opencode/skills/taste-lock/` (project).
   - **GitHub Copilot:** Copy `skills/taste-lock/` into `~/.copilot/skills/taste-lock/` (personal) or `.github/skills/taste-lock/` (project).
6. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill taste-lock
   ```

## Testing and limits

Automated tests logged in [TESTLOG.md](TESTLOG.md) (v1.1.0, standard `docs/SKILL-TESTING.md` draft 0.6).

- **Verified:** Package, spec, and portability checks (`TL-G1`, `TL-P1`, `TL-P2`, `TL-P7`), deterministic `scripts/check_taste.py` catching direct and disguised killed patterns with 0 clean false positives and 3x identical hashes (`TL-G5`, `TL-G9`, `TL-G11`), simulated triggering and first-sentence check 30 of 30 (`TL-G3`, `TL-P4`), and 3 uncached LLM repeat runs at temp 0.4 (324-char spread).
- **Gate 6 (TL-G6): failed.** Each comparison used 5 tasks. Against no skill: 3 wins, 1 tie, 1 loss. Against cheap baseline: 3 wins, 2 ties, 0 losses. 3 disagreements counted as ties, as decided by Shreeraj on 1 Jan 2027. The pass mark is at least 4 of 5 wins against no skill, plus beating or matching the cheap baseline. Raw wins for Grader A: 3 of 5 vs no skill, 4 of 5 vs cheap baseline. Raw wins for Grader B: 4 of 5 vs no skill, 4 of 5 vs cheap baseline. Graders agreed on 7 of 10.
- **Tested on:** Linux, Python 3 stdlib, `gemini-3.1-flash-lite` (arms and Grader A), `bot/decision` (Grader B).
- **Not tested:** Live Claude Code PostToolUse hook run, Claude-family live runs, Codex, ChatGPT, Antigravity, Windows, macOS, Gates 7, 14, and 15.

## Files

- [`skills/taste-lock/SKILL.md`](skills/taste-lock/SKILL.md): the workflow
- [`skills/taste-lock/scripts/check_taste.py`](skills/taste-lock/scripts/check_taste.py): zero-dependency scanner, validator and Claude Code hook
- [`skills/taste-lock/references/`](skills/taste-lock/references): journal schema, disguised-pattern signatures, regression audit, cross-tool setup
- [`skills/taste-lock/CHANGELOG.md`](skills/taste-lock/CHANGELOG.md): version history

- [`TESTLOG.md`](TESTLOG.md): Gate table, run logs, and evidence IDs

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
