# craft-gate

Audits AI-generated UI component code for fake handlers, placeholder data, fragile focus or layout traps, and visual slop before merge.

## What it does

- **Catches fake interactivity.** Flags empty `onClick={() => {}}` handlers, `console.log` / `alert` stubs, dead `href="#"` links, and fake `setTimeout` loading delays.
- **Catches leaked demo copy.** Flags `Lorem ipsum`, `John Doe`, `Acme Corp`, and visible `TODO` / `FIXME` markers rendered in markup while ignoring code comments.
- **Catches fragile interaction and layout traps.** Flags clickable `<div>` / `<span>` elements missing button semantics and keyboard handlers, `outline-none` without `focus-visible:`, `z-[9999]` stacking wars, `h-screen` / `100vh` mobile clipping, `transition-all`, and index-keyed interactive lists.
- **Catches AI visual-slop tells.** Flags decorative purple/indigo `blur-3xl` gradient blobs and `animate-bounce` CTAs.
- **Separates mechanical fixes from product calls.** Delivers a read-only PR review first with exact `file:line` citations, and only edits code if asked.

## Who it's for

- Design engineers and frontend reviewers auditing AI-generated UI pull requests.
- Solo builders and designers shipping prototypes into production repos who want a fast craft check before merge.

## Why I made it

Coding agents make UI look finished in screenshots even when buttons do nothing, focus rings are deleted, forms fake a 1.5-second spinner with `setTimeout`, and `Lorem ipsum` hides in a secondary tab. Linters rarely catch vibe-coded UX defects, and reading every line of a 600-line AI PR by hand is slow. I wanted one fast gate that catches the repeatable defects deterministically and hands the reviewer only the real decisions.

## What it solves

- Dead buttons and stubbed handlers sneaking into production behind polished-looking screens.
- Subtle mobile viewport jumps (`100vh`), broken keyboard access (`<div onClick>`), and stripped focus states (`outline-none`).
- Endless PR nitpicks over AI visual cliches and placeholder copy.

## How to use it

Ask your agent to review a component, folder, or PR branch:

```
Run craft-gate on src/components/BillingModal.tsx before I open the PR.
```

Or review a whole feature folder:

```
Audit the AI-generated components in src/features/onboarding for fake handlers, placeholder copy, and focus or layout traps.
```

## Testing and limits

Shipped at owner's call. Quick and Fix-tier checks plus two reruns of Gate 6, logged in [TESTLOG.md](TESTLOG.md) (v1.1.0, standard `docs/SKILL-TESTING.md` draft 0.6). Pass 3 is the current result.

- **Verified:** Package, spec, and portability checks (`CG-G1`, `CG-P1`, `CG-P2`, `CG-P7`), deterministic `scripts/craft_scan.py` via `tools/gatecheck.py` across 13 planted defects (including a Vue `@click="() => {}"` fixture), 5 clean, and 5 lookalike fixtures with 0 false positives (`CG-G5`), and a simulated trigger check on `qwen/qwen4-35b-a3b` at 30 of 30 with 0 false fires.
- **Gate 6, Pass 3 (v1.1.0, 5 new held-out tasks):** 4 wins, 1 tie, 0 losses against no skill, which meets 4 of 5. Against a cheap review prompt: 3 wins, 1 tie, 1 loss, so it does not meet the "no losses to the cheap baseline" bar. Graders: `qwen/qwen4-35b-a3b` and `thinkingmachines/inkling-2-small`, each pair graded in both orders. Both graders were calibrated at 10 of 10 and were consistent in both orders.
- **Known loss:** The skill lost one task (`cg_n1`) to a one-line "careful senior reviewer" prompt, which caught that pressing Enter doesn't submit the form. It shipped anyway at Shreeraj's call.
- **Trigger check:** The simulated trigger check scored 30 of 30 on qwen, but the older `bot/decision` judge scored 23 of 30 with 7 false fires in Pass 3, although the description is unchanged from v1.0.0, which scored 28 of 30 with 0 false fires. Not resolved.
- **Tested on:** Linux, Python 3 stdlib, `nvidia/nemotron-3-ultra-550b-a55b` (arms), `qwen/qwen4-35b-a3b` and `thinkingmachines/inkling-2-small` (graders).
- **Not tested:** Claude-family live runs, Windows, macOS, Gates 7, 14, and 15, P5, P6. Gate 4 and Gate 11 were not rerun for v1.1.0 (only the Gate 11 scanner determinism check ran again).

## Install

1. **Claude Code (plugin marketplace):**
   ```
   /plugin marketplace add shreeraj301/claude-skills
   /plugin install craft-gate@claude-skills
   ```
2. **Claude.ai (web or desktop):** Download [`dist/craft-gate.zip`](https://github.com/shreeraj301/claude-skills/raw/main/dist/craft-gate.zip) and upload it under **Settings -> Capabilities -> Skills**.
3. **Direct folder install (Codex, Cursor, OpenCode, Gemini CLI, Copilot):** Copy `plugins/craft-gate/skills/craft-gate/` into your tool's skills folder.
4. **Universal installer:**
   ```bash
   npx skills add shreeraj301/claude-skills --skill craft-gate
   ```

## Files

- [`skills/craft-gate/SKILL.md`](skills/craft-gate/SKILL.md): the workflow
- [`skills/craft-gate/scripts/craft_scan.py`](skills/craft-gate/scripts/craft_scan.py): zero-dependency Python stdlib component craft scanner
- [`skills/craft-gate/references/rubric.md`](skills/craft-gate/references/rubric.md): severity rubric and PR report template
- [`skills/craft-gate/CHANGELOG.md`](skills/craft-gate/CHANGELOG.md): version history
- [`TESTLOG.md`](TESTLOG.md): full test log and evidence IDs

## License

CC BY-NC 4.0. Credit `Skill by Shreeraj Narwade, shreerajnarwade.com` when sharing. Commercial licences via shreerajn.work@gmail.com.
