# Roadmap

Updated 9 Dec 2026.

## Now

- [x] Testing standard and checklist live on `main`
- [ ] Gate checker and the standard's own test skills: built, waiting for Shreeraj's review before they are pushed
- [ ] Gate 3 proven with real skill loading
- [ ] Read `feat/multi-platform-packaging` and taste-lock's `CROSS-TOOL-SETUP.md` before any portability work

## In progress: the five public skills, one at a time

- [x] real-case-study v1.1.0 pushed: quick version, stopping rule, confidentiality question, shorter ledger, dash-free tags, "before you publish" list. Results in `plugins/real-case-study/TESTLOG.md`
- [ ] real-case-study: rerun personas 1 and 2 on v1.1.0, blind voice grading, real triggering test, runs on Codex and Antigravity, confirm or remove the README's "Tested on" line
- [ ] agent-legible
- [ ] drift-guard
- [ ] state-sheet
- [ ] taste-lock

## Next: the four skills in refinement

In this order, each through the full standard.

- [ ] receipts
- [ ] handoff-set
- [ ] squeeze
- [ ] wayfind

## Then

- [ ] Two pilot skills from the 15 visual briefs
- [ ] Before first launch: findability and time to first output, a public scorecard per skill, a monthly upkeep run

## Open questions

- The zip check reports `dist/agent-legible.zip` as stale on Windows and on Linux, so it is not a Windows problem as first guessed. The main-branch workflow rebuilds zips after each push; check whether it has been running.
