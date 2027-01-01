# copy-lint

Audits UI microcopy and error messages for dead-end wording, user blame, raw codes, and vague labels, then rewrites them with a voice guide.

## What it does

- **Scans interface copy deterministically.** `scripts/scan_copy.py` checks locale JSON, UI components, Markdown copy decks, and plain text for dead-end errors ("Something went wrong", "Invalid input"), user-blaming phrasing ("You failed to"), raw technical leaks (HTTP 500, ECONNREFUSED, stack traces), vague buttons ("Click here", "Submit", "OK"), broken placeholders or `(s)` plural hacks, and banned glossary terms.
- **Rewrites with strict UX anatomy.** Every error message is rewritten into three parts: what happened in plain words, why if known, and the exact next step. Every button or link becomes a concrete Verb + Object label.
- **Protects code tokens.** Interpolation placeholders (`{count}`, `%s`, `{{name}}`) are locked so copy edits never break runtime strings.
- **Verifies the fix.** Re-runs the scanner after rewriting to confirm zero hard defects remain.

## Who it's for

- Product designers and UX writers auditing AI-generated or developer-written UI strings before release.
- Frontend engineers cleaning up placeholder error messages and confirmation modals.
- Teams enforcing a shared voice guide or terminology glossary across a codebase.

## Why I made it

AI coding agents and rushed PRs still fill interfaces with "Something went wrong", "Invalid input", and "OK" buttons on destructive modals. Generic UX writing prompts rewrite copy loosely without catching every broken string or preserving placeholders. `copy-lint` pairs a local Python stdlib scanner with a tight rewrite rubric so nothing slips through.

## What it solves

- Dead-end error states that leave users guessing what broke or what to do next.
- Hostile or robotic error messages that blame the user or leak raw server codes.
- Inconsistent button labels and broken interpolation tokens introduced during copy passes.

## How to use it

Audit and rewrite a locale file or component folder:

```text
Use copy-lint on ./src/locales/en.json. Our voice is calm and direct, contractions are fine, and we never use the word "utilize". Give me a before/after table and keep all {placeholders} intact.
```

Run the scanner directly:

```bash
python3 skills/copy-lint/scripts/scan_copy.py ./src/locales/en.json
```

Needs Python 3.9+ (standard library only, no network calls).

## Testing and limits

Automated Quick and Fix-tier pass logged in [TESTLOG.md](TESTLOG.md) (v1.0.0, standard `docs/SKILL-TESTING.md`).

- **Verified:** See [TESTLOG.md](TESTLOG.md) for Gate 1, P1, P2, P7, Gate 3/P4 triggering, Gate 5 20-fixture pack (10 planted, 5 clean, 5 lookalike), Gate 6 blind two-grader comparison, Gate 9 read-only hash check, and Gate 11 repeat runs.
- **Known gap (`CL-G6`):** Counting grader disagreements as ties, Gate 6 gave 1 of 3 wins and 2 of 3 ties against no skill.
- **Tested on:** Linux, Python 3 stdlib, Gemini and `bot/decision` (see [TESTLOG.md](TESTLOG.md) for exact model IDs).
- **Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, ChatGPT, Antigravity, non-English locales, Windows, macOS, Gates 7, 14, and 15, P5 and P6.

## Install

**Direct download (no CLI):** [Download `copy-lint.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/copy-lint.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install copy-lint@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`copy-lint.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/copy-lint.zip) and upload it under **Settings -> Capabilities -> Skills**.
3. **OpenAI Codex:** Copy `skills/copy-lint/` into `~/.agents/skills/copy-lint/` (user-wide) or `.agents/skills/copy-lint/` (project).
4. **Cursor:** Copy `skills/copy-lint/` into `~/.cursor/skills/copy-lint/` (user-wide) or `.cursor/skills/copy-lint/` (project).
5. **Other agents that read `SKILL.md`:**
   - **Gemini CLI:** Copy `skills/copy-lint/` into `~/.gemini/skills/copy-lint/`.
   - **OpenCode:** Copy `skills/copy-lint/` into `~/.config/opencode/skills/copy-lint/` (global) or `.opencode/skills/copy-lint/` (project).
   - **GitHub Copilot:** Copy `skills/copy-lint/` into `~/.copilot/skills/copy-lint/` (personal) or `.github/skills/copy-lint/` (project).
6. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill copy-lint
   ```

## Files

- [`skills/copy-lint/SKILL.md`](skills/copy-lint/SKILL.md): the workflow
- [`skills/copy-lint/references/rules-and-anatomy.md`](skills/copy-lint/references/rules-and-anatomy.md): rule catalog, 3-part error anatomy, and voice card
- [`skills/copy-lint/scripts/scan_copy.py`](skills/copy-lint/scripts/scan_copy.py): portable Python stdlib UI copy scanner
- [`skills/copy-lint/CHANGELOG.md`](skills/copy-lint/CHANGELOG.md): version history
- [`TESTLOG.md`](TESTLOG.md): Gate table, run logs, and evidence IDs

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
