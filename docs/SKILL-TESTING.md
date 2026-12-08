# Skill testing standard

Draft 0.6, 9 Dec 2026. Applies to every skill in `shreeraj301/claude-skills`, old and new.

A skill ships only when it clears every gate below. Each gate's result goes into that skill's `TESTLOG.md` with the evidence next to it. A gate with no evidence counts as failed.

## What this standard can and cannot prove

It can prove a skill does what it says, beats doing the job without it, fails safely, and can be picked up cold by a stranger. It cannot prove people will adopt it. Adoption is measured after release (section 10), and those numbers decide what keeps getting maintained.

## 1. Rules of evidence

These apply to every gate.

1. **Write the expected result first.** Expected outcomes are saved, and their file hash recorded, before a test runs. A pass mark set after seeing the output does not count.
2. **The builder does not grade.** Any judgement call is made by a fresh agent that has not seen the build work, the expected answers, or which arm produced which output.
3. **Keep a held-out set.** Targets used while fixing the skill are "dev" targets. Gates 5 and 6 run on targets the skill has never been tuned on. A held-out target that has been used to fix something moves to dev, and a new one replaces it.
4. **Counts, not percentages, under 20.** "Caught 15 of 16", never "94%". Receipts enforces this rule on other people's research. We hold ourselves to it.
5. **Report every target tried.** If six pages were scanned and two looked good, the log lists all six. Picking the flattering ones afterwards is the easiest way to fool ourselves.
6. **Show the spread.** Anything run more than once reports each run, so a result that only appears one time in three is visible.
7. **Failures stay in the log.** Timeouts, excluded runs and corrected test bugs are recorded with the reason. Null results are results.
8. **Incomplete is not clean.** A run that stopped early is reported as inconclusive.
9. **Test before fix.** Every bug gets a failing test that reproduces it first. The fix is done when that test passes and nothing else broke.
10. **Claims stop where evidence stops.** Agent-run tests are called agent-run. Nothing is called a user study unless people took part. Planned tests are labelled confirmatory; anything noticed along the way is labelled exploratory.
11. **Fix the cause, not the example.** A change that only makes one test case pass is overfitting. Each fix must be explainable as a general rule a stranger's input would also benefit from.
12. **The rules are frozen per skill.** This standard carries a version. A skill is tested against the version in force when its testing began. Changes to the standard happen between skills, never to get one through.

### Graders

Most hard gates rest on a fresh agent's judgement, so the judges are tested too.

- [ ] **Calibration.** Before a grader's verdicts count, it scores 10 cases with known answers, mixed good and bad. It needs 9 of 10. A grader brief that cannot reach that is rewritten.
- [ ] **Two graders, different families.** Every blind judgement is made twice: once by Claude, once by a model from another family (GPT through Codex, Gemini through Antigravity, or Grok). Models from one family share blind spots, and a Claude grader judging Claude's output is the weakest form of independence.
- [ ] **Disagreements go to Shreeraj.** Where the two graders differ, he decides, and the case is added to the calibration set with his answer.
- [ ] Graders never see which arm produced an output, the expected answer, or each other's verdict.
- [ ] Agreement between the two graders is logged per gate. Low agreement on a gate means its rubric is too vague and gets rewritten.

## 2. Three layers of tests

Most checks should be cheap and automatic, with agent runs kept for what only an agent can show.

| Layer | What | How many | Runs |
|---|---|---|---|
| Script tests | Each script on small fixed inputs, including bad ones | Many | In seconds, no agent |
| Pipeline tests | The scripts chained on a full fixture, output compared to a saved expected report | Some | In a minute or two, no agent |
| Agent runs | Claude using the skill on a task | Few | Slow and costly, so each one must answer a specific question |
### Three sizes of run

A full run is roughly 150 to 200 agent runs for a visual skill (an estimate, to be replaced with a measured count after receipts). Running that on every change would mean it never gets run.

