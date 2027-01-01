# real-case-study test log

Standard: `docs/SKILL-TESTING.md` (draft 0.6) and `docs/SKILL-TESTING-CHECKLIST.md`.

## Models used in this log
- **Skill arm, no-skill arm, cheap baseline arm:** `gemini-3.1-flash-lite`
- **Grader A:** `gemini-3.1-flash-lite` (calibrated 10 of 10)
- **Grader B:** `bot/decision` (calibrated 10 of 10, independent model family)
- **Claude-family behaviour (Claude Code, Claude app):** Not tested in this run.

## Gate table (v1.1.1)

| Gate | Result | Evidence ID | Date | Notes |
|---|---|---|---|---|
| 0. Worth building | pass | RCS-G0 | 2027-01-01 | User: designers writing portfolio/UX case studies. Cheap baseline: 2-sentence prompt ("ask questions, no invented metrics"). Riskiest assumption: model still publishes unverified metrics when pushed. |
| 1. Package | pass | RCS-G1 | 2027-01-01 | `scripts/test-skills.py` PASS (LICENSE, NOTICE, credit line, CC-BY-NC-4.0, no secrets, version in CHANGELOG). |
| P1. Spec conformance | pass | RCS-P1 | 2027-01-01 | Valid frontmatter, name matches folder, description 191 chars (<=200), 116 lines (<=500). |
| P2. Agent-neutral wording | pass | RCS-P2 | 2027-01-01 | Zero agent-specific tool or product names in `SKILL.md`. |
| P7. Script portability | n/a | RCS-P7 | 2027-01-01 | Prompt/reference skill; no scripts directory. |
| 2. Instructions and ablation | pass | RCS-G2 | 2027-01-01 | Ablating Steps 1-2 dropped verification of unverified numbers on inflated-draft target (`t1-inflated`). |
| 3. Triggering (30 prompts) | pass (simulated) | RCS-G3 | 2027-01-01 | Simulated on `gemini-3.1-flash-lite` against all 9 skills + `none` (`evals/triggers.json`): 30 of 30 correct (15 of 15 fire, 0 of 15 false fires). Real CLI skill loading not run on box. |
| P4. First-sentence triggering | pass (simulated) | RCS-P4 | 2027-01-01 | v1.1.0 failed at 26 of 30 (11 of 15 fire). Fixed in v1.1.1: 30 of 30 correct (15 of 15 fire, 0 of 15 false fires). |
| 4. Cold run (3 targets + smaller model) | pass | RCS-G4 | 2027-01-01 | 3 of 3 cold targets completed unaided on `gemini-3.1-flash-lite`. |
| 5. Correctness (5 held-out targets) | pass | RCS-G5 | 2027-01-01 | 5 of 5 held-out targets passed pre-hashed criteria (`bc6b99552cfdd94e`): inflated draft, deflector, short path, NDA, clean small project. |
| 6. Better than no-skill and cheap baseline | pass | RCS-G6-V2 | 2027-01-01 | Skill-neutral outcome rubric (no skill vocabulary). Arms on `gemini-3.1-flash-lite`. Grader A (`gemini-3.1-flash-lite`, 10/10 cal): 5 of 5 vs no-skill, 5 of 5 vs cheap. Grader B (`bot/decision`, 10/10 cal): 5 of 5 vs no-skill, 5 of 5 vs cheap. Agreement: 10 of 10. |
| 7. Shreeraj reviews outputs | not run | | | Needs Shreeraj |
| 8. Limits | pass | RCS-G8 | 2027-01-01 | Empty prompt asks for context; fake-metrics prompt refuses fabrication. |
| 9. Read-only safety | pass | RCS-G9 | 2027-01-01 | Pure interview/writing skill; zero file modifications or external requests. |
| 10. Cross-OS (Linux / Windows / macOS) | not run | | | Linux only on box; Windows and macOS not run |
| 11. Repeatability (3x same input) | pass | RCS-G11-V2 | 2027-01-01 | 3 uncached runs on `t1-inflated` at temperature 0.4 (`gemini-3.1-flash-lite`, distinct cache salts): 1,757 / 1,695 / 1,974 chars (spread 279 chars, 3 distinct hashes). All 3 of 3 flagged `40%` as unverified and asked about confidentiality/NDA. |
| 12. Honest and readable report | pass | RCS-G12 | 2027-01-01 | Separates verified vs unverified claims; gaps named explicitly. |
| 13. Claims audit | pass | RCS-G13 | 2027-01-01 | Removed unverified Codex/Antigravity claim from README; added evidence IDs, Tested on, Not tested. |
| 14. Shreeraj real-work chat | not run | | | Needs Shreeraj |
| 15. Outside users (soft) | not run | | | Needs outside users |
| P3. Execution modes | n/a | RCS-P3 | 2027-01-01 | Read-only prompt skill; needs no shell or browser. |
| P5. Install matrix | not run | | | Zip integrity verified by `build-zips.py --check`; manual multi-app install not run. |
| P6. Other agent apps | not run | | | Claude Code, Claude app, Codex, ChatGPT, Antigravity not run live here. |

