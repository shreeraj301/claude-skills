# Claude skills by Shreeraj Narwade

Small Claude skills, each doing one job well. Free to use under CC BY-NC 4.0.

This repository is a [Claude Code plugin marketplace](https://code.claude.com/docs/en/plugins/overview). Each skill is its own installable plugin under `plugins/`.

## Skills

| Skill | What it does | Install | Testing |
| --- | --- | --- | --- |
| [`real-case-study`](plugins/real-case-study/README.md) | Interviews you for real constraints, cuts, disagreements, failures, defended decisions, and regrets, tracks every claim in a sourced ledger, and strips AI tells. | [Install guide](plugins/real-case-study/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/real-case-study.zip) | [TESTLOG](plugins/real-case-study/TESTLOG.md) · Full Linux auto (G3 30/30, G6 pass: 5/5 wins vs no skill, 5/5 vs cheap) |
| [`agent-legible`](plugins/agent-legible/README.md) | Runs real user tasks through a browser agent's accessibility tree, shows what people see next to what the agent sees, fixes the controls that blocked it, and re-runs to prove the fix. | [Install guide](plugins/agent-legible/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/agent-legible.zip) | [TESTLOG](plugins/agent-legible/TESTLOG.md) · Full Linux auto (static 8/10, G3 30/30, G6 fail: 3/5 wins vs no skill, 3/5 vs cheap) |
| [`drift-guard`](plugins/drift-guard/README.md) | Reviews a PR, diff or new screen against your existing tokens, components and peer screens, and sorts every difference into misuse or new pattern for the design lead. | [Install guide](plugins/drift-guard/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/drift-guard.zip) | [TESTLOG](plugins/drift-guard/TESTLOG.md) · Full Linux auto (scan 5/5, G3 30/30, G6 pass: 5/5 wins vs no skill, 4/5 vs cheap) |
| [`state-sheet`](plugins/state-sheet/README.md) | Turns one Figma frame or screenshot into every state the screen needs (loading, empty, error, offline, long text and more) with real copy and a handoff table. | [Install guide](plugins/state-sheet/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/state-sheet.zip) | [TESTLOG](plugins/state-sheet/TESTLOG.md) · Full Linux auto (G3 30/30, G6 pass: 4/5 wins vs no skill, 5/5 vs cheap) |
| [`taste-lock`](plugins/taste-lock/README.md) | Keeps a per-project journal of approved and rejected UI choices, loads it before UI work, and catches rejected patterns that come back, even in disguise. | [Install guide](plugins/taste-lock/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/taste-lock.zip) | [TESTLOG](plugins/taste-lock/TESTLOG.md) · Full Linux auto (scan 2/2, G3 30/30, G6 fail: 3/5 wins vs no skill, 3/5 vs cheap) |
| [`receipts`](plugins/receipts/README.md) | Checks every quote in a research summary word for word against the transcripts, catches paraphrased and misattributed quotes, and recounts every "most users". | [Install guide](plugins/receipts/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/receipts.zip) | [TESTLOG](plugins/receipts/TESTLOG.md) · Full Linux auto (unit 14/14, planted 10/10, G6 fail: 3/5 wins vs no skill, 4/5 vs cheap) |
| [`handoff-set`](plugins/handoff-set/README.md) | Turns a coded prototype into a developer handoff: what's real vs mock, dead buttons, missing states, tokens, and a Playwright acceptance test that the build must pass. | [Install guide](plugins/handoff-set/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/handoff-set.zip) | [TESTLOG](plugins/handoff-set/TESTLOG.md) · Full Linux auto (browser 148/148, G3 29/30, G6 fail: 3/5 wins vs no skill, 3/5 vs cheap) |
| [`squeeze`](plugins/squeeze/README.md) | Sweeps a page from 1920 to 320 px, finds the exact widths where it scrolls sideways, overlaps or clips text, names the CSS cause, and proves the fix. | [Install guide](plugins/squeeze/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/squeeze.zip) | [TESTLOG](plugins/squeeze/TESTLOG.md) · Full Linux auto (browser 7/7, G3 30/30, G6 pass: 4/5 wins vs no skill, 3/5 vs cheap) |
| [`wayfind`](plugins/wayfind/README.md) | Walks a real flow in a browser and checks each screen for where am I, how do I go forward and what Back does, then flags filler copy that answers none of them. | [Install guide](plugins/wayfind/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/wayfind.zip) | [TESTLOG](plugins/wayfind/TESTLOG.md) · Full Linux auto (browser 5/5, G3 30/30, G6 pass: 4/5 wins vs no skill, 3/5 vs cheap) |
| [`copy-lint`](plugins/copy-lint/README.md) | Scans UI copy and error messages for dead-end wording, user blame, raw error codes, vague buttons, and broken placeholders, then rewrites them with a voice guide and 3-part error anatomy. | [Install guide](plugins/copy-lint/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/copy-lint.zip) | [TESTLOG](plugins/copy-lint/TESTLOG.md) · Quick + Fix (Linux, automated) (G3 27/30, G5 10/10, G6 fail: 1/3 wins vs no skill, 2/3 ties) |
| [`critique-notes`](plugins/critique-notes/README.md) | Writes specific, goal-anchored design critique notes (Observe -> Impact -> Question/Option) without AI flattery, and lints critique drafts for vague praise, taste commands, and fidelity-stage mismatches. | [Install guide](plugins/critique-notes/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/critique-notes.zip) | [TESTLOG](plugins/critique-notes/TESTLOG.md) · Quick + Fix (Linux, automated) (G3 28/30, G5 10/10, G6 3/3 wins on both full LLM graders) |
| [`decision-log`](plugins/decision-log/README.md) | Extracts lightweight Design Decision Records from messy threads, notes, or PRs with rejected options, Verified vs Assumption tags, tradeoffs, and reversal triggers, and validates DDR folders. | [Install guide](plugins/decision-log/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/decision-log.zip) | [TESTLOG](plugins/decision-log/TESTLOG.md) · Quick + Fix (Linux, automated) (G3 30/30, G5 10/10, G6 3/3 wins vs no skill) |
| [`tab-trap`](plugins/tab-trap/README.md) | Audits keyboard navigation in a real browser by pressing Tab and Shift+Tab to find keyboard traps, unreachable controls, invisible focus rings, obscured focus, and broken focus order. | [Install guide](plugins/tab-trap/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/tab-trap.zip) | [TESTLOG](plugins/tab-trap/TESTLOG.md) · Quick + Fix (Linux, automated) (G3 30/30, G5 5/5, G6 quick-tier: 3/3 wins vs no skill according to qwen4; bot/decision agreed but is unreliable because of position bias) |
| [`dark-check`](plugins/dark-check/README.md) | Audits dark mode in a real browser by rendering light and dark themes to catch invisible text, WCAG contrast regressions, stuck-light surfaces, vanishing input borders, and dark-on-dark SVGs. | [Install guide](plugins/dark-check/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/dark-check.zip) | [TESTLOG](plugins/dark-check/TESTLOG.md) · Quick + Fix (Linux, automated) (G3 30/30, G5 4/4, G6 quick-tier: 3/3 wins vs no skill according to qwen4; bot/decision agreed but is unreliable because of position bias) |
| [`still-motion`](plugins/still-motion/README.md) | Audits UI animations in a real browser under reduced-motion preferences to find ignored prefers-reduced-motion, unpausable infinite loops, layout-thrashing keyframes, and forced smooth scroll. | [Install guide](plugins/still-motion/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/still-motion.zip) | [TESTLOG](plugins/still-motion/TESTLOG.md) · Quick + Fix (Linux, automated) (G3 30/30, G5 5/5, G6 quick-tier: 2/3 wins vs no skill according to qwen4, 1 loss (task 2 lost because the arm model cut off its answer); bot/decision agreed but is unreliable because of position bias) |
| [`bias-lint`](plugins/bias-lint/README.md) | Audits UX surveys, participant screeners, and interview guides for leading phrasing, hypotheticals, double-barreled items, screener giveaways, and broken scales. | [Install guide](plugins/bias-lint/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/bias-lint.zip) | [TESTLOG](plugins/bias-lint/TESTLOG.md) · Quick + Fix (Linux, automated) (G3 30/30, G5 11/11, G6 quick-tier: 3/3 wins vs no skill according to qwen4, the independent grader; Grader A was the same model that produced the answers and may favour its own output; full 4-of-5 test not run) |
| [`task-probe`](plugins/task-probe/README.md) | Audits usability test task scenarios for UI label leaks, step-by-step spoon-feeding, bundled goals, leading hints, and missing pass/fail criteria. | [Install guide](plugins/task-probe/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/task-probe.zip) | [TESTLOG](plugins/task-probe/TESTLOG.md) · Quick + Fix (Linux, automated) (G3 30/30, G5 11/11, G6 quick-tier: 3/3 wins vs no skill according to qwen4, the independent grader; Grader A was the same model that produced the answers and may favour its own output; TP-T2 disagreement recorded as a tie, combined result 2 wins, 1 tie, 0 losses; full 4-of-5 test not run) |
| [`bet-check`](plugins/bet-check/README.md) | Audits feature pitches and discovery briefs for solution-first framing, uncited user claims, missing kill criteria, single-option bias, and vanity metrics. | [Install guide](plugins/bet-check/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/bet-check.zip) | [TESTLOG](plugins/bet-check/TESTLOG.md) · Quick + Fix (Linux, automated) (G3 28/30, G5 13/13, G6 quick-tier: 3/3 wins vs no skill according to qwen4, the independent grader; Grader A was the same model that produced the answers and may favour its own output; full 4-of-5 test not run) |
| [`craft-gate`](plugins/craft-gate/README.md) | Audits AI-generated UI component code for fake handlers, placeholder data, fragile focus or layout traps, and visual slop before merge. | [Install guide](plugins/craft-gate/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/craft-gate.zip) | [TESTLOG](plugins/craft-gate/TESTLOG.md) · Quick + Fix (Linux, automated) (v1.1.0, shipped at owner's call; G6 Pass 3, graders qwen4 and inkling-2-small, both calibrated 10/10 and consistent in both orders: vs no skill 4 wins, 1 tie, 0 losses; vs cheap baseline 3 wins, 1 tie, 1 loss; lost `cg_n1` to a one-line "careful senior reviewer" prompt, which caught that pressing Enter doesn't submit the form, and shipped anyway at Shreeraj's call; simulated trigger check 30/30 on qwen, but older bot/decision judge 23/30 with 7 false fires; Gate 4 and Gate 11 not rerun for v1.1.0) |

Each skill's README (linked above) has copy-paste install steps for Claude Code, Claude.ai/Desktop, OpenAI Codex, Cursor, Gemini CLI, OpenCode, GitHub Copilot, and `npx skills`.

## Install with Claude Code (marketplace)

In a Claude Code session:

```text
/plugin marketplace add shreeraj301/claude-skills
/plugin install <skill-name>@claude-skills
```

Or from a terminal:

```bash
claude plugin marketplace add shreeraj301/claude-skills
claude plugin install <skill-name>@claude-skills
```

Replace `<skill-name>` with a name from the table above.

## Download directly

**One skill into your skills folder** (macOS, Linux or WSL):

```bash
mkdir -p ~/.claude/skills && curl -fsSL https://codeload.github.com/shreeraj301/claude-skills/tar.gz/main \
  | tar -xz -C ~/.claude/skills --strip-components=4 claude-skills-main/plugins/<skill-name>/skills/<skill-name>
```

Restart Claude Code afterwards. You should see `~/.claude/skills/<skill-name>/SKILL.md`.

**Everything as a zip:** [download main.zip](https://github.com/shreeraj301/claude-skills/archive/refs/heads/main.zip), then copy `plugins/<skill-name>/skills/<skill-name>/` into `~/.claude/skills/` (or a project's `.claude/skills/`). For Claude.ai, zip that one skill folder and upload it under Settings, Capabilities, Skills.

## Licence, in plain words

Skills are licensed under [Creative Commons Attribution-NonCommercial 4.0](https://creativecommons.org/licenses/by-nc/4.0/) (CC BY-NC 4.0), not MIT.

- **You can** use, copy, change and share them for non-commercial purposes.
- **You must** credit me when you share a skill or something adapted from one: `Skill by Shreeraj Narwade, shreerajnarwade.com`. You also need to link to the licence and say if you changed it.
- **You can't** use them commercially (paid, client or company work) without a separate licence. Email [shreerajn.work@gmail.com](mailto:shreerajn.work@gmail.com) to ask about one.

See [NOTICE](NOTICE) for the attribution details and [LICENSE](LICENSE) for the full legal code. If a summary here differs from the legal code, the legal code applies.

## Layout

```text
.claude-plugin/marketplace.json     # marketplace "claude-skills"
plugins/<skill-name>/
  .claude-plugin/plugin.json        # name = <skill-name>, license: CC-BY-NC-4.0
  skills/<skill-name>/SKILL.md      # description must be 200 characters or fewer
  README.md                         # what it does, who it's for, how to install
  LICENSE                           # CC BY-NC 4.0 legal code
  NOTICE                            # attribution
```

Each skill is listed in `marketplace.json` with `"source": "./plugins/<skill-name>"`, and its entry `name` matches `plugin.json`.

## How these skills are tested

Every skill here is held to one written standard: [`docs/SKILL-TESTING.md`](docs/SKILL-TESTING.md), with a one-page version in [`docs/SKILL-TESTING-CHECKLIST.md`](docs/SKILL-TESTING-CHECKLIST.md). Each skill's results, including exact counts, grader disagreements, and what has not been tested, are in a `TESTLOG.md` beside its README.

- **Quick tier (CI on every push and PR):** `python scripts/test-skills.py --quick` runs zip content verification, Gate 1 (package, licence, notice, credit line, no secrets), P1 (spec & length budget), P2 (agent-neutral wording), P7 (script portability), and all deterministic unit tests.
- **Full Linux automated pass:** The original 9 skills have been through Gates 0 to 6, 8, 9, 11 (3 uncached runs with spread), 12, and 13 on Linux (with real Google Chrome runs for browser skills and two-model-family blind grading via `gemini-3.1-flash-lite` and `bot/decision`).
- **Quick + Fix only:** `copy-lint`, `critique-notes` and `decision-log` (design writing), and `tab-trap`, `dark-check` and `still-motion` (frontend QA), have the automated Quick and Fix tiers. The full test suite has not run on them yet.
- **Gate 6 counting:** Shreeraj decided on 1 Jan 2027 to count all 22 grader disagreements as ties. A win or a loss needs both graders to agree. Gate 6 passed for `real-case-study`, `squeeze`, `wayfind`, `drift-guard`, `state-sheet`. Gate 6 failed for `receipts`, `handoff-set`, `agent-legible`, `taste-lock`, because each beat no skill on only 3 of 5 tasks (4 are needed). All 9 skills beat the cheap baseline overall and remain published.
- **Still requires human or multi-platform runs:** Shreeraj's output review and real-work chat (Gates 7 and 14), live Claude-family / Codex / ChatGPT / Antigravity runs (P6), Windows and macOS (Gate 10), and outside users (Gate 15). See [`docs/ROADMAP.md`](docs/ROADMAP.md).

## Contact

[shreerajnarwade.com](https://shreerajnarwade.com) · [shreerajn.work@gmail.com](mailto:shreerajn.work@gmail.com)
