# Skill release checklist

One page. Each line points to the full rule in `SKILL-TESTING.md` (standard version: 0.6 draft). Mark pass, fail or n/a with a reason. Evidence goes in the skill's `TESTLOG.md`.

Skill: ________  Version: ________  Run size: Quick / Fix / Full  Date: ________

## Before any code
- [ ] 0. User, job, closest existing skill, cheap baseline and riskiest assumption written down

## Every change (Quick)
- [ ] 1. Package is valid and complete; nothing private in it
- [ ] P1. `skills-ref validate` passes; body under 500 lines and about 5,000 tokens
- [ ] P2. No agent-specific tool or feature named in `SKILL.md`
- [ ] Script and pipeline tests pass

## Every fix (Fix)
- [ ] A failing test reproduced the bug before the fix
- [ ] 5. Planted 9 of 10 found, clean targets 0 hard findings, no lookalike flagged hard
- [ ] 11. Same input three times gives the same findings
- [ ] 4. One cold run completes unaided

## Every release (Full)
- [ ] Graders calibrated at 9 of 10; second grader from another model family
- [ ] 2. `SKILL.md` reviewed as a prompt; ablation and transcript read done
- [ ] 3. Triggering: 27 of 30 fire, 3 of 30 or fewer false fires
- [ ] P4. Triggering still passes on the first sentence alone
- [ ] 4. Cold run on three targets, repeated on smaller models
- [ ] 5. Five held-out real targets; at least 4 of 5 hard findings survive triage
- [ ] 6. Beats no-skill on 4 of 5 tasks; beats or matches the cheap baseline
- [ ] 7. Shreeraj reviewed every output; every note fixed or answered
- [ ] 8. Every limits row run; no unearned clean result
- [ ] 9. Read-only, no submissions, nothing leaves the machine; permissions statement matches the logs
- [ ] 10. Windows, Linux, macOS; a path with spaces
- [ ] 12. Report answers the five questions; confidence matches evidence
- [ ] P3. Full, shell-only and read-only modes each tested
- [ ] P5. Install steps followed word for word on each agent
- [ ] P6. Live on Claude Code, Claude app, Codex, ChatGPT, Antigravity
- [ ] P7. Scripts carry nothing agent-specific
- [ ] 13. Every README claim has an evidence ID; "Tested on" and "Not tested" present
- [ ] 14. Shreeraj used it on real work in a new chat
- [ ] 15. Outside users (soft)

## If the skill shows or judges anything visual
- [ ] D1. Real captures: production build, 1440 and 390, reduced motion, three engines
- [ ] D2. Measured floor: contrast, targets, 320 and 200%, type and spacing on scale
- [ ] D3. Keyboard walk and screen reader walk
- [ ] D4. Motion: purpose, checklist, reduced-motion tiers, frame by frame
- [ ] D5. Blind jury 6.5 or higher, nothing under 6, the idea read back correctly
- [ ] D6. No top-priority slop; removal test; licences
- [ ] D7. Generators only: worst of ten passes; ten are told apart; 8 of 10 beat no-skill
- [ ] D8. Judges only: quiet on 5 good sites; every hard finding measured and cited
- [ ] D9. Shreeraj's eye on worst and best; taste journal updated

## Ship
- [ ] Every hard gate passed; no soft gate waived twice
- [ ] Shreeraj has reviewed the diff, the gate table and the known limits
- [ ] Pushed to `main`, roadmap updated, next step stated
