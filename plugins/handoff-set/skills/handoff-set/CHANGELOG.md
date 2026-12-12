# Changelog

## 1.0.1 (2026-12-12)

- Description rewritten in the third person with a clear trigger (194 characters).
- static_inventory.py now separates routes defined by files from link targets, catches href values written as object properties (for example nav arrays), and lists screens, link targets, orphan candidates and links with no matching screen. Tested on Vercel's MIT-licensed Next.js Learn dashboard: it used to list a not-found file as a route and flag the dashboard and customers pages as unlinked; now only the edit page, linked through a template string, is an orphan candidate.
- Empty table cells in the handoff use a plain hyphen.

## 1.0.0

- Added scoped source inventory, sandboxed local baselines, DTCG candidates, a portable Playwright spec and paired snag evidence.
- Checked a synthetic two-state flow at 1440 and 390 px. Six seeded mismatches, zero delivered writes, and a role fallback control.
- Synthetic and static runs stay unissued. Proof is tied to the exact manifest and frozen baseline.
