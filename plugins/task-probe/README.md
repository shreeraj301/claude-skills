# task-probe

Audits usability test task scenarios for UI label leaks, step-by-step spoon-feeding, bundled goals, leading hints, and missing pass/fail criteria before you run sessions.

## What it does

- **Runs a deterministic task auditor.** Checks every task in a usability test script locally using Python's standard library for five core validity flaws: UI label or menu-path leakage, imperative step-by-step spoon-feeding, leading outcome hints, bundled multi-goal tasks, and missing observable success criteria.
- **Reviews study-level validity.** Flags task-order contamination, missing seed data, and leading follow-up probes.
- **Rewrites flawed tasks.** Outputs goal-driven scenarios with moderator start states, observable Pass/Partial/Fail rubrics, and neutral post-task probes without modifying the original file.

## Who it's for

- Product designers and UX researchers preparing moderated or unmoderated usability tests.
- Design engineers and PMs testing prototypes who want to stop accidentally telling participants which button to click.
- Teams auditing AI-generated usability test plans before recruiting participants.

## Why I made it

Most bad usability tests fail before the first participant joins. A task that says "Click Workspace Settings and use Quick Filter to easily find your invoice" tests whether a user can read English, not whether the interface works. I wanted a fast local checker that flags label leaks, spoon-feeding, and missing rubrics automatically and rewrites them into clean behavioral scenarios.

## What it solves

- Usability tasks that quote exact button or menu names and mask findability problems.
- Imperative click-by-click instructions disguised as test tasks.
- Multi-goal tasks where observers cannot score pass or fail cleanly.
- Missing completion rubrics that turn synthesis into guesswork.

## How to use it

Audit an existing usability script:

```text
Use task-probe to audit ./studies/billing-usability.md and rewrite every flawed task with pass/fail criteria.
```

Audit against a list of UI labels:

```text
Use task-probe on this usability test plan. UI labels in the app are: Quick Filter, Workspace Settings, Export CSV, Seat Limits.
```

Needs Python 3.9+.

## Testing and limits

Quick and fix-tier automated pass logged in [TESTLOG.md](TESTLOG.md) (v1.0.0, standard `docs/SKILL-TESTING.md` draft 0.6).

- **Verified:** Package, spec, agent-neutrality, and portability checks (`TP-G1`, `TP-P1`, `TP-P2`, `TP-P7`), Gate 5 fixture pack (11 of 11 planted defects across 5 planted fixtures, 0 of 5 clean, 0 of 5 lookalike, `TP-G5`), simulated 30-prompt triggering 30 of 30 full and 30 of 30 first-sentence (`TP-G3`, `TP-P4`), read-only SHA-256 check (`TP-G9`), 3x deterministic script repeatability plus 3 uncached LLM repeat runs at temp 0.4 (`TP-G11`).
- **Gate 6 (TP-G6):** Quick-tier result on 3 tasks: the independent grader, Grader B (qwen/qwen4-35b-a3b), preferred the skill over no skill on 3 of 3 tasks. Grader A (nvidia/nemotron-3-ultra-550b-a55b) preferred the skill on 2 of 3 and called TP-T2 a tie. TP-T2 is recorded as a tie under the rule that grader disagreements count as ties. Combined result: 2 wins, 1 tie, 0 losses. Grader A is the same model that produced the answers, so it may favour its own output; qwen4 is the independent grader. This is not a pass against the full Gate 6 standard, which needs 4 wins out of 5 tasks.
- **Tested on:** Linux, Python 3 stdlib, `nvidia/nemotron-3-ultra-550b-a55b` (arms and Grader A, the same model, which may favour its own output), `qwen/qwen4-35b-a3b` (Grader B, independent grader, and triggering).
- **Known limits:** Static task auditing catches UI label leaks, imperative spoon-feeding, and rubric gaps, but cannot test live prototype dead-ends or broken seed accounts; run one dry-run pilot session before recruiting.
- **Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, Cursor, ChatGPT, Windows, macOS, Gates 2, 7, 14, and 15, P5, and P6.

## Install

**Direct download (no CLI):** [Download `task-probe.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/task-probe.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install task-probe@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`task-probe.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/task-probe.zip) and upload it under **Settings -> Capabilities -> Skills**.
3. **OpenAI Codex:** Copy `skills/task-probe/` into `~/.agents/skills/task-probe/` (user-wide) or `.agents/skills/task-probe/` (project).
4. **Cursor:** Copy `skills/task-probe/` into `~/.cursor/skills/task-probe/` (user-wide) or `.cursor/skills/task-probe/` (project).
5. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill task-probe
   ```

## Files

- [`skills/task-probe/SKILL.md`](skills/task-probe/SKILL.md): the audit and rewrite workflow
- [`skills/task-probe/scripts/audit_tasks.py`](skills/task-probe/scripts/audit_tasks.py): deterministic stdlib usability task auditor
- [`skills/task-probe/references/rules.md`](skills/task-probe/references/rules.md): rule definitions and lookalike exceptions
- [`skills/task-probe/CHANGELOG.md`](skills/task-probe/CHANGELOG.md): version history
- [`TESTLOG.md`](TESTLOG.md): gate table, run logs, and evidence IDs

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