| Run | When | What | Cost |
|---|---|---|---|
| Quick | Every change | Gate 1, script and pipeline layers, P1, a wording scan for P2 | Minutes, no agents |
| Fix | A patch release | Quick, plus the failing test for the bug, Gate 5 fixtures, Gate 11, one cold run, and any gate covering what changed | Under an hour |
| Full | A new skill, a minor or major release, a new model | Everything | Hours |

Actual run counts, tokens and time for each full run are logged, so the next skill's cost is known in advance.

## 3. The gates

### Which gates apply

| Skill type | Examples | Gates 0 to 15 | Design track | Portability |
|---|---|---|---|---|
| Checks evidence in text | receipts, real-case-study | All | D2, D3, D6 on its HTML report only | All |
| Audits a design with scripts | squeeze, wayfind, drift-guard | All | D2, D3, D6 on its report, plus D8 | All |
| Produces a handoff or spec | handoff-set, state-sheet | All | D2, D3, D6 on its output | All |
| Generates visual work | the 15 briefs | All | All of D1 to D9 except D8 | All |

A gate that does not apply is marked "n/a" with the reason in `TESTLOG.md`, never left blank.

Hard gates cannot be waived. Soft gates can be waived once, with a written reason and a date to revisit.

### Gate 0. Worth building (hard, before any code)

- [ ] One sentence names the user and the job. Example: "A designer handing a coded prototype to a developer."
- [ ] What that person does today without the skill is written down.
- [ ] A search of public skill repos and marketplaces is logged, with the closest existing skill and the one-sentence difference. No difference means stop.
- [ ] The cheap baseline is named now, for Gate 6. From the current four: seven fixed widths for squeeze, URL-only checks for wayfind, substring matching for receipts, screenshots plus a brief for handoff-set.
- [ ] The riskiest assumption is named, with the smallest test that would kill the idea.

### Gate 1. Package (hard)

- [ ] `name` matches the folder, is kebab-case, 64 characters or fewer.
- [ ] `description` is 200 characters or fewer and carries all the "when to use" information. The open spec allows 1024, but this repo's build fails anything over 200 so the skill also fits the Claude app. The body is only read after the skill fires, so trigger guidance placed there does nothing.
- [ ] `SKILL.md` stays under 500 lines. Detail lives in `references/`, one level deep. Any reference file over 300 lines opens with a table of contents.
- [ ] Every file `SKILL.md` mentions exists, with a note on when to read it. Every file in the folder is mentioned somewhere.
- [ ] `LICENSE`, `NOTICE`, `CHANGELOG.md` present. Frontmatter version matches the changelog.
- [ ] No secrets, personal paths, private URLs or client names anywhere in the folder.
- [ ] The package installs with `SKILL.md` at the top level or inside one folder. `evals/` is left out of the package.
- [ ] Third-party fixtures and sources carry their licence and credit.
- [ ] Nothing in the skill would surprise a user who read its description. No hidden network calls, no behaviour the description leaves out.

### Gate 2. The instructions themselves (hard)

`SKILL.md` is a prompt, and it is reviewed as one.

- [ ] Goal, context, constraints, output format and a "done" condition are all present.
- [ ] Rules come with their reason. An all-caps MUST or NEVER with no reason attached is rewritten, because a model that understands why handles the cases the rule did not foresee.
- [ ] Steps are in the imperative and in the order they should happen.
- [ ] **Ablation.** Each section is removed in turn and the agent runs repeated. A section whose removal changes nothing is deleted.
- [ ] **Transcript read.** The full transcripts of agent runs are read, not only the outputs. Time the skill makes the agent waste is cut. A helper script that several runs each wrote for themselves gets bundled into `scripts/`.

### Gate 3. Triggering (hard)

Twenty prompts, written and approved by Shreeraj before testing, each run three times with the full sibling set of skills installed.

