# Browser Backends & Participant Mode Setup

Choose the backend that matches the active environment. `<skill-dir>` is the folder containing `SKILL.md`. All live backends produce the same step folder format so [`../scripts/build_report.py`](../scripts/build_report.py) renders one consistent side-by-side HTML report.

## Backend 1: Bundled Playwright runner (`scripts/probe_step.mjs`)

Preferred for reproducible runs, headless CI verification, CDP `Accessibility.getFullAXTree` telemetry, and automatic Before/After `.webm` recordings.

### Prerequisites check
Install Playwright once in the project you are testing (needs Node 18+):

```bash
npm i -D playwright && npx playwright install chromium
```

`probe_step.mjs` then resolves `playwright` or `playwright-core` from local `./node_modules`, `NODE_PATH`, or global `npm root -g`, and falls back to an installed Google Chrome or Microsoft Edge if the bundled Chromium is missing. If none is found it exits with "Playwright could not be resolved".

### Task script format (`tasks.json`)

Write tasks strictly with accessibility-tree actions (`role`, `name`, `label`, `key`) — never CSS or `data-testid` selectors:

```json
{
  "url": "http://localhost:4173",
  "viewport": { "width": 1280, "height": 800 },
  "tasks": [
    {
      "id": "checkout-flow",
      "title": "Select size 10, add to cart, and submit email",
      "steps": [
        { "action": "click", "role": "button", "name": "Quick Add", "note": "Open product action" },
        { "action": "selectOption", "label": "Size", "value": "10", "note": "Pick shoe size" },
        { "action": "click", "role": "button", "name": "Shopping cart", "note": "Open cart drawer" },
        { "action": "fill", "label": "Email address", "value": "test+agent@example.com", "note": "Enter email" },
        { "action": "click", "role": "button", "name": "Place order", "note": "Advance checkout" }
      ]
    }
  ]
}
```

Supported step actions:
- `click`: finds visible element via `getByRole(role, { name })` (or `getByLabel(label)`). Waits up to `appearMs` (default 2000 ms) for the control to appear, then logs `STUCK` if there are 0 matches, or >1 ambiguous matches unless `exact: true` or a 0-based `nth` is given (`index` is accepted as an alias).
- `fill`: finds input via `getByLabel(label)` (never `getByPlaceholder` — placeholder-only inputs must fail!).
- `selectOption`: finds native `<select>` via `getByLabel(label)` or `getByRole('combobox', { name })`.
- `press`: dispatches keyboard key (`Tab`, `Enter`, `Space`, `Escape`, `ArrowDown`) on page or focused control.
- `expectVisible`: asserts accessible role/name or text appears (`timeoutMs` default 2500).

Optional per-task `url` overrides the top-level `url`. Pages are opened with `domcontentloaded`, then `load` and a short network-quiet wait are tried without failing, so sites that poll or hold websockets still run. If a page cannot load, that task is logged as `ERROR` and the run continues; `trace.json` is always written.

By default the runner keeps going after a `STUCK` step so one run lists every blocker in a task; later failures carry `"after_stuck": true` because they may be caused by the first. Add `--stop-on-stuck` to stop each task at its first blocker. `--timeout-ms` sets the page-load timeout (default 30000).

### Running Before & After captures

```bash
# Run tasks against initial build (records screenshots, ariaSnapshot, CDP AXTree, and video)
node "<skill-dir>/scripts/probe_step.mjs" run --tasks tasks.json --out run/before --record-video

# After patching source code, re-run the identical tasks.json
node "<skill-dir>/scripts/probe_step.mjs" run --tasks tasks.json --out run/after --record-video

# Build standalone side-by-side HTML report
python "<skill-dir>/scripts/build_report.py" --before run/before --after run/after --out agent-legible-report.html

# Optional: split-screen video of run/before/video.webm vs run/after/video.webm (needs FFmpeg)
python "<skill-dir>/scripts/export_comparison.py" --before run/before/video.webm --after run/after/video.webm --out agent-legible-comparison.mp4
```

To inspect a single URL interactively without a task JSON first:

```bash
node "<skill-dir>/scripts/probe_step.mjs" capture --url http://localhost:4173 --out run/probe
```

## Backend 2: Browser MCP (`claude-in-chrome`, Playwright MCP, etc.)

Use when driving an already-authenticated user Chrome session or when Node/Playwright cannot run locally.

1. **Maintain the Blindness Rule:** Use only `browser_snapshot` / accessibility-tree refs (`ref=e12`) and keyboard events. Never inspect page CSS selectors or source code until after a step stalls.
2. **Save paired step artifacts** into `run/before/` and `run/after/`:
   - `step_01.png` (MCP screenshot)
   - `step_01.yml` (raw accessibility snapshot text)
   - `trace.json` matching `{ "url": "...", "tasks": [...], "steps": [{ "step": 1, "task_id": "...", "goal": "...", "status": "PASS|STUCK", "screenshot": "step_01.png", "aria_file": "step_01.yml", "diagnosis": "..." }] }`
3. Run `python "<skill-dir>/scripts/build_report.py" --before run/before --after run/after --out agent-legible-report.html`.

## Backend 3: Claude.ai / Browserless Fallback

When neither Playwright nor a browser MCP is available:
1. Ask the user to paste the relevant HTML, React JSX, or rendered DOM snippet for the broken screen.
2. Run `python "<skill-dir>/scripts/static_audit.py" --input snippet.html --format both` (or evaluate inline against [`HTML-CHECKLIST.md`](HTML-CHECKLIST.md) if shell execution is unavailable).
3. Present the `[Simulated A11y Tree]` beside the intended task flow, fix the markup, and re-run `static_audit.py` on the repaired markup to confirm all blockers cleared.
