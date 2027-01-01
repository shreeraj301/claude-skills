# receipts

Checks that every quote in a research summary was actually said, word for word, by the person it is credited to, at the place it cites. It recounts claims like "most users" against the real list of participants, and flags paraphrased, spliced, misattributed and interviewer quotes. It can also build a synthesis from scratch where every finding cites verified excerpts with n of N counts.

## What it does

- **Audits an existing summary.** Finds every quote in a Markdown or text summary and checks it against the original transcripts: exact match, match with disclosed omissions, paraphrased, spliced, not found, wrong speaker, wrong file or interviewer quoted.
- **Recounts the claims.** Sentences with "most", "many", "users" or a count are checked against the participant roster. Vague quantifiers are flagged; counts must be real people, not repeated turns.
- **Flags lost context.** A quote that passes but drops a "but" or a negation that follows it gets a context warning for a human to read.
- **Builds a grounded synthesis.** Extract excerpts first, verify them, then write findings that can only cite verified excerpts, with a documented search for counter-evidence.
- **Keeps sharing separate.** Makes a separate redacted copy for sharing; the private originals are never changed.

The checks run locally in Python's standard library, with no network or model calls. It reads WebVTT, SRT, Zoom chat logs, Dovetail-style CSV and speaker-labelled text.

## Who it's for

- UX researchers and designers who synthesise interviews, especially with AI help.
- Research leads and PMs reviewing a summary before it drives a decision.
- Anyone handed an AI-written research summary who needs to know which quotes are real.

## Why I made it

AI is good at writing research summaries that sound right. It is also quietly bad at quotes: it tidies wording, merges two sentences into one, credits the interviewer's words to a participant, and turns two people into "most users". Each slip looks small, but a summary is only useful if the evidence is real. I wanted a check that goes back to the transcript for every single quote and every count, and shows exactly where each one came from.

## What it solves

- Paraphrased or invented quotes presented as verbatim.
- Quotes credited to the wrong participant, or to the interviewer.
- "Most users" claims built on one or two people.
- Findings that cannot be traced back to a transcript line or timestamp.

## How to use it

Audit a summary:

```text
Use receipts to audit this summary against the transcripts in ./interviews. Check every quote word for word, tell me who really said it, and recount every "most users".
```

Build a synthesis:

```text
Use receipts on the transcripts in ./interviews. My research question is why people stop using budgeting apps. Give me findings with n of N counts, quotes with participant and time, and documented counter-evidence.
```

Needs Python 3.9+. On Claude.ai, files you upload leave your machine, so check consent before uploading real transcripts.

## Testing and limits

Automated tests logged in [TESTLOG.md](TESTLOG.md) (v1.0.1, standard `docs/SKILL-TESTING.md` draft 0.6).

- **Verified:** Package, spec, and portability checks (`REC-G1`, `REC-P1`, `REC-P2`, `REC-P7`), bundled unit suite 14 of 14 and Gate 5 fixture pack 10 of 10 planted caught with 0 of 5 clean and 0 of 5 lookalike false positives (`REC-G5`), simulated 30-prompt triggering and first-sentence check 30 of 30 (`REC-G3`, `REC-P4`), read-only SHA-256 check (`REC-G9`), 3x deterministic script repeatability plus 3 uncached LLM repeat runs at temp 0.4 (`REC-G11-V2`).
- **Gate 6 (REC-G6-V2): failed.** Each comparison used 5 tasks. Against no skill: 3 wins, 2 ties, 0 losses. Against cheap baseline: 4 wins, 1 tie, 0 losses. 3 disagreements counted as ties, as decided by Shreeraj on 1 Jan 2027. The pass mark is at least 4 of 5 wins against no skill, plus beating or matching the cheap baseline. Raw wins for Grader A: 3 of 5 vs no skill, 4 of 5 vs cheap baseline. Raw wins for Grader B: 5 of 5 vs no skill, 5 of 5 vs cheap baseline. Graders agreed on 7 of 10.
- **Tested on:** Linux, Python 3 stdlib, `gemini-3.1-flash-lite` (arms and Grader A), `bot/decision` (Grader B).
- **Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, ChatGPT, Antigravity, audio or unlabelled transcripts, Windows, macOS, Gates 7, 14, and 15.

## Install

**Direct download (no CLI):** [Download `receipts.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/receipts.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install receipts@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`receipts.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/receipts.zip) and upload it under **Settings → Capabilities → Skills**.
3. **OpenAI Codex:** Copy `skills/receipts/` into `~/.agents/skills/receipts/` (user-wide) or `.agents/skills/receipts/` (project).
4. **Cursor:** Copy `skills/receipts/` into `~/.cursor/skills/receipts/` (user-wide) or `.cursor/skills/receipts/` (project).
5. **Other agents that read `SKILL.md`:**
   - **Gemini CLI:** Copy `skills/receipts/` into `~/.gemini/skills/receipts/` (or run `gemini skills install https://github.com/shreeraj301/claude-skills.git`).
   - **OpenCode:** Copy `skills/receipts/` into `~/.config/opencode/skills/receipts/` (global) or `.opencode/skills/receipts/` (project).
   - **GitHub Copilot:** Copy `skills/receipts/` into `~/.copilot/skills/receipts/` (personal) or `.github/skills/receipts/` (project).
6. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill receipts
   ```

## Tested on

- A real public podcast transcript (80 turns, two speakers) with a planted summary of six quotes: it passed the two real quotes (one with a context warning for the "but" that followed it), failed all four bad ones (a paraphrase, an invented line, a spliced quote and an interviewer line credited to the guest, flagged as such), and flagged the vague "most participants" claim.
- The bundled synthetic suite (14 tests): exact, normalized and cleaned matches, multi-speaker captions, six-participant counts, tampered transcripts and redaction. Run `python -m unittest discover -s tests/receipts -v` from the repo.
- Not tested: audio, unlabelled transcripts, Claude.ai upload.

## Files

- [`skills/receipts/SKILL.md`](skills/receipts/SKILL.md): the workflow
- [`skills/receipts/references/`](skills/receipts/references): formats, method, quantifiers, rules and CLI contract
- [`skills/receipts/scripts/`](skills/receipts/scripts): parser, verifier, report builder and redaction
- [`skills/receipts/CHANGELOG.md`](skills/receipts/CHANGELOG.md): version history

- [`TESTLOG.md`](TESTLOG.md): Gate table, run logs, and evidence IDs

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
