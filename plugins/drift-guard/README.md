# drift-guard

Reviews a pull request, a git diff or a new screen against the design system the codebase already has: its tokens, its shared components and the screens that already do the same job. For every difference it answers one question for the design lead: **is this a new pattern, or misuse of one we already have?** No Figma file or mockup needed.

## What it does

- **Maps the existing system.** It reads tokens from CSS variables, Tailwind v3 config or v4 `@theme`, SCSS and JSON token files, lists the shared components (including shadcn/Radix, MUI, Chakra and similar), and picks peer screens to compare against.
- **Scans three kinds of drift:**
  - **Token drift:** hard-coded colours, spacing, type sizes, radii and shadows, Tailwind arbitrary values like `p-[15px]`, and default palette classes like `bg-blue-600` where the project has its own colour tokens. Each finding comes with the nearest existing token.
  - **Component duplication:** a new `StatusPill` when `Badge` exists, a hand-made overlay when `Dialog` exists.
  - **Pattern non-reuse:** headers, form fields, empty and error states that differ from peer screens.
- **Sorts every finding** into Drop-in Fix, Extend Existing, Pattern Non-Reuse or New Pattern Candidate, and gives a verdict (Clean, Minor Drift, Needs Design Review or High Drift) using fixed rules, so the same diff gets the same verdict.
- **Reports, doesn't rewrite.** It's read-only unless you ask it to apply fixes, and every token, component or peer screen it cites is one it actually read.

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
Run drift-guard on this branch against main.
```

Or point it at files or a pasted snippet:

```text
Use drift-guard to check src/app/billing/page.tsx.
```

The bundled scanner needs Python 3.9+ and nothing else. Without a shell, the skill follows the same steps by reading the files directly.

## Install

**Direct download (no CLI):** [Download `drift-guard.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/drift-guard.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install drift-guard@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`drift-guard.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/drift-guard.zip) and upload it under **Settings → Capabilities → Skills**.
3. **OpenAI Codex:** Copy `skills/drift-guard/` into `~/.agents/skills/drift-guard/` (user-wide) or `.agents/skills/drift-guard/` (project).
4. **Cursor:** Copy `skills/drift-guard/` into `~/.cursor/skills/drift-guard/` (user-wide) or `.cursor/skills/drift-guard/` (project).
5. **Other agents that read `SKILL.md`:**
   - **Gemini CLI:** Copy `skills/drift-guard/` into `~/.gemini/skills/drift-guard/` (or run `gemini skills install https://github.com/shreeraj301/claude-skills.git`).
   - **OpenCode:** Copy `skills/drift-guard/` into `~/.config/opencode/skills/drift-guard/` (global) or `.opencode/skills/drift-guard/` (project).
   - **GitHub Copilot:** Copy `skills/drift-guard/` into `~/.copilot/skills/drift-guard/` (personal) or `.github/skills/drift-guard/` (project).
6. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill drift-guard
   ```

## Testing and limits

Full automated pass logged in [TESTLOG.md](TESTLOG.md) (v1.0.1, standard `docs/SKILL-TESTING.md` draft 0.6).

- **Verified:** Package, spec, and portability checks (`DG-G1`, `DG-P1`, `DG-P2`, `DG-P7`), deterministic `scripts/drift_scan.py --check` catching 5 of 5 planted token/spacing/radius defects with 0 clean false positives and 3x identical hashes (`DG-G5`, `DG-G9`, `DG-G11`), simulated triggering and first-sentence check 30 of 30 (`DG-G3`, `DG-P4`), and 3 uncached LLM repeat runs at temp 0.4 (803-char spread).
- **Gate 6 (DG-G6): passed.** Each comparison used 5 tasks. Against no skill: 5 wins, 0 ties, 0 losses. Against cheap baseline: 4 wins, 1 tie, 0 losses. 1 disagreement counted as a tie, as decided by Shreeraj on 1 Jan 2027. The pass mark is at least 4 of 5 wins against no skill, plus beating or matching the cheap baseline. Raw wins for Grader A: 5 of 5 vs no skill, 5 of 5 vs cheap baseline. Raw wins for Grader B: 5 of 5 vs no skill, 4 of 5 vs cheap baseline. Graders agreed on 9 of 10.
- **Tested on:** Linux, Python 3 stdlib, `gemini-3.1-flash-lite` (arms and Grader A), `bot/decision` (Grader B).
- **Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, ChatGPT, Antigravity, Windows, macOS, Gates 7, 14, and 15.

## Files

- [`skills/drift-guard/SKILL.md`](skills/drift-guard/SKILL.md): the workflow
- [`skills/drift-guard/scripts/drift_scan.py`](skills/drift-guard/scripts/drift_scan.py): zero-dependency inventory and diff scanner (with `tailwind-default-palette.json`)
- [`skills/drift-guard/references/`](skills/drift-guard/references): stack detection, classification rubric, report template
- [`skills/drift-guard/CHANGELOG.md`](skills/drift-guard/CHANGELOG.md): version history

- [`TESTLOG.md`](TESTLOG.md): Gate table, run logs, and evidence IDs

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
