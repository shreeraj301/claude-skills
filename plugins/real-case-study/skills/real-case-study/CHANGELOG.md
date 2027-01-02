# Changelog

## 1.1.2 (2027-01-02)

- Replaced em dashes in the skill instructions, references, and changelog with plain punctuation.

## 1.1.1 (2027-01-01)

- Front-loaded "portfolio or UX case study" into the first sentence of the description so P4 first-sentence-only triggering passes (improved from 26 of 30 to 30 of 30 in simulated eval).
- Audited README claims and added dated evidence IDs, Tested on, and Not tested lines.

## v1.1.0 (2026-12-09)

Changes from the first test pass against `docs/SKILL-TESTING.md` (three personas, with and without the skill).

- Added a choice at the start of the interview: full interview in rounds, or a quick version that asks all six targets in one message.
- Added a "Stopping early" rule: when the user asks to stop or to just write it, write from sourced rows only, name what is missing, and offer the few questions that would add the most.
- Added one question on confidentiality and naming colleagues. Roles are used until the user says names are fine.
- The ledger is now shown in full at the start and the end, and as new or changed rows in between.
- Status labels and the inline tag no longer contain a dash: `Unverified, needs source`, `Illustrative, not measured`, `[illustrative, not measured]`.
- The delivery now includes a "before you publish" list of things to check and people to ask.

## v1.0.0 - 2026-11-29

- Initial release of `real-case-study`.
- Added round-based interview covering six core targets (constraints, cuts, disagreements, failures/dead ends, defended decisions, hindsight regrets) in `references/INTERVIEW-TARGETS.md`.
- Added live claims ledger tracking (`Sourced`, `Cut`, `Illustrative - not measured`) and user voice capture across interview rounds.
- Added post-draft check combining general AI tells (`references/AI-TELLS.md`) and case-study-specific tells (`references/CASE-STUDY-TELLS.md`).
- Packaged under CC BY-NC 4.0 for Claude Code marketplace, Claude.ai/Desktop zip upload, OpenAI Codex, Cursor, Gemini CLI, OpenCode, GitHub Copilot, and `npx skills`.