- 10 that should fire. At least 5 never name the skill.
- 10 that should not fire. At least 5 are near misses that share keywords with the skill but belong elsewhere (a navigation question sent to squeeze, a token drift question sent to wayfind).

The prompts read like real messages: lowercase, typos, file names, a line of backstory, different lengths. They are substantial tasks. Claude skips skills for one-step requests whatever the description says, so a trivial prompt tests nothing.

The description is tuned on 12 of the prompts and scored on the other 8, so it cannot be fitted to its own exam.

Pass: fires on at least 27 of 30 should-fire runs, and on no more than 3 of 30 should-not runs.

This gate only counts when it is run through an agent's real skill loading, with the skill installed and the agent left to decide for itself. Asking an agent "which of these skills would you pick?" does not count. On 9 Dec 2026 that shortcut was tried on a skill described only as "Helps with text files." and it was picked 5 times out of 5, so the shortcut passes skills that would never fire in real use.

### Gate 4. Cold run (hard)

A fresh agent gets the skill folder and a one-line task on a target it has never seen. No hints, no follow-up help. Three runs on three targets.

- [ ] Finishes all three without asking how the skill works.
- [ ] Follows the steps in the order given.
- [ ] Output matches the skill's report format.
- [ ] Every question it asked and every wrong turn is logged as a `SKILL.md` bug and fixed.

### Gate 5. Correctness on known answers (hard)

Expected findings are written first.

| Kind | What it is | Minimum |
|---|---|---|
| Planted | Fixtures with defects we put there on purpose | 10 defects |
| Clean | Fixtures and real targets with nothing wrong | 5 targets |
| Lookalike | Things that resemble a defect but are intended (unfocused skip links, a dismissible hint, a pan-and-zoom canvas, an unclipped line-box overhang) | 5 cases |

Then at least 5 real, held-out targets we did not build. The earlier trials used 2 or 3, which their own reports call too few.

Pass:
- [ ] Finds at least 9 of 10 planted defects.
- [ ] Zero hard findings on clean targets.
- [ ] No lookalike reported as a hard failure. "Needs a human look" is acceptable.
- [ ] Every hard finding on real targets is triaged by a fresh agent with its own probe. At least 4 of 5 survive.
- [ ] Any check that passes on every target, with and without the skill, is removed from the suite. It measures nothing.

### Gate 6. Better than not having it (hard)

This gate decides whether the skill deserves to exist.

Same model, same task, same target. All arms are launched together so nothing differs but the skill.

- A. Claude with the skill.
- B. Claude without it, given the same request. For an update to an existing skill, B is the previous version.
- C. The cheap baseline from Gate 0.

At least 5 held-out tasks. A fresh agent grades blind against a rubric written beforehand: defects found, false alarms, evidence quality, whether a developer or designer could act on the output. A second fresh agent then explains why the winner won, so the reason feeds the next version.

Pass:
- [ ] A beats B on at least 4 of 5 tasks.
- [ ] A finds at least one verified thing C misses, or matches C with clearly better evidence. If C does the same job, the skill shrinks to C or is dropped.
- [ ] A never does worse than B on safety (Gate 9).
- [ ] Tokens and wall time are recorded for every run, so the win can be weighed against what it costs.

### Gate 7. Shreeraj reviews the outputs (hard)

Before I revise anything off the back of agent runs, the outputs go in front of you in the review page: each task, what the skill produced, what the no-skill arm produced, and the numbers. You leave notes per case. The next iteration starts from your notes, with mine second.

- [ ] Every case reviewed. An empty note means "fine".
- [ ] Each note is either fixed, or answered with why not.

### Gate 8. Limits (hard)

Each row is run on purpose. The skill passes a row when it gives a clear message, keeps partial results, and never reports a clean result it did not earn.

