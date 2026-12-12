# Claude skills by Shreeraj Narwade

Small Claude skills, each doing one job well. Free to use under CC BY-NC 4.0.

This repository is a [Claude Code plugin marketplace](https://code.claude.com/docs/en/plugins/overview). Each skill is its own installable plugin under `plugins/`.

## Skills

| Skill | What it does | Install | Page |
| --- | --- | --- | --- |
| [`real-case-study`](plugins/real-case-study/README.md) | Interviews you for real constraints, cuts, disagreements, failures, defended decisions, and regrets, tracks every claim in a sourced ledger, and strips AI tells. | [Install guide](plugins/real-case-study/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/real-case-study.zip) |  |
| [`agent-legible`](plugins/agent-legible/README.md) | Runs real user tasks through a browser agent's accessibility tree, shows what people see next to what the agent sees, fixes the controls that blocked it, and re-runs to prove the fix. | [Install guide](plugins/agent-legible/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/agent-legible.zip) |  |
| [`drift-guard`](plugins/drift-guard/README.md) | Reviews a PR, diff or new screen against your existing tokens, components and peer screens, and sorts every difference into misuse or new pattern for the design lead. | [Install guide](plugins/drift-guard/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/drift-guard.zip) |  |
| [`state-sheet`](plugins/state-sheet/README.md) | Turns one Figma frame or screenshot into every state the screen needs (loading, empty, error, offline, long text and more) with real copy and a handoff table. | [Install guide](plugins/state-sheet/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/state-sheet.zip) |  |
| [`taste-lock`](plugins/taste-lock/README.md) | Keeps a per-project journal of approved and rejected UI choices, loads it before UI work, and catches rejected patterns that come back, even in disguise. | [Install guide](plugins/taste-lock/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/taste-lock.zip) |  |
| [`receipts`](plugins/receipts/README.md) | Checks every quote in a research summary word for word against the transcripts, catches paraphrased and misattributed quotes, and recounts every "most users". | [Install guide](plugins/receipts/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/receipts.zip) |  |
| [`handoff-set`](plugins/handoff-set/README.md) | Turns a coded prototype into a developer handoff: what's real vs mock, dead buttons, missing states, tokens, and a Playwright acceptance test that the build must pass. | [Install guide](plugins/handoff-set/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/handoff-set.zip) |  |
| [`squeeze`](plugins/squeeze/README.md) | Sweeps a page from 1920 to 320 px, finds the exact widths where it scrolls sideways, overlaps or clips text, names the CSS cause, and proves the fix. | [Install guide](plugins/squeeze/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/squeeze.zip) |  |
| [`wayfind`](plugins/wayfind/README.md) | Walks a real flow in a browser and checks each screen for where am I, how do I go forward and what Back does, then flags filler copy that answers none of them. | [Install guide](plugins/wayfind/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/wayfind.zip) |  |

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

Every skill here is held to one written standard: [`docs/SKILL-TESTING.md`](docs/SKILL-TESTING.md), with a one-page version in [`docs/SKILL-TESTING-CHECKLIST.md`](docs/SKILL-TESTING-CHECKLIST.md). Each skill's results, including what has not been tested, are in a `TESTLOG.md` beside its README. Not every skill has been through the full standard yet; [`docs/ROADMAP.md`](docs/ROADMAP.md) says where each one stands.

`python tools/gatecheck.py <skill-folder>` runs the checks that need no agent. `standard-tests/` holds one correct toy skill and three broken on purpose, used to check that the standard catches what it should.

## Contact

[shreerajnarwade.com](https://shreerajnarwade.com) · [shreerajn.work@gmail.com](mailto:shreerajn.work@gmail.com)
