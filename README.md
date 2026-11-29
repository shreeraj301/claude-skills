# claude-skills

A [Claude Code](https://code.claude.com/docs/en/plugins/overview) plugin marketplace by [Shreeraj Narwade](https://shreerajnarwade.com). Each skill is packaged as its own installable plugin under `plugins/`.

## Install

In a Claude Code session:

```text
/plugin marketplace add shreeraj301/claude-skills
/plugin install <plugin-name>@claude-skills
```

Or from a terminal:

```bash
claude plugin marketplace add shreeraj301/claude-skills
claude plugin install <plugin-name>@claude-skills
```

Replace `<plugin-name>` with a name from the table below. The install id is always `<plugin-name>@claude-skills`.

You can also add the marketplace and install in one step (Claude Code v2.1.275 or later in-session, v2.1.292 or later in the shell):

```text
/plugin install <plugin-name> --marketplace shreeraj301/claude-skills
```

## Skills

| Plugin | Description |
| --- | --- |
| — | No skills published yet. |

## Layout

The marketplace root is this repository (the directory that contains `.claude-plugin/`). Each future skill is added as:

```text
plugins/<plugin-name>/
  .claude-plugin/plugin.json
  skills/<plugin-name>/SKILL.md
```

Then list it in `.claude-plugin/marketplace.json` with a relative source from the marketplace root, for example `"./plugins/<plugin-name>"`. Keep the entry `name` the same as the `name` in that plugin's `plugin.json`.

Validate locally before publishing:

```bash
claude plugin validate .
```

## License

MIT © 2026 Shreeraj Narwade
