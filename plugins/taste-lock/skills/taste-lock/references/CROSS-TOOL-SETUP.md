# Cross-tool session setup

Loading `.taste-lock/journal.md` reliably across **Claude Code**, **OpenAI Codex**, and **Cursor** requires a small project-root pointer in each tool's auto-loaded instruction file. Offer to add these during `Init`; edit existing files only with the user's approval.

Replace `<skill-path>` with where `taste-lock` is installed (for example `~/.claude/skills/taste-lock`, `.claude/skills/taste-lock`, `~/.agents/skills/taste-lock`, or `.cursor/skills/taste-lock`).

## 1. `CLAUDE.md` (Claude Code) and `AGENTS.md` (Codex and other agents that read it)

Append this 5-line block to the project's `CLAUDE.md` and/or `AGENTS.md`:

```markdown
## Taste Lock (Design Memory)
- Before designing, building, or editing any UI/CSS/layout, read `.taste-lock/journal.md` and follow every `LOCKED` rule.
- If a prompt conflicts with a `KILLED` rule in `.taste-lock/journal.md`, stop and flag the conflict before writing UI code.
- After editing UI files, run `python <skill-path>/scripts/check_taste.py --project . --diff --since main` (use your base branch) and audit against `.taste-lock/journal.md` before finishing.
```

## 2. Cursor rule (`.cursor/rules/taste-lock.mdc`)

Create `.cursor/rules/taste-lock.mdc` so Cursor injects the journal whenever UI files are touched:

```markdown
---
description: Enforce project design decisions in .taste-lock/journal.md and block returned rejected UI patterns.
globs: ["**/*.tsx", "**/*.jsx", "**/*.css", "**/*.scss", "**/*.html", "**/*.vue", "**/*.svelte", "**/*.astro"]
alwaysApply: false
---

Before editing or generating UI files:
1. Read `.taste-lock/journal.md`. Treat `LOCKED` entries (`TL-Lxx`) as binding defaults.
2. Do not reintroduce any `KILLED` pattern (`TL-Kxx`) or disguised equivalent; if a request conflicts with one, stop and flag the conflict first.
3. After edits, run `python <skill-path>/scripts/check_taste.py --project . --diff --since main` (use your base branch) and report any flagged regressions.
```

## 3. Optional Claude Code automatic hook (`.claude/settings.json`)

For teams that want deterministic checking on every UI file edit inside Claude Code, add a `PostToolUse` hook (macOS/Linux; on Windows use `python` instead of `python3`). `--hook` reads the hook's JSON from stdin, scans only the file that was just edited, and stays silent in projects without `.taste-lock/`:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Edit|Write|MultiEdit",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"<skill-path>/scripts/check_taste.py\" --project \"$CLAUDE_PROJECT_DIR\" --hook"
          }
        ]
      }
    ]
  }
}
```

How it reports back: when the edited file has regressions, `--hook` prints them to **stderr** and exits `2`, which Claude Code feeds back to Claude so it can fix them before moving on. A clean file exits `0` with no output. If `journal.md` or `rules.json` is invalid it exits `1`, which Claude Code reports as a non-blocking hook error so you can fix the journal. (Plain `--diff` runs print to stdout and are meant for the terminal, not for hooks.)
