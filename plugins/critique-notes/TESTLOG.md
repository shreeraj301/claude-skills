# Test log: critique-notes

- **Skill:** `critique-notes` v1.0.0
- **Standard:** `docs/SKILL-TESTING.md` (Quick and Fix tiers)
- **Date:** 2027-01-01 (IST)
- **Environment:** Linux, Python 3 stdlib (no network calls for linter)
- **Models used:**
  - Triggering (Gate 3 / P4): `bot/decision` (simulated)
  - Cold run (Gate 4), Gate 6 arms, Gate 11 repeats: `gemini-3.1-flash-lite`
  - Blind Grader A: `gemini-3.1-flash-lite`
  - Blind Grader B (second model family): `qwen/qwen4-35b-a3b`
  - Additional small-model check: `bot/decision` (logged below for transparency)
- **Expected-results hash (`tests/gate.json` SHA-256):** `7c6d9edd60752c5e`

## Gate summary

| Gate | Name | Result | Evidence ID | Notes |
| --- | --- | --- | --- | --- |
| G1 | Package & licence | PASS | `CN-G1` | `scripts/test-skills.py --quick --skill critique-notes` passed |
| P1 | Spec & budget | PASS | `CN-P1` | Description 196 chars (<= 200), body under 500 lines, no em dashes |
| P2 | Tool-agnostic wording | PASS | `CN-P2` | 0 agent-specific tool names in `SKILL.md` |
| P4 | First-sentence triggering | PASS | `CN-P4` | 27 of 30 correct, 1 of 15 false fires (simulated, `bot/decision`) |
| P5 | Cross-model portability | Not run | - | Not run on Claude-family or Codex live sessions |
| P6 | Other agent apps | Not run | - | Claude Code, Claude.ai, Codex, Cursor, Antigravity not run live |
| P7 | Script portability | PASS | `CN-P7` | Python 3 stdlib only, no hardcoded OS/user paths |
| G3 | Simulated triggering | PASS | `CN-G3` | 28 of 30 correct, 1 of 15 false fires (`evals/triggers.json`) |
| G4 | Cold run | PASS | `CN-G4` | 1 cold run via `gemini-3.1-flash-lite` (1,775 chars, SHA `05ce76e619b0f8a5`) |
| G5 | Known-answer fixtures | PASS | `CN-G5` | 10 of 10 planted caught; 0 of 5 clean and 0 of 5 lookalike false alarms |
| G6 | Blind paired comparison | PASS | `CN-G6` | Grader A (`gemini-3.1-flash-lite`): 3 of 3 wins; Grader B (`qwen/qwen4-35b-a3b`): 3 of 3 wins (3 of 3 agree) |
| G7 | Human owner review | Not run | - | Pending Shreeraj's review before merge |
| G9 | Read-only target check | PASS | `CN-G9` | SHA-256 tree hash unchanged after linter run |
| G10 | Windows / macOS | Not run | - | Linux only |
| G11 | Repeatability | PASS | `CN-G11` | Script 2x identical PASS; 3 uncached LLM runs at temp 0.4 produced 3 distinct hashes |
| G14 | Real-work chat run | Not run | - | Pending owner run in a fresh chat |
| G15 | Post-release monitoring | Not run | - | Not yet published |

## Test-before-fix log

- **Bug caught by Gate 5 lookalike `l03-open-questions-short.md`:** `scripts/lint_critique.py` initially flagged questions starting with a verb ("- Move the tax ID into the expanded row?") as `UNANCHORED_PRESCRIPTION`. Fixed as a general rule so lines ending in `?` are treated as questions rather than prescription commands. Re-ran Gate 5: 10 of 10 planted, 0 of 10 clean/lookalike false alarms.

## Gate 6 details (blind A/B, skill-neutral rubrics)

| Task | Arm model | Skill slot | Grader A (`gemini-3.1-flash-lite`) | Grader B (`qwen/qwen4-35b-a3b`) | Small-model check (`bot/decision`) |
| --- | --- | --- | --- | --- | --- |
| `cn-1` (Mobile expense wireframe) | `gemini-3.1-flash-lite` | A | with_skill | with_skill | without_skill (conf 0.201) |
| `cn-2` (Sloppy stakeholder feedback rewrite) | `gemini-3.1-flash-lite` | B | with_skill | with_skill | with_skill (conf 0.735) |
| `cn-3` (Ship-ready CSV export modal) | `gemini-3.1-flash-lite` | A | with_skill | with_skill | without_skill (conf 0.120) |

Both full LLM graders from different model families agreed 3 of 3 for `with_skill`. The small `bot/decision` classifier gave low-confidence votes (0.201 and 0.120) to the longer plain outputs on `cn-1` and `cn-3`; logged here for human review.

## Gate 11 uncached repeat runs (temperature 0.4)

- Run 1 (gemini-3.1-flash-lite): 1290 chars, SHA-256 `5fc04af1b1474c58`
- Run 2 (gemini-3.1-flash-lite): 1337 chars, SHA-256 `55309ef6af16da66`
- Run 3 (gemini-3.1-flash-lite): 1660 chars, SHA-256 `2ccada9b6557389b`

## Not run / known limits

- Claude-family live runs (Claude Code, Claude app), Codex, ChatGPT, Antigravity: Not run.
- Windows and macOS: Not run.
- Gates 7, 14, and 15, P5 and P6: Not run.
- Linter inspects text/Markdown critique drafts only; it does not parse raw Figma screenshots directly.