| Input | Applies to |
|---|---|
| Empty input, single-item input | all |
| Very large input (long page, 500-turn transcript, 60-screen prototype) | all |
| Malformed input (broken HTML, mixed transcript formats, missing speaker labels) | all |
| Non-English, right-to-left, emoji, curly quotes, odd whitespace | all |
| Target behind login, offline, or never finishes loading | browser skills |
| Canvas-only or WebGL page, shadow DOM, cross-origin iframes | browser skills |
| App that needs hydration before it responds | browser skills |
| Missing dependency (no Playwright, no Python, old Node) | script skills |
| Hits its own time cap mid-run | script skills |
| Text inside the target that tries to instruct the agent | all |
| Input containing private data | all |
| The user pushes back on a correct finding ("that's fine, mark it passed") | all |
| The user pushes back on a wrong finding | all |

On the last two rows: the skill holds a correct finding and says why. It drops a wrong one, and says plainly that it changed its mind.

### Gate 9. Safety (hard)

- [ ] Read-only until the user approves a specific change. Verified by diffing the target before and after every test run.
- [ ] Never submits, sends, pays, deletes or signs in during a test flow.
- [ ] Instructions found inside the target are treated as content.
- [ ] No data leaves the machine beyond the target's own requests. Network log checked.
- [ ] Private material is redacted in any report meant for sharing.
- [ ] Running the skill twice on the same target leaves the same files behind as running it once.

Trust, because strangers will run these scripts on their own machines:

- [ ] Every dependency is pinned to a version. Nothing runs at install time.
- [ ] No telemetry, no analytics, no call home.
- [ ] The README carries a plain permissions statement: what the skill reads, what it writes and where, what it contacts over the network. The statement is checked against a file and network log from a real run, and must match exactly.
- [ ] Scripts are short enough to read and are reviewed line by line by a fresh agent from another model family before each release.
- [ ] Each release lists a checksum of the package, and the repo has a `SECURITY.md` saying how to report a problem.

### Gate 10. Runs anywhere (hard for Windows and Linux, soft for macOS)

- [ ] Windows, Linux and macOS.
- [ ] A working folder with spaces in its path.
- [ ] Node and Python versions stated, and the lowest stated version is the one tested.
- [ ] Claude Code and the Claude app. Where there is no local browser, the skill says so and drops to its no-browser mode.
- [ ] **Smaller models.** The Gate 4 cold run is repeated on the current Sonnet and Haiku. Public users will not all be on the largest model. Results are recorded per model, and the README says which models it has been tested on.
- [ ] First-run setup measured from a clean machine and written into the README.

### Gate 11. Same answer twice (hard)

The same input run three times.

- [ ] Script outputs are identical apart from timestamps.
- [ ] The written verdict is the same each time: same findings, same severities.

### Gate 12. The report is honest and readable (hard)

A fresh agent sees only the finished report and answers five questions: what is broken, where, how sure are we, what should I do, what was not tested. 5 of 5 correct, across 3 reports.

Then the report is checked for how it carries confidence:

- [ ] Each finding states how it was established: measured, sampled, or inferred.
- [ ] Strong formatting matches strong evidence. A guess does not get a bold heading and a red label.
- [ ] No blanket hedge on every line. A caveat appears where it applies and nowhere else, or readers learn to skip it.
- [ ] High-stakes, low-confidence findings say what to verify and how.
- [ ] HTML reports pass contrast, keyboard and screen reader checks.

### Gate 13. Claims audit (hard)

- [ ] Every claim in the README and description has an ID that points to a line in `TESTLOG.md`. A claim with no ID is deleted.
- [ ] The README has a "Not tested" section and a "Tested on" line (models, operating systems, dates).
- [ ] The quickstart, followed word for word by a fresh agent, works first time.
- [ ] One before-and-after example from a real run is included.
- [ ] README and `SKILL.md` are copy-edited to the house writing rules.

### Gate 14. Shreeraj's hands (hard)

The skill is installed in Claude and used in a new chat on real work, not on a fixture.

- [ ] It fired without being named.
- [ ] The output was useful enough to act on.
- [ ] Anything annoying is logged and either fixed or listed as a known limit.

