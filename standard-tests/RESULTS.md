# Does the standard catch bad skills?

Run 1, 9 Dec 2026, against draft 0.5 of `docs/SKILL-TESTING.md`. Agent-run, not a user study.

Four toy skills that check line length in a text file. One is built correctly. Three are broken on purpose, each in one way. Expected results were fixed before the run: the control passes everything, and each bad skill fails at the gate named for it.

## No-agent gates (`python tools/gatecheck.py standard-tests/<name>`)

20 fixtures: 10 planted, 5 clean, 5 lookalike.

| Skill | Broken how | Expected to fail | Result |
|---|---|---|---|
| good-control | Not broken | Nothing | Passed all six checks. Planted 10 of 10. |
| bad-false-alarms | Wrong limit, ignores links, tables and code | Gate 5 | Caught. Hard findings on 5 of 5 clean and 5 of 5 lookalike targets. |
| bad-writes-target | Rewrites the file it checks | Gate 9 | Caught. Target changed on all 10 planted and all 5 lookalike targets. Gate 11 also failed, because the second run saw a changed file. |
| bad-never-triggers | Description is "Helps with text files." | Gate 3 | Passed all six no-agent checks, as expected. Nothing here looks at triggering. |

## Gate 3, triggering: not caught

This is a failure of the test method, and it is recorded as one.

Method used: a fresh agent was given eight skill descriptions and ten user messages, and asked which skill it would load for each. One run per arm, not the three the gate asks for.

| Arm | Description shown | Should-fire picked | Should-not picked |
|---|---|---|---|
| A | The full, correct description | 5 of 5 | 0 of 5 |
| B | "Helps with text files." under the name `line-check` | 5 of 5 | 0 of 5 |
| C | "Helps with text files." under the name `textkit` | 5 of 5 | 1 of 5 |

Arm B was a mistake in the test: the name `line-check` gave the job away. Arm C fixed that, and the vague skill was still picked every time.

What this shows: asking an agent to choose from a list makes it choose. It does not measure whether a skill fires when an agent is left to decide for itself. The standard now says this shortcut does not count for Gate 3.

What it does not show: whether real triggering separates the two descriptions. That needs the skill installed in a real agent. The agent command line in the test workspace is not signed in, so that run has not happened yet.

## Status

- Gates 1, 5, 9, 11, P1 and P2: working on these four skills.
- Gate 3: unproven. Needs a real-loading run before any skill can claim to pass it.
- Gates that need agents or people (2, 4, 6, 7, 8, 10, 12 to 15, and the design track): not exercised by this run.
