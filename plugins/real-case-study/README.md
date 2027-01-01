# real-case-study

Interview-first portfolio case study writer. Interviews you until a project write-up has real constraints, what was cut and why, who disagreed, what failed, which decisions you still defend, and what you would change, tracks every number and team detail in a sourced claims ledger, and checks the draft for AI writing tells.

## What it does

- **Interviews before it writes.** Asks for six things most case studies skip: the real constraints, what was cut and why, who disagreed, what failed, which decisions you still defend, and what you would change.
- **Offers a quick version.** Pick the full interview (about six short rounds) or one message that asks all six at once.
- **Keeps a claims ledger.** Every number, outcome and team detail gets a source, or stays out of the draft. Claims from an old write-up start as "Unverified, needs source".
- **Asks before naming people.** Checks once for NDAs and whether colleagues can be named, and writes roles until you say names are fine.
- **Writes in your voice.** Keeps your own phrasing, strips common AI writing tells, and ends with a short list of things to check before you publish.

## Who it's for

- Designers writing or rewriting portfolio case studies.
- Anyone turning a project into a write-up for a job application, client pitch or public post.
- Reviewers who want to know which claims in a case study are actually backed up.

## Why I made it

Most portfolio case studies read the same: a clean problem, a clean process, a big number at the end. The parts that show real judgement, like what got cut, who pushed back and what went wrong, are exactly what gets polished away, and AI makes that worse by filling gaps with plausible numbers. I wanted something that asks the hard questions first and refuses to put a claim in the draft until it has a source.

## What it solves

- Inflated or unsourced numbers carried over from an old write-up.
- Case studies with no constraints, trade-offs or failures in them.
- Colleagues or clients named without checking first.
- Drafts that sound AI-written instead of like the person who did the work.

## How to use it

Ask for it in plain words, for example "help me write a case study for my checkout redesign" or "audit this case study draft". Share any old write-up, notes or project docs first. It shows the claims ledger, asks which interview length you want, then writes the draft once the claims are settled.

## Testing and limits

Full automated pass logged in [TESTLOG.md](TESTLOG.md) (v1.1.1, standard `docs/SKILL-TESTING.md` draft 0.6).

- **Verified:** Package and spec checks (`RCS-G1`, `RCS-P1`, `RCS-P2`), simulated 30-prompt triggering and first-sentence check 30 of 30 (`RCS-G3`, `RCS-P4`), 5 held-out targets (`RCS-G5`), limits and read-only safety (`RCS-G8`, `RCS-G9`), and 3 uncached repeat runs at temperature 0.4 (`RCS-G11-V2`, 3 of 3 passed, 279-char spread).
- **Gate 6 (RCS-G6-V2): passed.** Each comparison used 5 tasks. Against no skill: 5 wins, 0 ties, 0 losses. Against cheap baseline: 5 wins, 0 ties, 0 losses. The pass mark is at least 4 of 5 wins against no skill, plus beating or matching the cheap baseline. Raw wins for Grader A: 5 of 5 vs no skill, 5 of 5 vs cheap baseline. Raw wins for Grader B: 5 of 5 vs no skill, 5 of 5 vs cheap baseline. Graders agreed on 10 of 10.
- **Tested on:** Linux, `gemini-3.1-flash-lite` (arms and Grader A), `bot/decision` (Grader B).
- **Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, ChatGPT, Antigravity, Windows, macOS, Shreeraj review and real-work chat (Gates 7 and 14), outside users (Gate 15).

## Install

**Direct download (no CLI):** [Download `real-case-study.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/real-case-study.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install real-case-study@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`real-case-study.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/real-case-study.zip) and upload it under **Settings -> Capabilities -> Skills**.
3. **OpenAI Codex:** Copy `skills/real-case-study/` into `~/.agents/skills/real-case-study/` (user-wide) or `.agents/skills/real-case-study/` (project).
4. **Cursor:** Copy `skills/real-case-study/` into `~/.cursor/skills/real-case-study/` (user-wide) or `.cursor/skills/real-case-study/` (project).
5. **Other agents that read `SKILL.md`:**
   - **Gemini CLI:** Copy `skills/real-case-study/` into `~/.gemini/skills/real-case-study/`.
   - **OpenCode:** Copy `skills/real-case-study/` into `~/.config/opencode/skills/real-case-study/` (global) or `.opencode/skills/real-case-study/` (project).
   - **GitHub Copilot:** Copy `skills/real-case-study/` into `~/.copilot/skills/real-case-study/` (personal) or `.github/skills/real-case-study/` (project).
6. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill real-case-study
   ```

## Files

- [`skills/real-case-study/SKILL.md`](skills/real-case-study/SKILL.md): Core workflow and YAML frontmatter
- [`skills/real-case-study/references/`](skills/real-case-study/references): Interview targets, AI tells, and case-study tells
- [`skills/real-case-study/CHANGELOG.md`](skills/real-case-study/CHANGELOG.md): Version history
- [`TESTLOG.md`](TESTLOG.md): Gate table, run logs, and evidence IDs

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
