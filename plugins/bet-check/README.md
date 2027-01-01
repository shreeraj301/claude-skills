# bet-check

Audits feature pitches and discovery briefs for solution-first framing, uncited user claims, missing kill criteria, single-option bias, and vanity metrics before you commit to building.

## What it does

- **Runs a deterministic brief auditor.** Checks any Markdown pitch or PRD locally using Python's standard library for five decision-quality gaps: missing problem statement, uncited sweeping user claims, missing kill criteria, single-option bias, and vanity-only success metrics.
- **Separates evidence from assumptions.** Tags every claim as verified, weak signal, or unverified assumption, then ranks assumptions by impact and uncertainty.
- **Designs a <1-week Riskiest Assumption Test (RAT).** Produces a concrete, falsifiable low-cost experiment with explicit kill criteria and an alternatives table (including "do nothing") without modifying the original brief.

## Who it's for

- Product designers and PMs stress-testing a feature pitch or PRD before committing a sprint.
- Design leads pushing back on solution-first stakeholder requests with concrete evidence gaps and cheaper tests.
- Founders choosing what to validate in under a week before writing production code.

## Why I made it

Most wasted design and engineering weeks start with a confident one-pager that says "most users want X", skips the current workaround, evaluates only one solution, measures clicks, and has no rule for when to stop. I wanted a fast pre-build stress test that flags those structural blind spots deterministically and turns the riskiest guess into a one-week experiment.

## What it solves

- Solution-first pitches with no stated user problem or current workaround.
- "Most users want this" claims with zero cited research or analytics.
- Feature launches measured by page views or clicks instead of behavioral outcomes.
- Bets that run forever because nobody wrote down kill criteria before starting.

## How to use it

Audit a pitch document:

```text
Use bet-check to stress-test ./discovery/ai-auto-tagging-pitch.md and design the riskiest assumption test.
```

Stress-test an inline stakeholder request:

```text
Use bet-check on this feature request: "Customers want a dark-mode PDF export with custom watermarks so we should build it next sprint and track export clicks."
```

Needs Python 3.9+.

## Testing and limits

Quick and fix-tier automated pass logged in [TESTLOG.md](TESTLOG.md) (v1.0.0, standard `docs/SKILL-TESTING.md` draft 0.6).

- **Verified:** Package, spec, agent-neutrality, and portability checks (`BC-G1`, `BC-P1`, `BC-P2`, `BC-P7`), Gate 5 fixture pack (13 of 13 planted defects across 5 planted fixtures, 0 of 5 clean, 0 of 5 lookalike, `BC-G5`), simulated 30-prompt triggering 28 of 30 full and 28 of 30 first-sentence (`BC-G3`, `BC-P4`), read-only SHA-256 check (`BC-G9`), 3x deterministic script repeatability plus 3 uncached LLM repeat runs at temp 0.4 (`BC-G11`).
- **Gate 6 (BC-G6):** Quick-tier result on 3 tasks: the independent grader, Grader B (qwen/qwen4-35b-a3b), preferred the skill over no skill on 3 of 3 tasks. Grader A (nvidia/nemotron-3-ultra-550b-a55b) agreed on 3 of 3. Combined result: 3 wins, 0 ties, 0 losses. Grader A is the same model that produced the answers, so it may favour its own output; qwen4 is the independent grader. This is not a pass against the full Gate 6 standard, which needs 4 wins out of 5 tasks.
- **Tested on:** Linux, Python 3 stdlib, `nvidia/nemotron-3-ultra-550b-a55b` (arms and Grader A, the same model, which may favour its own output), `qwen/qwen4-35b-a3b` (Grader B, independent grader, and triggering).
- **Known limits:** Audits decision rigor, evidence hygiene, and falsifiability, not market timing or engineering effort estimates. Triggering missed 2 of 15 should-fire prompts (BC-05, BC-12) that focused on assumption mapping without mentioning a pitch or brief.
- **Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, Cursor, ChatGPT, Windows, macOS, Gates 2, 7, 14, and 15, P5, and P6.

## Install

**Direct download (no CLI):** [Download `bet-check.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/bet-check.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install bet-check@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`bet-check.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/bet-check.zip) and upload it under **Settings -> Capabilities -> Skills**.
3. **OpenAI Codex:** Copy `skills/bet-check/` into `~/.agents/skills/bet-check/` (user-wide) or `.agents/skills/bet-check/` (project).
4. **Cursor:** Copy `skills/bet-check/` into `~/.cursor/skills/bet-check/` (user-wide) or `.cursor/skills/bet-check/` (project).
5. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill bet-check
   ```

## Files

- [`skills/bet-check/SKILL.md`](skills/bet-check/SKILL.md): the stress-test and RAT workflow
- [`skills/bet-check/scripts/audit_bet.py`](skills/bet-check/scripts/audit_bet.py): deterministic stdlib discovery brief auditor
- [`skills/bet-check/references/rules.md`](skills/bet-check/references/rules.md): rule definitions and RAT selection guide
- [`skills/bet-check/CHANGELOG.md`](skills/bet-check/CHANGELOG.md): version history
- [`TESTLOG.md`](TESTLOG.md): gate table, run logs, and evidence IDs

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
