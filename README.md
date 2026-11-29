# Claude skills by Shreeraj Narwade

Small Claude skills, each doing one job well. Every skill is tested against plain Claude on a real task before it's published. Each one also has a page with a live demo and usage notes at **[shreerajnarwade.com/claude-skills/](https://shreerajnarwade.com/claude-skills/)**.

This repository is a [Claude Code plugin marketplace](https://code.claude.com/docs/en/plugins/overview). Each skill is its own installable plugin under `plugins/`.

## Skills

| Skill | What it does | Install | Page |
| --- | --- | --- | --- |
| [`real-case-study`](plugins/real-case-study/README.md) | Interviews you for real constraints, cuts, disagreements, failures, defended decisions, and regrets, tracks every claim in a sourced ledger, and strips AI tells. | [Install guide](plugins/real-case-study/README.md#install) · [Zip](https://github.com/shreeraj301/claude-skills/raw/main/dist/real-case-study.zip) | — |

See [`plugins/real-case-study/README.md`](plugins/real-case-study/README.md#install) for copy-paste install steps across Claude Code, Claude.ai/Desktop, OpenAI Codex, Cursor, Gemini CLI, OpenCode, GitHub Copilot, and `npx skills`.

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
  skills/<skill-name>/SKILL.md
  LICENSE                           # CC BY-NC 4.0 legal code
  NOTICE                            # attribution
```

Each skill is listed in `marketplace.json` with `"source": "./plugins/<skill-name>"`, and its entry `name` matches `plugin.json`.

## Contact

[shreerajnarwade.com](https://shreerajnarwade.com) · [shreerajn.work@gmail.com](mailto:shreerajn.work@gmail.com)
