# decision-log

Extracts lightweight Design Decision Records from messy threads, notes, or PRs, capturing rationale, rejected options, evidence, and reversal triggers.

## What it does

- **Extracts atomic Design Decision Records (DDRs).** Turns scattered Slack threads, Figma comments, meeting notes, or PR discussions into concise 1-page Markdown records, splitting bundled decisions so each call is searchable.
- **Requires real rationale, not hindsight.** Every DDR records context and constraints, the concrete decision, at least two rejected alternatives with rejection reasons, explicit tradeoffs, and a falsifiable reversal trigger ("Revisit if...").
- **Separates evidence from guesses.** Every supporting claim must be tagged `[Verified: <source>]` or `[Assumption]`, stripping weasel proof like "users want" or "best practice".
- **Validates and indexes deterministically.** `scripts/check_ddr.py` checks a single DDR or an entire folder for 6 hard defects and can generate a Markdown index table with zero network calls.

## Who it's for

- Product designers and design engineers who are tired of re-explaining why a flow or component works the way it does six months later.
- Product teams whose design rationale disappears inside Slack threads and resolved Figma comments.
- Design leads auditing decision docs before handoff or quarterly review.

## Why I made it

Engineers have Architecture Decision Records (ADRs), while product design rationale usually lives in someone's head or a buried Figma comment. Six months later a new teammate asks "why isn't this a modal?" and nobody remembers the constraint that killed it. `decision-log` makes capturing a real DDR take two minutes and checks that it actually holds water.

## What it solves

- Lost design rationale scattered across chat threads, meeting notes, and resolved comments.
- Endless re-litigation of settled UX choices because nobody recorded what was rejected and why.
- Decision docs that disguise untested guesses as user research or omit when to revisit the call.

## How to use it

Extract a DDR from a messy thread or meeting notes:

```text
Use decision-log on ./notes/billing-drawer-thread.txt. Extract one DDR per decision, tag every claim as Verified or Assumption, and run the checker.
```

Validate a folder of DDRs and print an index table:

```bash
python3 skills/decision-log/scripts/check_ddr.py ./docs/decisions --index
```

Needs Python 3.9+ (standard library only, no network calls).

## Testing and limits

Automated Quick and Fix-tier pass logged in [TESTLOG.md](TESTLOG.md) (v1.0.0, standard `docs/SKILL-TESTING.md`).

- **Verified:** See [TESTLOG.md](TESTLOG.md) for Gate 1, P1, P2, P7, Gate 3/P4 triggering, Gate 5 20-fixture pack (10 planted, 5 clean, 5 lookalike), Gate 6 blind two-grader comparison, Gate 9 read-only hash check, and Gate 11 repeat runs.
- **Tested on:** Linux, Python 3 stdlib, Gemini and `bot/decision` (see [TESTLOG.md](TESTLOG.md) for exact model IDs).
- **Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, ChatGPT, Antigravity, automated Slack/Figma API ingestion, Windows, macOS, Gates 7, 14, and 15, P5 and P6.

## Install

**Direct download (no CLI):** [Download `decision-log.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/decision-log.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install decision-log@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`decision-log.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/decision-log.zip) and upload it under **Settings -> Capabilities -> Skills**.
3. **OpenAI Codex:** Copy `skills/decision-log/` into `~/.agents/skills/decision-log/` (user-wide) or `.agents/skills/decision-log/` (project).
4. **Cursor:** Copy `skills/decision-log/` into `~/.cursor/skills/decision-log/` (user-wide) or `.cursor/skills/decision-log/` (project).
5. **Other agents that read `SKILL.md`:**
   - **Gemini CLI:** Copy `skills/decision-log/` into `~/.gemini/skills/decision-log/`.
   - **OpenCode:** Copy `skills/decision-log/` into `~/.config/opencode/skills/decision-log/` (global) or `.opencode/skills/decision-log/` (project).
   - **GitHub Copilot:** Copy `skills/decision-log/` into `~/.copilot/skills/decision-log/` (personal) or `.github/skills/decision-log/` (project).
6. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill decision-log
   ```

## Files

- [`skills/decision-log/SKILL.md`](skills/decision-log/SKILL.md): the workflow
- [`skills/decision-log/references/ddr-template.md`](skills/decision-log/references/ddr-template.md): DDR template, tagging rules, and rule catalog
- [`skills/decision-log/scripts/check_ddr.py`](skills/decision-log/scripts/check_ddr.py): portable Python stdlib DDR validator and index builder
- [`skills/decision-log/CHANGELOG.md`](skills/decision-log/CHANGELOG.md): version history
- [`TESTLOG.md`](TESTLOG.md): Gate table, run logs, and evidence IDs

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
