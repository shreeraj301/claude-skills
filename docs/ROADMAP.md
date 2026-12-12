# Roadmap

Updated 12 Dec 2026.

## Now

- [x] Testing standard and checklist live on `main`
- [x] Gate checker (`tools/gatecheck.py`) and the standard's own test skills (`standard-tests/`) pushed. Two of three bad skills caught; triggering not caught, see `standard-tests/RESULTS.md`
- [ ] Gate 3 proven with real skill loading
- [ ] Read `feat/multi-platform-packaging` and taste-lock's `CROSS-TOOL-SETUP.md` before any portability work

## In progress: the five public skills, one at a time

- [x] real-case-study v1.1.0 pushed: quick version, stopping rule, confidentiality question, shorter ledger, dash-free tags, "before you publish" list. Results in `plugins/real-case-study/TESTLOG.md`
- [ ] real-case-study (persona sheets now in `plugins/real-case-study/tests/`): rerun personas 1 and 2 on v1.1.0, blind voice grading, real triggering test, runs on Codex and Antigravity, confirm or remove the README's "Tested on" line
- [ ] agent-legible: first pass logged in `plugins/agent-legible/TESTLOG.md` (static checker 8 of 10 planted, no false alarms on 13; runner and report work). Four open issues, no fixes made yet. Still needs agent runs and real sites
- [ ] drift-guard
- [ ] state-sheet
- [ ] taste-lock

## Next: the four skills in refinement

Pushed to `main` on 12 Dec 2026 at Shreeraj's request after one real test each (receipts 1.0.1, handoff-set 1.0.1, squeeze 1.1.1, wayfind 1.1.1). Each still needs the full standard, in this order.

- [ ] receipts
- [ ] handoff-set
- [ ] squeeze
- [ ] wayfind

## Then

- [ ] Two pilot skills from the 15 visual briefs
- [ ] Before first launch: findability and time to first output, a public scorecard per skill, a monthly upkeep run

## Open questions

- The zip check (`python scripts/build-zips.py --check`) compares bytes, and zip bytes differ between Python versions. The workflow builds on Python 3.12, so the check reports "stale" on any other version even when the contents match. The published zips were verified to match the source. Fix: compare contents, or pin the Python version.
