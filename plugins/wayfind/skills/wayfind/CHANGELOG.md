# Changelog

## 1.1.1 (2026-12-12)

- Description rewritten in the third person with a clear trigger.
- Control names match whole and ignore case, and when a layout has two copies of a control (desktop bar and closed mobile drawer) the runner clicks the one visible at that viewport. If none is visible, the run says so clearly instead of timing out.
- Clicks survive smooth-scroll libraries that pull the page back while the browser scrolls.
- A closed dialog with aria-modal no longer marks every screen as a modal.
- The report builder no longer crashes when one viewport stopped early; unmeasured rules show as Not tested.
- A screen whose parent is the home page now finds its home link, so top-level pages are not flagged for a missing Back control.
- W2.1: a screen with no primary action is Needs human check, not Fail, since index and reading pages can rightly have none.

## 1.1.0

- Replay browser Back and a declared in-app Back independently, comparing stable destination, seeded draft, scroll, and opt-in focus. Detect a delayed redirect after either return. CI can require measured coverage and actual cache restoration.
- Track document identity and pageshow events; separate same-document transitions, replacement, and positive cache restores. Capture Chromium non-restore diagnostics without treating those as outcomes.
- Chromium and Playwright WebKit completed local browser trials. Chromium Headless Shell and Playwright WebKit did not restore the cross-document fixture in their automated sessions. Independently, native WPE WebKit 27.2 restored the same document with pageshow.persisted=true at 1440 × 900 and 390 × 844; reload controls created different documents and emitted false. This is separate local lifecycle proof, not actual app cache coverage.
- Public link trials are read-only; safety limits and lifecycle caveats are explicit. Native mobile gestures, screen readers and Claude.ai upload remain unverified.

## 1.0.0

Initial wayfinding audit, live Back probe, reviewable copy candidates, HTML fallback and evidence comparison. See the verification notes below.

### Verified before release

- Chromium 158.0.8127.0 with Playwright 1.65.2, desktop 1440 × 900 and phone-sized 390 × 844. Synthetic fixtures exercise lost input and scroll, a repaired flow, a redirect trap, skipped and missing history entries, and an in-app Back mismatch. The icon-only Back control is found by name. Both cache configurations ran; the cross-document fixture did not show `pageshow.persisted=true`, so an actual restoration is still unverified.
- The paired fixture identifies eight known supporting lines and zero on the repaired screen. A pre-labeled fixture judgment produces eight removals, preserved control inventories, and 12 matched screenshot pairs. A real form in the guard fixture produced zero submissions.
- The HTML-only script fails a relevant CSS-only current-page marker and marks W3 Not tested.
- Read-only run on Vercel's MIT-licensed [Next.js Learn basics example](https://github.com/vercel/next-learn/tree/bb25584/basics/basics-final). Both browser-history transitions reached the expected screens in all four runs. The explicitly declared in-app Back link agreed; the return-to-home transition had no declared in-app control for comparison.
- Claude Code 2.1.337 local marketplace registration, plugin install and listing passed. Vercel's skills CLI installed the plugin skill into an isolated Codex project. Deterministic zip build/check passed.

### Before publishing

- Public starts on two of Shreeraj's own demos did not complete in the test browser. Use confirmed non-mutating demo routes in an environment that can reach them; do not substitute synthetic findings for real ones.
- Recheck an actual back/forward-cache hit in a supported Chromium setup. Native mobile gestures, real screen readers, multi-model rubric judgment and Claude.ai zip upload are untested. Record observed results before claiming coverage. No launch clip or public release is included.
