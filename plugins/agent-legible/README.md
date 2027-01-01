# agent-legible

Tests whether an AI browser agent can actually use your website. It runs real user tasks (sign up, filter, add to cart, check out) through the page's accessibility tree, the same view browser agents rely on, and shows each step as a pair: the screenshot a person sees next to the tree the agent reads. Then it fixes the controls that stopped the agent and runs the same tasks again to prove they pass.

## What it does

- **Runs tasks the way an agent sees the page.** Every step is driven by accessible role, name, label or keyboard only. No CSS selectors, no `data-testid`, no clicking at coordinates.
- **Logs every blocker, not just the first.** A step the agent can't do is marked `STUCK` with the reason (no accessible name, a clickable `<div>`, a hover-only menu, a placeholder-only field). The run keeps going so one pass lists every blocker in the task.
- **Explains and fixes them.** Each blocker is traced to its element or component and fixed with native HTML first (`<button>`, `<label for>`, `<select>`, `<dialog>`), keeping the visual design as it was.
- **Proves the fix.** The same tasks run again, and a standalone HTML report shows before and after side by side, with counts like `Tasks passed: 0/1 → 1/1` instead of a made-up score. It can also export a split-screen video.

It has three modes:

| Mode | When | What you get |
| --- | --- | --- |
| A. Live browser + your code | Playwright or a browser MCP, and the source is in the workspace | Run, diagnose, fix, re-run, before/after report |
| B. Live browser, read-only | You can open the URL but can't edit the code | Run, diagnose, copy-paste patches for each blocker |
| C. Static fallback | No browser (for example Claude.ai), or you paste HTML/JSX | A labelled `[Simulated A11y Tree]`, findings and repaired markup |

## Who it's for

- Designers and front-end developers who want their product to work for AI agents as well as people.
- Teams shipping sites that people will reach through agentic browsers and assistants.
- Anyone who has heard "the agent couldn't find the button" and wants to see exactly why.

## Why I made it

More people now send an agent to use a website for them. Agents don't look at the page the way we do; they read the accessibility tree. A button with only an icon, a dropdown made of `<div>`s or an action that appears only on hover can look fine on screen and be invisible to an agent. Accessibility audits list rule violations, but they don't show a task failing and then passing. I wanted the proof: here's what you see, here's what the agent sees, here's where it got stuck, here's the fix, and here it is passing.

## What it solves

- Agents silently failing on controls that look fine to people.
- Accessibility work that is hard to prioritise, because this ties each fix to a real task that was blocked.
- Fixes nobody checks: the same task runs again after the change.

## How to use it

Give it a URL (or paste the HTML) and one to three tasks:

```text
Use agent-legible on http://localhost:3000. Tasks: sign up with a test email; filter shoes, pick size 10, add to cart, open checkout.
```

If you give only a URL, it suggests two or three core tasks and checks them with you first. It uses dummy test data and stops before anything irreversible, such as real payments, placing orders or deleting accounts.

**Requirements for the bundled runner (Modes A and B):** Node 18+, Python 3.9+, and Playwright in the project you test:

```bash
npm i -D playwright && npx playwright install chromium
```

FFmpeg is needed only for the optional video export. Mode C needs nothing.

## Install

**Direct download (no CLI):** [Download `agent-legible.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/agent-legible.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install agent-legible@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`agent-legible.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/agent-legible.zip) and upload it under **Settings → Capabilities → Skills**.
3. **OpenAI Codex:** Copy `skills/agent-legible/` into `~/.agents/skills/agent-legible/` (user-wide) or `.agents/skills/agent-legible/` (project).
4. **Cursor:** Copy `skills/agent-legible/` into `~/.cursor/skills/agent-legible/` (user-wide) or `.cursor/skills/agent-legible/` (project).
5. **Other agents that read `SKILL.md`:**
   - **Gemini CLI:** Copy `skills/agent-legible/` into `~/.gemini/skills/agent-legible/` (or run `gemini skills install https://github.com/shreeraj301/claude-skills.git`).
   - **OpenCode:** Copy `skills/agent-legible/` into `~/.config/opencode/skills/agent-legible/` (global) or `.opencode/skills/agent-legible/` (project).
   - **GitHub Copilot:** Copy `skills/agent-legible/` into `~/.copilot/skills/agent-legible/` (personal) or `.github/skills/agent-legible/` (project).
6. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill agent-legible
   ```

## Testing and limits

Automated tests logged in [TESTLOG.md](TESTLOG.md) (v1.0.2, standard `docs/SKILL-TESTING.md` draft 0.6).

- **Verified:** Package, spec, and portability checks (`AL-G1`, `AL-P1`, `AL-P2`, `AL-P7`), contract test (`test_skill_contract.py`), static suite 8 of 10 planted caught with 0 of 5 clean and 0 of 8 lookalike false positives (`AL-G5`), simulated triggering and first-sentence check 30 of 30 (`AL-G3`, `AL-P4`), read-only safety (`AL-G9`), and 3 uncached repeat runs at temp 0.4 (`AL-G11`, 623-char spread).
- **Gate 6 (AL-G6): failed.** Each comparison used 5 tasks. Against no skill: 3 wins, 2 ties, 0 losses. Against cheap baseline: 3 wins, 2 ties, 0 losses. 4 disagreements counted as ties, as decided by Shreeraj on 1 Jan 2027. The pass mark is at least 4 of 5 wins against no skill, plus beating or matching the cheap baseline. Raw wins for Grader A: 5 of 5 vs no skill, 4 of 5 vs cheap baseline. Raw wins for Grader B: 3 of 5 vs no skill, 4 of 5 vs cheap baseline. Graders agreed on 6 of 10.
- **Tested on:** Linux, Python 3, Node 24, Google Chrome via Playwright, `gemini-3.1-flash-lite` (arms and Grader A), `bot/decision` (Grader B).
- **Not tested:** Live public websites, Claude-family live runs (Claude Code, Claude app), Codex, ChatGPT, Antigravity, Firefox, WebKit, screen readers, Windows, macOS, Gates 7, 14, and 15.

## Files

- [`skills/agent-legible/SKILL.md`](skills/agent-legible/SKILL.md): the workflow
- [`skills/agent-legible/scripts/`](skills/agent-legible/scripts): `probe_step.mjs` (Playwright task runner), `build_report.py` (before/after HTML report), `export_comparison.py` (optional video), `static_audit.py` (no-browser fallback)
- [`skills/agent-legible/references/`](skills/agent-legible/references): browser backends, failure types and fixes, HTML checklist
- [`skills/agent-legible/CHANGELOG.md`](skills/agent-legible/CHANGELOG.md): version history

- [`TESTLOG.md`](TESTLOG.md): Gate table, run logs, and evidence IDs

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
