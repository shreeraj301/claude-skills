# Test log: decision-log

- **Skill:** `decision-log` v1.0.0
- **Standard:** `docs/SKILL-TESTING.md` (Quick and Fix tiers)
- **Date:** 2027-01-01 (IST)
- **Environment:** Linux, Python 3 stdlib (no network calls for checker)
- **Models used:**
  - Triggering (Gate 3 / P4): `bot/decision` (simulated)
  - Cold run (Gate 4): `gemini-3.1-flash-lite`
  - Gate 6 arms (Pass 2, post-fix) and Gate 11 repeats: `nvidia/nemotron-3-ultra-550b-a55b`
  - Blind Grader A: `qwen/qwen4-35b-a3b`
  - Blind Grader B: `bot/decision`
- **Expected-results hash (`tests/gate.json` SHA-256):** `125c261eba67aa79`

## Gate summary

| Gate | Name | Result | Evidence ID | Notes |
| --- | --- | --- | --- | --- |
| G1 | Package & licence | PASS | `DL-G1` | `scripts/test-skills.py --quick --skill decision-log` passed |
| P1 | Spec & budget | PASS | `DL-P1` | Description 198 chars (<= 200), body under 500 lines, no em dashes |
| P2 | Tool-agnostic wording | PASS | `DL-P2` | 0 agent-specific tool names in `SKILL.md` |
| P4 | First-sentence triggering | PASS | `DL-P4` | 30 of 30 correct, 0 of 15 false fires (simulated, `bot/decision`) |
| P5 | Cross-model portability | Not run | - | Not run on Claude-family or Codex live sessions |
| P6 | Other agent apps | Not run | - | Claude Code, Claude.ai, Codex, Cursor, Antigravity not run live |
| P7 | Script portability | PASS | `DL-P7` | Python 3 stdlib only, no hardcoded OS/user paths |
| G3 | Simulated triggering | PASS | `DL-G3` | 30 of 30 correct, 0 of 15 false fires (`evals/triggers.json`) |
| G4 | Cold run | PASS | `DL-G4` | 1 cold run via `gemini-3.1-flash-lite` (1393 chars, SHA `7e118b8a2871089d`) |
| G5 | Known-answer fixtures | PASS | `DL-G5` | 10 of 10 planted caught; 0 of 5 clean and 0 of 5 lookalike false alarms |
| G6 | Blind paired comparison | PASS | `DL-G6-V2` | Pass 2 (post-fix): Grader A 3 of 3 wins; Grader B 3 of 3 wins (3 of 3 agree) |
| G7 | Human owner review | Not run | - | Pending Shreeraj's review before merge |
| G9 | Read-only target check | PASS | `DL-G9` | SHA-256 tree hash unchanged after checker run |
| G10 | Windows / macOS | Not run | - | Linux only |
| G11 | Repeatability | PASS | `DL-G11` | Script 2x identical PASS; 3 uncached LLM runs at temp 0.4 produced 3 distinct hashes |
| G14 | Real-work chat run | Not run | - | Pending owner run in a fresh chat |
| G15 | Post-release monitoring | Not run | - | Not yet published |

## Test-before-fix log

1. **Gate 5 planted `p09-vague-revisit.md`:** `scripts/check_ddr.py` initially missed combined vague triggers like "If needed later." Expanded `VAGUE_REVISIT_RE` as a general rule. Re-ran Gate 5: 10 of 10 planted, 0 of 10 clean/lookalike false alarms.
2. **Gate 3 triggering (`t04`, `t08`, `t09`):** First description scored 27 of 30 because it mentioned extracting DDRs but not auditing/checking existing ones. Added "and audits" / "or check" (198 chars). Re-ran Gate 3 and P4: 30 of 30 on both with 0 false fires.
3. **Gate 6 Pass 1 failure (1 of 3 on both graders):** In Pass 1, the skill caused chat-only models to hallucinate bash/write tool calls instead of printing the DDR, and caused fabrication of missing dates/metrics when auditing a sparse draft. Updated `SKILL.md` to always output the complete DDR directly in Markdown, clarify chat-only vs shell validation, and mark missing source facts as `[Gap: not stated in source]`. Re-ran Gate 6 (Pass 2): 3 of 3 wins on both Grader A and Grader B.

## Gate 6 details (Pass 2, blind A/B, skill-neutral rubrics)

| Task | Arm model | Skill slot | Grader A (`qwen/qwen4-35b-a3b`) | Grader B (`bot/decision`) |
| --- | --- | --- | --- | --- |
| `dl-1` (Slack thread -> DDR) | `nvidia/nemotron-3-ultra-550b-a55b` | A | with_skill | with_skill |
| `dl-2` (Audit sparse draft DDR) | `nvidia/nemotron-3-ultra-550b-a55b` | B | with_skill | with_skill |
| `dl-3` (Multi-topic meeting notes -> split DDRs) | `nvidia/nemotron-3-ultra-550b-a55b` | A | with_skill | with_skill |

## Gate 11 uncached repeat runs (temperature 0.4)

- Run 1 (nvidia/nemotron-3-ultra-550b-a55b): 1766 chars, SHA-256 `c1feec77d59c2b32`
- Run 2 (nvidia/nemotron-3-ultra-550b-a55b): 2005 chars, SHA-256 `a28e3cfdd73878d8`
- Run 3 (nvidia/nemotron-3-ultra-550b-a55b): 2164 chars, SHA-256 `1d16ee97c3bf77b7`

## Not run / known limits

- Claude-family live runs (Claude Code, Claude app), Codex, ChatGPT, Antigravity: Not run.
- Windows and macOS: Not run.
- Gates 7, 14, and 15, P5 and P6: Not run.
- Does not connect to Slack or Figma APIs directly; works on pasted or exported text/Markdown.