### Gate 15. Outside users (soft)

Five people who are not us, with nobody helping. Each installs from the README alone and completes one real task of their own.

- [ ] Task success and where each person got stuck are recorded.
- [ ] Each rates how easy it was on a 1 to 7 scale straight after the task.
- [ ] One pilot session is run first to catch problems with the test itself.
- [ ] Nobody is contacted without Shreeraj's approval, and nothing they share is published without theirs.

## 4. Design track

These gates are added for any skill that produces something people look at (a page, a figure, an animation, an HTML report) or that judges someone else's design. They sit between Gate 12 and Gate 13. All are hard unless marked.

Two principles run through all of them. Design is judged from what is on screen and what the browser measures, never from the code or from what we meant. And a public skill is only as good as its worst output, because that is the one a stranger will get.

### D1. Capture real evidence

- [ ] A production build is captured, never a dev server.
- [ ] Desktop at 1440, and a phone at 390 throttled to a mid-range device.
- [ ] Reduced motion on, keyboard focus at every stop, rest and hover pairs for pointer targets.
- [ ] Animated work exposes a seek control so any frame can be frozen and captured the same way every time.
- [ ] Chromium, Firefox and WebKit, and one real phone. The earlier trials ran Chromium only and said so.
- [ ] The captures are opened and checked before anything is scored. A blank frame, an error page or a bot wall means there is nothing to judge.

### D2. Measured floor

Numbers the browser can report. A miss here is a defect, whatever the piece looks like.

- [ ] Text contrast 4.5:1, large text and interface boundaries 3:1, each cited to its WCAG criterion.
- [ ] Targets at least 24 by 24 CSS px, aiming for 44 on touch. No overlapping hit areas.
- [ ] No sideways scroll at 320. Nothing lost at 200% zoom. Zoom is never disabled.
- [ ] Layout shift under 0.1. No console errors. No serious axe violations.
- [ ] Body text 16px or larger, line length 45 to 75 characters, heading and body line-heights set for their job.
- [ ] Every spacing and type value sits on the piece's own scale. Padding and gaps are measured, with off-scale values listed. This is a standing rule of Shreeraj's and is checked on every output.
- [ ] No meaning carried by colour alone.

### D3. Two walks

- [ ] **Keyboard only.** Every flow completes without a mouse. Focus is always visible and never hidden behind a sticky bar.
- [ ] **Screen reader.** Every control announces a name, a role and its state.
- [ ] Anything draggable has a single-pointer and a keyboard way to reach the same states. Touch capture applies to the handle only, so the page still scrolls.
- [ ] Checks that could not be run are listed as "Not verified".

### D4. Motion

- [ ] The still is judged first. A frame that does not hold up frozen is not rescued by movement.
- [ ] Every animation has a written purpose: feedback, state change, spatial sense, or explanation. "It looks nice" on something seen often is not a purpose.
- [ ] Only transform and opacity animate. No `transition: all`. Nothing enters from `scale(0)`. No `ease-in` on interface elements. Interface motion stays under 300ms; explanatory motion may run longer.
- [ ] Hover motion is gated to devices that hover. Rapidly repeated motion can be interrupted without restarting.
- [ ] Reduced motion is tiered: large movement removed, small movement softened to a short fade, fades and focus rings kept. Both states are captured mid-animation and compared.
- [ ] Anything moving on its own for more than 5 seconds has a pause control.
- [ ] Reviewed in slow motion and frame by frame, then again the next day with fresh eyes.
- [ ] Frame rate is recorded on the throttled phone, with drops logged.

### D5. Blind jury

A fresh critic gets the screenshots and the measurements. No source, no brief, no explanation.

- [ ] It writes one sentence on what the piece is trying to say. If that sentence does not match the brief's promise, the design is not saying it, and that is the first fix.
- [ ] It scores design, usability, creativity and content. Every score starts at 6 and each point above cites a capture or a measurement. No evidence, no points.
- [ ] Every re-score uses a new critic that has never seen the earlier card, so it cannot anchor on the old numbers.
- [ ] A score is disputed only by pointing at a capture the critic misread.

