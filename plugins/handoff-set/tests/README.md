# Synthetic handoff verification

The functional fixture server is purpose-built, not a design-only mockup. It renders a default and full-error state plus a safe local panel. A second instance contains six planted changes at both widths: font weight, foreground color, sibling gap, missing full-error state, copy, and missing button. The write stub is intentionally blocked and never reached the server.

Install Playwright and Playwright Test in an isolated directory, then set HANDOFF_TEST_TOOLS to that project path. HANDOFF_CHROMIUM optionally sets a compatible local Chromium executable. Run node plugins/handoff-set/tests/eval.mjs .results/test then node plugins/handoff-set/tests/boundaries.mjs .results/test/handoff. To exercise a ZIP build rather than the tracked scripts, set HANDOFF_SHIPPED_SCRIPTS to the absolute unpacked scripts directory, ending with a slash.

- Pass 1 found a fixture bug: zero-size readiness markers were invisible. Changed them to real visible state markers, and disambiguated invalid baseline failures from build drift.
- Pass 2 passed the self-test but detected seven differences for six planted changes. A computed currentColor border on a borderless element created a false alarm. Compare border color only when a border is painted.
- Pass 3 caught exactly six seeded differences with paired screenshots at both widths and passed the native generated Playwright spec, 148 self-comparisons, and zero writes. A held-out case validated role fallback and blocked both a direct request and a redirect to a separate loopback server. A proof freshness check rejects a stale manifest/baseline hash.
- Final check reran the core using the shipped ZIP. No synthetic result is a production or launch finding.

Read-only static smoke tests used two of Shreeraj's own public demos, and Vercel's MIT-licensed Next Learn dashboard revision bb25584 (including placeholder-data.ts candidates). No live handoff or real second implementation was verified. Model/Claude.ai upload tests were not run.
