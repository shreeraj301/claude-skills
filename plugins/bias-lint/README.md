# bias-lint

Audits UX surveys, participant screeners, and interview guides for leading phrasing, hypotheticals, double-barreled items, screener giveaways, and broken scales before you field them.

## What it does

- **Runs a deterministic question linter.** Checks every numbered item and its answer choices locally using Python's standard library for seven concrete research defects: leading phrasing, hypothetical speculation, double-barreled items, binary screener giveaways, imbalanced rating scales, overlapping or gapped numeric ranges, and closed yes/no traps in interview guides.
- **Checks subtle semantic bias.** Reviews question order, priming, internal jargon, and missing opt-outs.
- **Rewrites every flagged item.** Gives a drop-in neutral, past-behavior-anchored replacement and a clean ready-to-field copy of the full instrument without touching the original file.

## Who it's for

- Product designers and UX researchers drafting interview guides, screeners, or surveys.
- PMs and founders running customer discovery who want to catch Mom Test violations before talking to users.
- Teams reviewing AI-drafted research plans before spending recruitment budget.

## Why I made it

AI tools draft research scripts fast, and they quietly slip in leading phrasing ("how easy was it"), hypotheticals ("would you pay for this"), Yes/No screener giveaways, and lopsided scales. Once a bad survey or screener goes out, the data is poisoned and you cannot fix it in synthesis. I wanted a fast pre-flight linter that catches structural wording defects deterministically and rewrites them cleanly.

## What it solves

- Screener questions that tell professional test-takers which box to click.
- Surveys that ask two questions in one item or use overlapping age/frequency buckets.
- Interview guides full of closed yes/no prompts and future-tense speculation.
- Leading wording that inflates satisfaction scores.

## How to use it

Audit a research file:

```text
Use bias-lint to audit ./research/onboarding-survey.md and rewrite every flagged question.
```

Audit an inline screener and interview guide:

```text
Use bias-lint on this recruitment screener and interview guide before we send it to participants.
```

Needs Python 3.9+.

## Testing and limits

Quick and fix-tier automated pass logged in [TESTLOG.md](TESTLOG.md) (v1.0.0, standard `docs/SKILL-TESTING.md` draft 0.6).

- **Verified:** Package, spec, agent-neutrality, and portability checks (`BL-G1`, `BL-P1`, `BL-P2`, `BL-P7`), Gate 5 fixture pack (11 of 11 planted defects across 6 planted fixtures, 0 of 5 clean, 0 of 5 lookalike, `BL-G5`), simulated 30-prompt triggering 30 of 30 full and 30 of 30 first-sentence (`BL-G3`, `BL-P4`), read-only SHA-256 check (`BL-G9`), 3x deterministic script repeatability plus 3 uncached LLM repeat runs at temp 0.4 (`BL-G11`).
- **Gate 6 (BL-G6):** Quick-tier result on 3 tasks: the independent grader, Grader B (qwen/qwen4-35b-a3b), preferred the skill over no skill on 3 of 3 tasks. Grader A (nvidia/nemotron-3-ultra-550b-a55b) agreed on 3 of 3. Combined result: 3 wins, 0 ties, 0 losses. Grader A is the same model that produced the answers, so it may favour its own output; qwen4 is the independent grader. This is not a pass against the full Gate 6 standard, which needs 4 wins out of 5 tasks.
- **Tested on:** Linux, Python 3 stdlib, `nvidia/nemotron-3-ultra-550b-a55b` (arms and Grader A, the same model, which may favour its own output), `qwen/qwen4-35b-a3b` (Grader B, independent grader, and triggering).
- **Known limits:** Deterministic linter checks English structural patterns only; subtle domain priming and cultural ambiguity still require a human pilot with 1 or 2 real participants.
- **Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, Cursor, ChatGPT, Windows, macOS, Gates 2, 7, 14, and 15, P5, and P6.

## Install

**Direct download (no CLI):** [Download `bias-lint.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/bias-lint.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install bias-lint@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`bias-lint.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/bias-lint.zip) and upload it under **Settings -> Capabilities -> Skills**.
3. **OpenAI Codex:** Copy `skills/bias-lint/` into `~/.agents/skills/bias-lint/` (user-wide) or `.agents/skills/bias-lint/` (project).
4. **Cursor:** Copy `skills/bias-lint/` into `~/.cursor/skills/bias-lint/` (user-wide) or `.cursor/skills/bias-lint/` (project).
5. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill bias-lint
   ```

## Files

- [`skills/bias-lint/SKILL.md`](skills/bias-lint/SKILL.md): the audit and rewrite workflow
- [`skills/bias-lint/scripts/lint_questions.py`](skills/bias-lint/scripts/lint_questions.py): deterministic stdlib question linter
- [`skills/bias-lint/references/rules.md`](skills/bias-lint/references/rules.md): rule definitions and lookalike exceptions
- [`skills/bias-lint/CHANGELOG.md`](skills/bias-lint/CHANGELOG.md): version history
- [`TESTLOG.md`](TESTLOG.md): gate table, run logs, and evidence IDs

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
