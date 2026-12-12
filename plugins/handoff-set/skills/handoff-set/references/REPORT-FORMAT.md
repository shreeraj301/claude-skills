# Commands and manifest

Use Playwright and @playwright/test in the working project, plus Chromium from npx playwright install chromium. Run these commands from that project using full paths to the skill scripts:

1. node inventory.mjs http://localhost:3000 manifest.json handoff
2. python3 gen_spec.py handoff
3. HANDOFF_RECORD_SELF_TEST=1 HANDOFF_DIR=handoff HANDOFF_BASE_URL=http://localhost:3000 npx playwright test handoff/handoff.spec.ts
4. node match_check.mjs http://localhost:3000 handoff handoff/self-test --fail-on-snags
5. python3 build_handoff.py handoff
6. node match_check.mjs http://localhost:4000 handoff handoff/match

Example partial manifest (fill all 15 states for issuance):

    {
      "name": "Drawing desk",
      "devCommand": "npm run dev",
      "safeGetPatterns": ["/", "/assets/*"],
      "auditControls": false,
      "sourceCoverageConfirmed": false,
      "dataCoverageConfirmed": false,
      "tokenReviewConfirmed": false,
      "motionReviewConfirmed": false,
      "screens": [
        {
          "id": "desk",
          "path": "/",
          "purpose": "Browse drawings",
          "entry": "Start route",
          "states": [
            {"name":"default","status":"BUILT","path":"/","ready":"desk-ready",
             "keys":[{"id":"title","role":"heading","name":"Drawing desk"}]}
          ],
          "actions": []
        }
      ],
      "data": [],
      "notBuilt": [],
      "motion": [],
      "openQuestions": []
    }

Use data-handoff for visible readiness markers and stable keys. Exact role/name fallback works for keys if unique. Confirmations start false; never turn them true based on a regex result. Approved actions take id, state, action: click and safe: true, and run only with auditControls enabled. Motions need screen, target, trigger, property, from, to, durationMs, easing, delayMs, and reducedMotion. Mocks and stubs need id, kind, type, sample, screens, and source (an endpoint or “to decide”). Unfinished items need screen, id and reason. Use id state:NAME for a missing state.

Use an explicit read-only loopback GET allowlist and a disposable credential-free server. Requests to other origins, redirects, mutation methods and WebSockets are blocked. A dev server with outbound credentials is not a sandbox even if the browser is isolated. See [Playwright routing](https://playwright.dev/docs/network).

HANDOFF.md starts the handoff. SCREENS, DATA, STATES, TOKENS and INTERACTIONS document decisions; handoff-report.md records results. Match checks write snag-list.md, paired offline screenshot comparison, and match.json. Reruns against the same reference retain snag IDs. Changing the reference requires a new output directory.

Without a browser run python3 static_inventory.py /path/to/prototype --out inventory.json and say “Source candidates only; click-through and acceptance self-test not run.” Do not issue.
