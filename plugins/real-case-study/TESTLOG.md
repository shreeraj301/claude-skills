# real-case-study test log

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