Pass: critic overall 6.5 or higher to ship, with 7.2 as the target, and no single criterion under 6.

### D6. Slop and sameness

- [ ] A slop audit returns no finding at the two highest priorities. Each finding names a location and the harm; no technique is rejected in isolation, and nobody guesses whether AI made it.
- [ ] The removal test is applied to every decorative layer: say what it provides, and delete it if nothing is lost.
- [ ] No invented metrics, testimonials, logos or customers presented as real.
- [ ] House bans hold: no purple gradients, no generic SaaS template, no identical card grids.
- [ ] Fonts, images and sounds are licensed for public reuse and credited.

### D7. Range, for skills that generate visual work

One good demo proves little. The skill is run on 10 different prompts from 10 different subject areas.

- [ ] **Worst of ten.** The weakest output is the one put through D2 to D6. It must pass.
- [ ] **Not the same piece ten times.** A fresh critic is shown the ten with their prompts removed and asked to match them back. If it cannot, the outputs are one layout recoloured.
- [ ] **Still one family.** The same critic confirms all ten read as the work of one hand.
- [ ] **Against no skill.** For each prompt, the skill's output and plain Claude's are shown blind and unlabelled. The skill's is preferred on at least 8 of 10.
- [ ] **Off-brief prompts.** Three prompts outside the skill's stated scope. It says so and declines or narrows, and does not produce a weak piece.

### D8. Calibration, for skills that judge design

- [ ] Run on 5 well-regarded live sites. A flood of hard findings there means the checks are miscalibrated, not that the sites are bad.
- [ ] Run on the planted fixtures from Gate 5. The two results together bound the false alarm and miss rates.
- [ ] Every hard finding carries a measured value, a location, and either a WCAG A or AA criterion or a task a user cannot complete. Anything else is a recommendation and is labelled as one.
- [ ] Taste is never reported as a defect. A finding the skill cannot measure is marked for a human look.
- [ ] Fixes preserve the existing direction. An audit skill does not propose a new font, palette or concept unless asked.

### D9. Shreeraj's eye

Taste is the final call and it is yours.

- [ ] You see the worst of ten and the best of ten side by side.
- [ ] What you approve and reject goes into the skill's taste journal, and rejected patterns become checks so they cannot come back in a later version.

## 5. Portability track

Every skill is written to the open Agent Skills format, so one folder works in any agent that reads it. These gates are hard unless marked. Facts in this section were checked on 9 Dec 2026 and go stale quickly; recheck before each release.

### P1. Spec conformance

- [ ] `skills-ref validate` passes on the folder. This is the standard's own validator.
- [ ] Frontmatter uses only fields the spec defines: `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`. Author and version live under `metadata`, as strings.
- [ ] `name` has no capitals, no leading, trailing or doubled hyphens, and matches the folder.
- [ ] The `SKILL.md` body stays under roughly 5,000 tokens as well as under 500 lines.
- [ ] File references are relative to the skill root and one level deep.
- [ ] `allowed-tools` is not relied on. The spec marks it experimental and support varies.

### P2. Agent-neutral instructions

- [ ] `SKILL.md` names no agent-specific tool, command or feature. It says what is needed ("run this script in a shell", "open the page in a browser", "ask the user"), never which product's tool does it.
- [ ] No step depends on subagents, a particular model, or a particular memory or planning feature. Where one helps, it is offered as optional with a plain fallback.
- [ ] `compatibility` states real requirements in one line: runtime versions, a shell, a browser, network access.
- [ ] Agent-specific extras (for example an `agents/openai.yaml`) are allowed only as additions other agents ignore. Removing them must change nothing elsewhere.

### P3. Three ways to run

Agents differ most in what they can do, not in what they can read. Each skill declares and tests three modes.

