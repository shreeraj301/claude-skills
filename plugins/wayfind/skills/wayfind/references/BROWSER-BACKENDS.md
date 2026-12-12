# Browser backends and input

Prefer Playwright. Only use another browser when you can read equivalent facts. Mark unsupported rules Not tested rather than guessing. Actions use accessible roles and names; DOM queries only collect evidence. See [Playwright locators](https://playwright.dev/docs/locators) and [ARIA snapshots](https://playwright.dev/docs/aria-snapshots).

Install in the workspace that runs the audit: `npm i -D playwright@1.65.2 && npx playwright install chromium`. Then run `node <skill>/scripts/probe_flow.mjs flow.json evidence/`. A separate directory keeps evidence out of source. Node 20+ and Python 3.9+ are the supported runtime targets.

Translate the confirmed plain-language sequence into JSON. The start and each destination specify expected path plus query and exact visible heading. An existing history entry is expected unless you say `history:false` for a non-navigating step. Clicks must be confirmed non-mutating. Configure dummy input only on a confirmed isolated loopback app. Use focus only when returning to that tested field is an intended behavior; do not infer the policy from where a mouse click lands. Do not enable it on a live production form. Never use passwords, upload controls, Enter in a form, or submit actions.

```json
{
  "name":"Projects", "url":"http://localhost:3000/projects", "safeDummyFields":true,
  "start":{"path":"/projects","heading":"Projects"},
  "steps":[{
    "click":{"role":"link","name":"Harbour","safe":true},
    "expect":{"path":"/projects/harbour","heading":"Harbour"},
      "fields":[{"role":"textbox","name":"Search","value":"Harbour"}],
    "focus":{"role":"textbox","name":"Search"},
    "back":{"role":"button","name":"Back","safe":true}
  }]
}
```

Names match whole and ignore case, so `Skills` also finds a link shown as `skills`. When a layout has two copies of a control (a desktop bar and a closed mobile drawer), the runner clicks the copy that is visible at that viewport. If no copy is visible, as with a nav behind a menu button on phones, that viewport stops with a clear message: add a step that opens the menu, or report the transition Not tested.

Use `back:{role,name,safe:true}` for a known generic or app-specific in-app Back control to compare, when known. Detected controls are evidence only until explicitly approved for comparison. Optional `parentPath` records a legitimate parent link. For a modal, put `"modal":true` in its expected state and set `"history":false` only when the agreed design does not create a history entry. If the browser cannot distinguish two identical path/heading states, report that transition Not tested or use a distinct visible heading.

Remote targets are read-only: only agreed same-origin anchor links, no form or dummy input, no service workers, and a request filter for write methods and cross-origin navigations. Do not use the runner on URLs or links that perform writes with GET. Loopback flows must be isolated dummy fixtures with no external services or real credentials; the cache experiment does not intercept their traffic. The audit never automatically discovers or submits forms.

CI: append --fail-on-regression to return nonzero when a measured W3 rule fails or declared Back coverage is missing. To require observed browser cache reuse at both viewports on a trusted loopback flow, append --require-bfcache, which fails if either has no positive event. WAYFIND_ENGINE=webkit selects a separately installed Playwright WebKit backend. An engine or viewport setting is not evidence of coverage.
