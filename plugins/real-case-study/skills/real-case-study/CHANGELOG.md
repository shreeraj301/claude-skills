# Changelog

## Unreleased

- New path for projects where a target honestly doesn't apply (solo work, nothing cut, no disagreement). The interview asks one substitute probe per target, then records `None, confirmed` and leaves that section out instead of pushing the user to invent one.
- The claims ledger splits `Sourced` into `Artifact` (something the user could show a reviewer) and `User-stated` (their account, nothing to show). A number in the title, summary or outcome section needs `Artifact`.
- The voice check no longer asks the model to "read aloud". It now matches five sentences back to what the user actually said, compares sentence rhythm, and keeps the user's own words for their judgements.
- Replaced em dashes in the skill text.

## v1.0.0 (2026-11-29)

- Initial release of `real-case-study`.
- Added round-based interview covering six core targets (constraints, cuts, disagreements, failures/dead ends, defended decisions, hindsight regrets) in `references/INTERVIEW-TARGETS.md`.
- Added live claims ledger tracking (`Sourced`, `Cut`, `Illustrative, not measured`) and user voice capture across interview rounds.
- Added post-draft check combining general AI tells (`references/AI-TELLS.md`) and case-study-specific tells (`references/CASE-STUDY-TELLS.md`).
- Packaged under CC BY-NC 4.0 for Claude Code marketplace, Claude.ai/Desktop zip upload, OpenAI Codex, Cursor, Gemini CLI, OpenCode, GitHub Copilot, and `npx skills`.
