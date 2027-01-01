# still-motion

Audits UI animations in a real browser under reduced-motion preferences to find ignored prefers-reduced-motion, unpausable infinite loops, layout-thrashing keyframes, and forced smooth scroll.

## What it does

- **Compares default motion against `prefers-reduced-motion: reduce` in Chromium.** Inspects live `document.getAnimations()` and computed styles in both preference contexts.
- **Catches ignored reduced-motion preferences.** Flags visible animations still running with duration > 50 ms or infinite iterations under `reduce`.
- **Checks WCAG 2.2.2 (Pause, Stop, Hide).** Flags infinite CSS loops, marquees, and auto-playing `<video>` elements that have no keyboard-accessible pause/stop control or native video controls.
- **Catches vestibular large-area motion and forced smooth scrolling.** Flags elements covering >= 25% of the viewport that keep transform motion active under `reduce`, plus `scroll-behavior: smooth` left enabled under `reduce`.
- **Flags layout-thrashing keyframes.** Detects animations mutating `width`, `height`, `top`, `left`, `margin`, or `padding` instead of GPU-composited `transform` and `opacity`.

## Who it's for

- Designers and frontend engineers shipping animated landing pages, hero sections, marquees, and dashboards.
- Teams auditing AI-generated frontends for WCAG 2.2.2, WCAG 2.3.3, and animation smoothness before launch.
- Developers who want a real browser check for reduced motion instead of guessing from CSS alone.

## Why I made it

AI-generated sites love infinite marquees, bouncing badges, parallax heroes, and smooth scrolling, and almost never wire `@media (prefers-reduced-motion: reduce)` or pause buttons. Worse, they often animate `left`, `top`, or `width` and cause jank. I wanted a read-only Chromium check that actually flips the OS reduced-motion setting, inspects live Web Animations, and verifies safe fixes that keep final content visible.

## What it solves

- Animations that keep playing when users turn on Reduce Motion.
- Infinite marquees and background videos with no Pause or Stop button (WCAG 2.2.2).
- Large vestibular-triggering hero animations and forced `scroll-behavior: smooth`.
- Janky keyframes animating layout properties instead of `transform` and `opacity`.
- Reduced-motion fixes that accidentally leave `opacity: 0` elements invisible.

## How to use it

```text
Use still-motion on http://localhost:3000. Compare normal motion against prefers-reduced-motion: reduce, list every ignored animation, unpausable infinite loop, large vestibular transform, forced smooth scroll, and layout-thrashing keyframe, then propose minimal safe CSS/HTML fixes. Ask before editing anything, then re-run to verify.
```

Needs Node 20+ and Playwright with Chromium for dual-preference browser checks. Without a browser, run `node scripts/motion_audit.mjs --static <file-or-dir>` for a static CSS fallback that flags missing `prefers-reduced-motion: reduce` rules, `scroll-behavior: smooth`, and layout-thrashing `@keyframes`. Read-only by default.

## Testing and limits

Quick and Fix-tier automated pass logged in [TESTLOG.md](TESTLOG.md) (v1.0.0, standard `docs/SKILL-TESTING.md` draft 0.6).

- **Verified:** Package, spec, agent-neutral wording, and script portability (`SM-G1`, `SM-P1`, `SM-P2`, `SM-P7`), unit tests and real Google Chrome dual-preference eval (`SM-G5`: 5 of 5 planted failures caught, 0 on clean, 0 on lookalike, expected hash `d9d487710affe970`), simulated triggering and first-sentence check (`SM-G3`: 30 of 30, 0 false fires; `SM-P4`: 30 of 30), cold run (`SM-G4`), 3 uncached repeat runs at temp 0.4 (`SM-G11`: 3 of 3 distinct, 1,071-char spread).
- **Gate 6 (`SM-G6`):** Quick-tier result: according to Grader A (`qwen/qwen4-35b-a3b`), the reliable grader, 2 of 3 wins, 0 ties, 1 loss against no skill. Task 2 was lost because the arm model cut off its answer. Grader B (`bot/decision`) agreed on all 3 tasks, but is unreliable: it was later found to be position-biased, picking whichever answer came second in 17 of 20 pairs in another run. Only 3 tasks were run, so this is not a full Gate 6 result under the 4-of-5 standard.
- **Tested on:** Linux, Node 24, Python 3, Google Chrome via Playwright, `nvidia/nemotron-3-ultra-550b-a55b` (arms, triggering, cold run, repeatability), `qwen/qwen4-35b-a3b` (Grader A), `bot/decision` (Grader B, later found unreliable).
- **Not tested:** Claude-family live runs (Claude Code, Claude app), Codex, Cursor, ChatGPT, Firefox, WebKit, scroll-triggered JS animations requiring user scroll, WebGL/canvas loops, animated GIFs, Windows, macOS, Gates 7, 14, and 15, P5 and P6. The full test suite has not run yet.

## Install

**Direct download (no CLI):** [Download `still-motion.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/still-motion.zip)

1. **Claude Code** (plugin marketplace):
   ```text
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install still-motion@claude-skills
   ```
2. **Claude.ai / Claude Desktop:** Download [`still-motion.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/still-motion.zip) and upload it under **Settings -> Capabilities -> Skills**.
3. **OpenAI Codex:** Copy `skills/still-motion/` into `~/.agents/skills/still-motion/` (user-wide) or `.agents/skills/still-motion/` (project).
4. **Cursor:** Copy `skills/still-motion/` into `~/.cursor/skills/still-motion/` (user-wide) or `.cursor/skills/still-motion/` (project).
5. **Other agents that read `SKILL.md`:**
   - **Gemini CLI:** Copy `skills/still-motion/` into `~/.gemini/skills/still-motion/` (or run `gemini skills install https://github.com/shreeraj301/claude-skills.git`).
   - **OpenCode:** Copy `skills/still-motion/` into `~/.config/opencode/skills/still-motion/` (global) or `.opencode/skills/still-motion/` (project).
   - **GitHub Copilot:** Copy `skills/still-motion/` into `~/.copilot/skills/still-motion/` (personal) or `.github/skills/still-motion/` (project).
6. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill still-motion
   ```

## Files

- [`skills/still-motion/SKILL.md`](skills/still-motion/SKILL.md): the workflow and output contract
- [`skills/still-motion/references/rules.md`](skills/still-motion/references/rules.md): rule codes, thresholds, WCAG mappings, and fix patterns
- [`skills/still-motion/scripts/motion_audit.mjs`](skills/still-motion/scripts/motion_audit.mjs): Playwright dual-preference Chromium auditor and static CSS fallback
- [`tests/eval.mjs`](tests/eval.mjs): unit and real Chrome planted/clean/lookalike test suite
- [`evals/triggers.json`](evals/triggers.json): 30 trigger prompts (15 should-fire, 15 should-not-fire)
- [`skills/still-motion/CHANGELOG.md`](skills/still-motion/CHANGELOG.md): version history
- [`TESTLOG.md`](TESTLOG.md): gate table, run log, and evidence IDs

## License

Licensed under [CC BY-NC 4.0](LICENSE). Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing or adapting; no commercial use without a separate licence. See [NOTICE](NOTICE).