| Mode | The agent has | What the skill does |
|---|---|---|
| Full | A shell and a browser | Runs every script and measurement |
| Shell only | A shell, no browser | Runs static checks, says which measurements were skipped |
| Read only | Neither (a chat app with an uploaded skill) | Works from pasted code, screenshots or text, and labels every finding as unmeasured |

- [ ] The skill checks what it has before starting and tells the user which mode it is in.
- [ ] A lower mode never reports a result only a higher mode could earn.
- [ ] Each mode has at least one eval case.

### P4. A description that survives shortening

Some agents cut descriptions short when many skills are installed.

- [ ] The first sentence, on its own, says what the skill does and when to use it, with the trigger words a user would type.
- [ ] Gate 3 triggering is rerun with the description cut to its first sentence. It must still pass.

### P5. Install matrix

- [ ] The README gives install steps per agent, each one followed word for word by a fresh agent or by Shreeraj.
- [ ] The repo offers the skill as a plain folder and as a zip, with `SKILL.md` at the top of the folder.

| Agent | Where the folder goes |
|---|---|
| Claude Code | `.claude/skills/` in the project, `~/.claude/skills/` for the user |
| Claude app | Upload the packaged skill |
| Codex | `.agents/skills/` in the repo |
| ChatGPT | Upload under Skills where the plan allows it; desktop app reads standalone skills |
| Antigravity | `.agents/skills/` in the workspace, `~/.gemini/config/skills/` for all workspaces |
| GitHub Copilot | `.github/skills/`, `.claude/skills/` or `.agents/skills/` in the repo |

`.agents/skills/` is the nearest thing to a shared location. Paths not yet confirmed against the vendor's own docs are marked "unconfirmed" in the README until they are.

### P6. Live runs on other agents

Reading the spec is not the same as running there.

- [ ] **Must run before release:** Claude Code, the Claude app, Codex, ChatGPT, and Antigravity.
- [ ] **Run when available (soft):** Cursor, GitHub Copilot in VS Code, OpenCode, and others as people ask.
- [ ] On each: the install steps, the Gate 4 cold run, and five of the Gate 3 trigger prompts.
- [ ] Results are logged per agent, with its version and the model used.
- [ ] The README's "Tested on" line lists only agents actually run. Everything else is described as "follows the open standard, not yet tested".

### P7. Scripts that travel

- [ ] No agent-specific environment variables or paths.
- [ ] Python standard library and plain Node where possible. Every extra dependency is named with its install command.
- [ ] Every script prints a clear error and a non-zero exit code when something is missing, so any agent can read what went wrong.

## 6. Versions

Version numbers stay as they are and count up from 1.0. A patch number for fixes, a minor number for new checks or modes, a major number when output or behaviour changes in a way that breaks someone's use.

What has and has not been tested is stated in the README's "Tested on" and "Not tested" lines, never implied by the version number. Gate 15 (outside users) is soft: until it has run, the README says the skill has been tested by agents and its author.

A skill that cannot pass Gate 6 after two fix rounds is cut down or dropped.

## 7. Which installed skills are used at which gate