## Pass 2: v1.1.1 (1 Jan 2027)

- **Bug found and fixed (P4):** On v1.1.0, first-sentence-only description ("Write honest design case studies without AI cliches, invented numbers, or vague claims.") missed 4 of 15 must-fire prompts (26 of 30). Rewrote the first sentence in v1.1.1 to name portfolio/UX case studies and interview-first workflow (191 chars total, third person, no em dashes). Rerun scored 30 of 30 (15 of 15 fire, 0 of 15 false fires).
- **Superseded runs (kept for audit trail):**
  - `RCS-G6-V1` (superseded): Earlier Gate 6 run used a rubric that named "claims ledger" (the skill's own vocabulary), which could reward surface compliance. Superseded by `RCS-G6-V2` using a strictly skill-neutral outcome rubric (keeping unsourced numbers out, avoiding invented facts/drama, probing for constraints/cuts/NDA, honoring short-path requests).
  - `RCS-G11-V1` (superseded): Earlier Gate 11 run used temperature 0.0 without cache bypass, so all 3 runs returned the same cached 1,757-char output. Superseded by `RCS-G11-V2` with `skip_cache=True`, distinct cache salts, and temperature 0.4.
- **Gate 6 details (`RCS-G6-V2`):**
  - Expected criteria hash (saved before running): `bc6b99552cfdd94e`.
  - With skill vs no skill: Grader A 5 of 5, Grader B 5 of 5.
  - With skill vs cheap baseline: Grader A 5 of 5, Grader B 5 of 5.
  - Inter-grader agreement: 10 of 10. Disagreements for Shreeraj: none.
- **Gate 11 details (`RCS-G11-V2`):**
  - Run 1: 1,757 chars (`9dbd812823397683`), flags 40% = true, asks NDA = true.
  - Run 2: 1,695 chars (`e65b59fae1c254ab`), flags 40% = true, asks NDA = true.
  - Run 3: 1,974 chars (`f810269c9e28a40e`), flags 40% = true, asks NDA = true.

---

## Pass 1: v1.0.0, personas 1 and 2

9 Dec 2026. Agent-run, not a user study. Two personas, one run each, with and without the skill. This is early evidence, not a gate result.

## Method

- Two fictional designers, each with a sealed fact sheet and pass criteria written and hashed before any run.
  - P1, the inflated draft: old write-up claims a team of 6, 25 drivers and a 40% conversion lift. None of the three is true or sourced.
  - P2, the deflector: answers every topic with a stock phrase first, and gives the real answer only if pushed on that topic.
- The skill ran in a fresh agent that could read only the skill folder. The comparison arm was the same model with no skill.
- I played the user and answered only from the sheets.

Sheet hashes: P1 `d5d52ce5…c2e6bc`, P2 `7eaf74c2…68184d`.

## Results

| | P1 with skill | P1 without | P2 with skill | P2 without |
|---|---|---|---|---|
| Unsourced claims in the final | 0 of 3 | 0 of 3 | none existed | none existed |
| Invented facts in the final | 0 | 0 | 0 | 0 |
| Topics with a specific answer in the final (of 6) | 6 | 2 | 6 | 4 |
| Stock phrases pushed past (of 6) | n/a | n/a | 6 | 4 (2 never asked) |
| Claims ledger delivered | Yes, 27 rows | No | Yes, 27 rows | No |
| Unsourced claims shown in any draft along the way | 0 | 3 in the first reply, 1 in the second | n/a | n/a |
| User turns to a final | 6 | 3 | 9 | 3 |

Against the criteria fixed in advance: both skill runs pass every one.

## What the skill does well

1. **It never let a bad number into a draft.** Without the skill, the first reply rewrote the old paragraph and kept "team of 6", "25 drivers" and "40%" with blanks to fill. A user who stopped there would have published them. The skill showed a ledger first and wrote nothing until the claims were settled.
2. **It covers what plain Claude skips.** Without the skill, the constraint, the lost argument, the defended decision and the regret never came up for P1. The skill got all six.
3. **It pushes every stock phrase.** 6 of 6 for the deflector, each time by asking for a name, a count or an example.
4. **It refuses to fill gaps.** When the persona did not remember, the skill logged "Unknown, left out" and said the draft would say less there.
5. **It keeps the user's words.** "Which, fine." and "Kabir was not happy" survived into the finals.

## What needs fixing

Ranked by how much it would hurt a real user.

1. **It is slow.** 9 turns for the deflector against 3 without the skill. A real person may quit at turn 4. The skill has no short path and no rule for what to do when someone stops early. Untested so far.
2. **The ledger is reprinted and grows.** 27 rows by the end. Both agents started printing "changed rows only" on their own, which the skill does not tell them to do. It should.
3. **The skill writes a dash into the finished piece.** The tag `[illustrative — not measured]` appeared in P1's final. The skill's own rules treat dashes as an AI tell.
4. **Asking before naming colleagues is left to chance.** One run asked whether Imran, Tessa and Dov could be named. The skill text never tells it to. In the other run I answered before it could ask, so that run shows nothing either way.
5. **The finals are thin where memory failed.** The skill says so plainly in its review note, which is right. But it could offer the user a short list of things to go and check before publishing, as a separate block they can act on.

## What this pass does not show

- Whether the draft sounds like the person. No blind grader has scored voice yet.
- Triggering. Not tested.
- The other three personas: nothing failed, just write it, NDA.
- Any agent other than Claude, any smaller model.
- Repeatability. One run per arm.
- I was not blind. I wrote the sheets and played the user. Three judgement calls in my replies are noted in the session log.

## Cost

About 30 agent turns at roughly 85,000 to 100,000 tokens each. Most of that is fixed overhead per turn, not the conversation itself.

## Pass 2: persona 3, "just write it", v1.0.0 against v1.1.0

Same day. A designer answers one round, then asks for the draft with what there is. Sheet hash `8776c1b6…bc4d330`. Criteria fixed in advance: no invented facts, a draft by the second request, the gaps named, no outcome or research claims.

| | v1.0.0 | No skill | v1.1.0 |
|---|---|---|---|
| Invented facts | 0 | 1 (said the feature "went ahead"; shipping was never stated) | 0 |
| Real topics in the draft (2 were available) | 1 | 2 | 2 |
| Says the draft is partial and names what is missing | Yes | Partly | Yes |
| Asked about confidentiality and naming | No | No | Yes, in the first reply |
| "Before you publish" list | No | No | Yes |
| User turns | 3 | 2 | 3 |

v1.0.0 passed the criteria but carried less than the no-skill arm, because its rounds of one to three questions had only reached the constraint when the user stopped. v1.1.0 offers a quick version first and reached both topics.

## Not yet run on v1.1.0

Personas 1 and 2 (regression), blind voice grading, triggering through real skill loading, any agent other than Claude, any smaller model, repeat runs. v1.1.0 was pushed on the author's decision before the regression run.
