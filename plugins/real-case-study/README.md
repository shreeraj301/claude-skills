# real-case-study

Interview-first portfolio case study writer. Interviews you until a project write-up has real constraints, what was cut and why, who disagreed, what failed, which decisions you still defend, and what you would change, tracks every number and team detail in a sourced claims ledger, and checks the draft for AI writing tells.

Tested on: **OpenAI Codex** (`codex-cli 0.171.0-alpha.13.2`), **Antigravity** (plus `npx skills add` install and `claude plugin validate`; live Claude Code chat testing is pending local OAuth re-authentication).

## Install

**Direct download (no CLI):** [Download `real-case-study.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/real-case-study.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install real-case-study@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`real-case-study.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/real-case-study.zip) and upload it under **Settings → Capabilities → Skills**.
3. **OpenAI Codex:** Copy `skills/real-case-study/` into `~/.agents/skills/real-case-study/` (user-wide) or `.agents/skills/real-case-study/` (project).
4. **Cursor:** Copy `skills/real-case-study/` into `~/.cursor/skills/real-case-study/` (user-wide) or `.cursor/skills/real-case-study/` (project).
5. **Other agents that read `SKILL.md`:**
   - **Gemini CLI:** Copy `skills/real-case-study/` into `~/.gemini/skills/real-case-study/` (or run `gemini skills install https://github.com/shreeraj301/claude-skills.git`).
   - **OpenCode:** Copy `skills/real-case-study/` into `~/.config/opencode/skills/real-case-study/` (global) or `.opencode/skills/real-case-study/` (project).
   - **GitHub Copilot:** Copy `skills/real-case-study/` into `~/.copilot/skills/real-case-study/` (personal) or `.github/skills/real-case-study/` (project).
6. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill real-case-study
   ```

## Files

- [`skills/real-case-study/SKILL.md`](skills/real-case-study/SKILL.md) — Core workflow and YAML frontmatter
- [`skills/real-case-study/references/`](skills/real-case-study/references) — Interview targets, AI tells, and case-study tells
- [`skills/real-case-study/CHANGELOG.md`](skills/real-case-study/CHANGELOG.md) — Version history starting at `v1.0.0`

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
