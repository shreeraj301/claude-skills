# critique-notes

Writes specific, goal-anchored design critique notes without AI flattery, and audits critique drafts for vague praise, stage mismatches, or unanchored opinions.

## What it does

- **Locks the review frame first.** Every critique opens with Target, User, Goal, and Fidelity Stage (`concept`, `wireframe`, `flow`, `visual`, or `ship-ready`) so feedback stays tied to what the design is trying to achieve right now.
- **Enforces Observe -> Impact -> Question/Option.** Every note names the concrete UI element, explains its impact on the user goal, and ends with a diagnostic question or bounded tradeoff instead of a personal taste command.
- **Strips AI flattery and stage mismatches.** Blocks empty praise ("Looks great!", "Super clean") and prevents visual nitpicking (hex colors, drop shadows, kerning) on early wireframes or flows.
- **Lints drafts deterministically.** `scripts/lint_critique.py` checks any critique file for 6 hard feedback defects with zero network or model calls.

## Who it's for

- Product designers giving or receiving async design critique in Figma, Slack, Linear, or GitHub.
- Design leads and PMs turning rough reactions into clear, actionable review notes.
- Solo designers using an AI assistant as a design reviewer who want honest, concrete pushback instead of flattery.

## Why I made it

Default AI design reviews either flatter ("Looks super clean!") or fire off 15 unanchored redesign commands ("Make the button blue, add a shadow") regardless of whether you are looking at a rough wireframe or a final screen. `critique-notes` turns critique into a repeatable, goal-anchored discipline backed by a local linter.

## What it solves

- Sycophantic AI feedback that wastes time and hides real usability issues.
- Vague adjectives ("feels off", "too busy") that leave designers guessing what to fix.
- Premature visual polish comments derailing early wireframe and flow reviews.

## How to use it

Critique a flow or screen:

```text
Use critique-notes on this onboarding wireframe. User: first-time team admin. Goal: invite 3 teammates and create a first project in under 2 minutes. Stage: wireframe. Give me Blocking items and Open questions only.
```

Audit an existing critique draft before sharing:

```bash
python3 skills/critique-notes/scripts/lint_critique.py ./review-draft.md
```

Needs Python 3.9+ (standard library only, no network calls).

## Testing and limits

Automated Quick and Fix-tier pass logged in [TESTLOG.md](TESTLOG.md) (v1.0.0, standard `docs/SKILL-TESTING.md`).

- **Verified:** See [TESTLOG.md](TESTLOG.md) for Gate 1, P1, P2, P7, Gate 3/P4 triggering, Gate 5 20-fixture pack (10 planted, 5 clean, 5 lookalike), Gate 6 blind two-grader comparison, Gate 9 read-only hash check, and Gate 11 repeat runs.
- **Tested on:** Linux, Python 3 stdlib, Gemini and `bot/decision` (see [TESTLOG.md](TESTLOG.md) for exact model IDs).
- **Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, ChatGPT, Antigravity, image-only multimodal screenshot parsing inside the linter, Windows, macOS, Gates 7, 14, and 15, P5 and P6.

## Install

**Direct download (no CLI):** [Download `critique-notes.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/critique-notes.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install critique-notes@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`critique-notes.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/critique-notes.zip) and upload it under **Settings -> Capabilities -> Skills**.
3. **OpenAI Codex:** Copy `skills/critique-notes/` into `~/.agents/skills/critique-notes/` (user-wide) or `.agents/skills/critique-notes/` (project).
4. **Cursor:** Copy `skills/critique-notes/` into `~/.cursor/skills/critique-notes/` (user-wide) or `.cursor/skills/critique-notes/` (project).
5. **Other agents that read `SKILL.md`:**
   - **Gemini CLI:** Copy `skills/critique-notes/` into `~/.gemini/skills/critique-notes/`.
   - **OpenCode:** Copy `skills/critique-notes/` into `~/.config/opencode/skills/critique-notes/` (global) or `.opencode/skills/critique-notes/` (project).
   - **GitHub Copilot:** Copy `skills/critique-notes/` into `~/.copilot/skills/critique-notes/` (personal) or `.github/skills/critique-notes/` (project).
6. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill critique-notes
   ```

## Files

- [`skills/critique-notes/SKILL.md`](skills/critique-notes/SKILL.md): the workflow
- [`skills/critique-notes/references/critique-protocol.md`](skills/critique-notes/references/critique-protocol.md): Observe-Impact-Question guide and fidelity stage matrix
- [`skills/critique-notes/scripts/lint_critique.py`](skills/critique-notes/scripts/lint_critique.py): portable Python stdlib critique linter
- [`skills/critique-notes/CHANGELOG.md`](skills/critique-notes/CHANGELOG.md): version history
- [`TESTLOG.md`](TESTLOG.md): Gate table, run logs, and evidence IDs

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
