# drift-triage

Reviews a pull request, a git diff or a new screen against the design system the codebase already has: its tokens, its shared components and the screens that already do the same job. For every difference it answers one question for the design lead: **is this a new pattern, or misuse of one we already have?** No Figma file or mockup needed.

> **Renamed from `drift-guard`.** If you installed `drift-guard`, remove it and install `drift-triage` (steps below). Your `drift-guard-ignore` comments and `.driftguard.json` still work.

## What it does

- **Maps the existing system.** It reads tokens from CSS variables, Tailwind v3 config or v4 `@theme`, SCSS and JSON token files, lists the shared components (including shadcn/Radix, MUI, Chakra and similar), and picks peer screens to compare against.
- **Scans three kinds of drift:**
  - **Token drift:** hard-coded colours, spacing, type sizes, radii and shadows, Tailwind arbitrary values like `p-[15px]`, and default palette classes like `bg-blue-600` where the project has its own colour tokens. Each finding comes with the nearest existing token.
  - **Component duplication:** a new `StatusPill` when `Badge` exists, a hand-made overlay when `Dialog` exists.
  - **Pattern non-reuse:** headers, form fields, empty and error states that differ from peer screens.
- **Sorts every finding** into Drop-in Fix, Extend Existing, Pattern Non-Reuse or New Pattern Candidate, and gives a verdict (Clean, Minor Drift, Needs Design Review or High Drift) using fixed rules, so the same diff gets the same verdict.
- **Reports, doesn't rewrite.** It's read-only unless you ask it to apply fixes, and every token, component or peer screen it cites is one it actually read.

## taste-lock or drift-triage?

They answer different questions and work well together.

- **drift-triage** checks new UI against **what the code already does**: existing tokens, components and screens. It needs no setup and is read-only.
- **taste-lock** checks new UI against **what you decided**: choices you approved or rejected, kept in a journal. It needs `.taste-lock/` and grows as you make calls.

Code can be consistent and still be something you rejected, and a new pattern can be off-system and still be something you want. Use drift-triage to review a PR, and taste-lock to keep your calls from being undone.

## Who it's for

- UX and design-system leads reviewing PRs they didn't build.
- Teams where AI tools or fast prototyping ("vibe coding") produce UI quickly.
- Developers who want a design check before asking a designer to look.

## Why I made it

AI-generated UI usually looks fine on its own. The problem shows up across the product: a slightly different blue, a 15px gap where the scale says 16, a new pill component next to the existing badge. Each is small, but they add up until the design system stops meaning anything. Linters catch some raw values, but they can't tell a mistake from a real new need. That's the call a design lead has to make, so I wanted a review that does the legwork and hands them that one decision.

## What it solves

- Design drift slipping through code review because no one has time to check every value.
- Duplicate components piling up next to the shared ones.
- "Is this allowed?" debates: each finding comes with evidence and a clear bucket.

## How to use it

Inside a git repo, ask for a review of your branch or PR:

```text
Run drift-triage on this branch against main.
```

Or point it at files or a pasted snippet:

```text
Use drift-triage to check src/app/billing/page.tsx.
```

The bundled scanner needs Python 3.9+ and nothing else. Without a shell, the skill follows the same steps by reading the files directly.

## Install

**Direct download (no CLI):** [Download `drift-triage.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/drift-triage.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install drift-triage@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`drift-triage.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/drift-triage.zip) and upload it under **Settings → Capabilities → Skills**.
3. **OpenAI Codex:** Copy `skills/drift-triage/` into `~/.agents/skills/drift-triage/` (user-wide) or `.agents/skills/drift-triage/` (project).
4. **Cursor:** Copy `skills/drift-triage/` into `~/.cursor/skills/drift-triage/` (user-wide) or `.cursor/skills/drift-triage/` (project).
5. **Other agents that read `SKILL.md`:**
   - **Gemini CLI:** Copy `skills/drift-triage/` into `~/.gemini/skills/drift-triage/` (or run `gemini skills install https://github.com/shreeraj301/claude-skills.git`).
   - **OpenCode:** Copy `skills/drift-triage/` into `~/.config/opencode/skills/drift-triage/` (global) or `.opencode/skills/drift-triage/` (project).
   - **GitHub Copilot:** Copy `skills/drift-triage/` into `~/.copilot/skills/drift-triage/` (personal) or `.github/skills/drift-triage/` (project).
6. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill drift-triage
   ```

## Files

- [`skills/drift-triage/SKILL.md`](skills/drift-triage/SKILL.md): the workflow
- [`skills/drift-triage/scripts/drift_scan.py`](skills/drift-triage/scripts/drift_scan.py): zero-dependency inventory and diff scanner (with `tailwind-default-palette.json`)
- [`skills/drift-triage/references/`](skills/drift-triage/references): stack detection, classification rubric, report template
- [`skills/drift-triage/CHANGELOG.md`](skills/drift-triage/CHANGELOG.md): version history

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
