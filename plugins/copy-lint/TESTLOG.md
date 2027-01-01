# Test log: copy-lint

- **Skill:** `copy-lint` v1.0.0
- **Standard:** `docs/SKILL-TESTING.md` (Quick and Fix tiers)
- **Date:** 2027-01-01 (IST)
- **Environment:** Linux, Python 3 stdlib (no network calls for scanner)
- **Models used:**
  - Triggering (Gate 3 / P4): `bot/decision` (simulated)
  - Cold run (Gate 4), Gate 6 arms, Gate 11 repeats: `gemini-3.1-flash-lite`
  - Blind Grader A: `gemini-3.1-flash-lite`
  - Blind Grader B: `bot/decision`
- **Expected-results hash (`tests/gate.json` SHA-256):** `433f22d6d39ba1e6`

## Gate summary

| Gate | Name | Result | Evidence ID | Notes |
| --- | --- | --- | --- | --- |
| G1 | Package & licence | PASS | `CL-G1` | `scripts/test-skills.py --quick --skill copy-lint` passed |
| P1 | Spec & budget | PASS | `CL-P1` | Description 194 chars (<= 200), body under 500 lines, no em dashes |
| P2 | Tool-agnostic wording | PASS | `CL-P2` | 0 agent-specific tool names in `SKILL.md` |
| P4 | First-sentence triggering | PASS | `CL-P4` | 27 of 30 correct, 0 of 15 false fires (simulated, `bot/decision`) |
| P5 | Cross-model portability | Not run | - | Not run on Claude-family or Codex live sessions |
| P6 | Other agent apps | Not run | - | Claude Code, Claude.ai, Codex, Cursor, Antigravity not run live |
| P7 | Script portability | PASS | `CL-P7` | Python 3 stdlib only, no hardcoded OS/user paths |
| G3 | Simulated triggering | PASS | `CL-G3` | 27 of 30 correct, 0 of 15 false fires (`evals/triggers.json`) |
| G4 | Cold run | PASS | `CL-G4` | 1 cold run via `gemini-3.1-flash-lite` (1,455 chars, SHA `03b7f715c7cdc193`) |
| G5 | Known-answer fixtures | PASS | `CL-G5` | 10 of 10 planted caught; 0 of 5 clean and 0 of 5 lookalike false alarms |
| G6 | Blind paired comparison | FAIL (agreed count) | `CL-G6` | Counting disagreements as ties: 1 of 3 wins, 2 of 3 ties, 0 losses. Grader A: 2 of 3 wins and 1 loss. Grader B: 2 of 3 wins and 1 tie |
| G7 | Human owner review | Not run | - | Pending Shreeraj's review before merge |
| G9 | Read-only target check | PASS | `CL-G9` | SHA-256 tree hash unchanged after scanner run |
| G10 | Windows / macOS | Not run | - | Linux only |
| G11 | Repeatability | PASS | `CL-G11` | Script 2x identical PASS; 3 uncached LLM runs at temp 0.4 produced 3 distinct hashes |
| G14 | Real-work chat run | Not run | - | Pending owner run in a fresh chat |
| G15 | Post-release monitoring | Not run | - | Not yet published |

## Gate 6 details (blind A/B, skill-neutral rubrics)

| Task | Arm model | Skill slot | Grader A (`gemini-3.1-flash-lite`) | Grader B (`bot/decision`) |
| --- | --- | --- | --- | --- |
| `cl-1` (5 checkout errors + placeholders) | `gemini-3.1-flash-lite` | A | with_skill | with_skill |
| `cl-2` (SaaS billing JSON locale audit) | `gemini-3.1-flash-lite` | B | without_skill | with_skill |
| `cl-3` (Team-invite modal strings) | `gemini-3.1-flash-lite` | A | with_skill | tie |

Note on `cl-2`: Grader A preferred the plain output because it included a ready-to-paste JSON block alongside explanations. Updated `SKILL.md` Step 3 so pasted JSON/code snippets always get a ready-to-paste updated snippet alongside the audit table.

Agreed count, per the 1 Jan 2027 rule that a win or a loss needs both graders to agree: `cl-1` win, `cl-2` and `cl-3` ties. No Gate 6 rerun of the revised `SKILL.md` is recorded here; the full test suite should retest it.

## Gate 11 uncached repeat runs (temperature 0.4)

- Run 1 (gemini-3.1-flash-lite): 1329 chars, SHA-256 `0df4e9a49e5886dc`
- Run 2 (gemini-3.1-flash-lite): 1504 chars, SHA-256 `dcd28f5e8840a617`
- Run 3 (gemini-3.1-flash-lite): 1400 chars, SHA-256 `9bf7113ef83e788e`

## Not run / known limits

- Claude-family live runs (Claude Code, Claude app), Codex, ChatGPT, Antigravity: Not run.
- Windows and macOS: Not run.
- Gates 7, 14, and 15, P5 and P6: Not run.
- Non-English locales: regex patterns in `scripts/scan_copy.py` target English UI copy only.
