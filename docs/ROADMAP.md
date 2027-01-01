# Roadmap

Updated 1 Jan 2027.

## Now

- [x] Testing standard and checklist live on `main`
- [x] Gate checker (`tools/gatecheck.py`) and the standard's own test skills (`standard-tests/`) pushed
- [x] Fixed `scripts/build-zips.py --check` to compare uncompressed zip contents instead of raw bytes
- [x] Unified quick-tier runner (`scripts/test-skills.py`) and GitHub Actions CI (`.github/workflows/test-skills.yml`) staged
- [x] Full Linux automated testing pass completed on all 9 skills (Gates 0-6, 8, 9, 11 uncached, 12, 13; browser suites on Google Chrome; two-model-family blind grading with disagreements preserved for Shreeraj)
- [ ] Shreeraj review of Gate 6 disagreements and outputs (Gate 7) plus one real-work chat per skill (Gate 14)
- [ ] Gate 3 proven with real CLI skill loading and live multi-agent runs on Claude Code, Claude app, Codex, ChatGPT, and Antigravity (P6)
- [ ] Windows and macOS verification (Gate 10) and Firefox/WebKit/real-phone checks on browser skills

## Skill status (all 9 skills)

- [x] `real-case-study` v1.1.1: P4 first-sentence trigger bug fixed (26/30 -> 30/30); skill-neutral Gate 6 10/10 agree; uncached Gate 11 3/3 pass. Needs Gates 7, 10, 14, P6.
- [x] `receipts` v1.0.1: 14/14 unit + 10/10 planted, 0 FP; G3/P4 30/30; Gate 6 7/10 agree (3 disagreements for Shreeraj). Needs Gates 7, 10, 14, P6.
- [x] `handoff-set` v1.0.1: browser eval 148 self-assertions, 6 drift snags, 0 writes; G3/P4 29/30; Gate 6 6/10 agree (4 disagreements). Needs Gates 7, 10, 14, P6.
- [x] `squeeze` v1.1.1: browser eval 7/7 fixtures (5->0 hard ranges); Design Track Chromium 1440 & 390 clean (1 small range-slider target noted); G3/P4 30/30; Gate 6 7/10 agree (3 disagreements). Needs Gates 7, 10, 14, P6.
- [x] `wayfind` v1.1.1: unit + browser eval 5/5 variants at 1440 & 390 including bfcache; G3/P4 30/30; Gate 6 7/10 agree (3 disagreements). Needs Gates 7, 10, 14, P6.
- [x] `agent-legible` v1.0.2: fixed Gate 1 missing `scripts/probe_step.mjs` reference in `SKILL.md` with contract test; static suite 8/10 planted, 0 FP; G3/P4 30/30; Gate 6 6/10 agree (4 disagreements). Needs Gates 7, 10, 14, P6.
- [x] `drift-guard` v1.0.1: `drift_scan.py` 5/5 planted, 0 clean FP; G3/P4 30/30; Gate 6 9/10 agree (1 disagreement). Needs Gates 7, 10, 14, P6.
- [x] `state-sheet` v1.0.1: G3/P4 30/30; Gate 6 9/10 agree (1 disagreement); uncached Gate 11 3/3 pass. Needs Figma MCP check, Gates 7, 10, 14, P6.
- [x] `taste-lock` v1.1.0: `check_taste.py` caught direct and disguised killed patterns, 0 clean FP; G3/P4 30/30; Gate 6 7/10 agree (3 disagreements). Needs live PostToolUse hook check, Gates 7, 10, 14, P6.

## Then

- [ ] Outside-user trials (Gate 15, soft)
- [ ] Monthly upkeep run and public scorecard per skill