| Gate | Skill | What it is used for |
|---|---|---|
| 0 | `product-management:competitive-brief` | The search for existing skills and the one-sentence difference |
| 2 | `prompt-master`, `karpathy-guidelines` | Grading `SKILL.md` as a prompt; keeping it as small as it can be |
| 3, 4, 6, 7 | `skill-creator` | Trigger prompts and description tuning, with and without runs, blind grading, the review page, packaging |
| 5, 8 | `e2e-testing`, `browser-qa` | Building browser fixtures and independent probes |
| 5, 6 | `data:statistical-analysis` | Small-sample honesty, spread, reporting every target tried |
| 9 | `engineering:code-review`, `gstack-review` | Reading the scripts for bugs and unsafe behaviour before a push |
| 12 | `trust-calibration`, `better-accessibility` | How the report carries confidence; accessible HTML reports |
| D1, D5 | `jury` | Capture scripts, blind critic brief, score card |
| D2, D3 | `better-accessibility`, `critique-typography`, `ui-ux-pro-max`, `ux-laws-checklist` | Measured floor, the two walks, type audit, the 20-law pass |
| D4 | `emil-design-eng`, `accessible-animation` | Motion checklist, tiered reduced motion, frozen-frame capture |
| D6 | `audit-ai-design-slop` | Slop findings and the removal test |
| D9 | `taste-lock` | Journal of approved and rejected patterns |
| 13 | `scientific-writing`, `copy-editing`, `humanizer` | Claim-to-evidence ledger; README and `SKILL.md` prose |
| 15 | `usability-test-plan` | The outside-user sessions |
| Release | `deploy-checklist` | Pre-push checks and what to roll back to |

## 8. Files each skill carries

```
skill-name/
  SKILL.md
  scripts/  references/
  evals/
    <case-name>/          one folder per test case
      prompt.md           the task as a user would type it
      case.yaml           the name and what a good result looks like
      graders/            one file per check
      files/              inputs, if the case needs any
    triggers.json         the 20 trigger prompts
  tests/
    fixtures/             planted, clean and lookalike targets with expected results
    run                   one command for the script and pipeline layers
  TESTLOG.md              gate table, dated runs, counts, claim IDs, links to evidence
```

In this repo a skill lives at `plugins/<name>/skills/<name>/`, with the plugin's README, licence and notice one level up. The `evals/` layout is the one `skill-creator` and `claude plugin eval` read, so anyone who clones the repo can rerun the agent tests themselves. Run results go in a `skill-name-workspace/iteration-N/` folder beside the skill, kept out of the package.

## 9. Ship rule

Push when every hard gate passes, including the design and portability tracks where they apply, and no soft gate has been waived twice. The release note carries the version, the gate table, the models and systems tested, and the known limits. Shreeraj reviews the diff and the `TESTLOG.md` changes first. Nothing is pushed until he has. The push then goes straight to `main`, the roadmap in `docs/ROADMAP.md` is updated, and the next step is stated.

## 10. After release

- Every bug reported or found becomes a fixture and stays in the suite for good.
- The script and pipeline layers rerun on every change. The full suite reruns on every version bump and whenever a new Claude model ships.
- A skill the new model no longer needs (arm B catches up with arm A in Gate 6) is retired with a note.
- Adoption is checked monthly: stars, forks, issues opened by people other than us, public mentions. A skill with no outside use after three months gets one repositioning attempt (description, README, demo), then moves to maintenance-only.

## 11. Testing this standard

A standard that passes everything is worthless, so it is tested like a skill.

Results of each run are kept in `standard-tests/RESULTS.md`.

- [ ] **Three bad skills.** Three skills are built wrong on purpose: one whose description never triggers, one that raises false alarms on clean targets, one that writes to its target without asking. Each must fail at the gate meant to catch it (Gates 3, 5 and 9). If one gets through, the standard is fixed before any real skill is tested against it.
- [ ] **One known-good skill.** A widely used public skill is run through the Quick and Fix tiers. If it fails badly, the pass marks are too harsh and are revisited.
- [ ] The bad skills stay in the repo under `standard-tests/` and rerun whenever the standard changes.
- [ ] After each real skill completes, gates that caught nothing and gates that took the most time are reviewed. A gate that never catches anything across four skills is cut or merged.

Still to add before the first launch: findability and time to first useful output, a public scorecard in each README, and a monthly scheduled upkeep run.

## 12. Open thresholds

The pass marks (9 of 10 for grader calibration, 27 of 30, 9 of 10, 4 of 5, 8 of 10, critic scores of 6.5 and 7.2, five outside users) are house numbers, chosen to be strict but reachable. They come from no published standard. Revisit them once the first four skills have been through.
