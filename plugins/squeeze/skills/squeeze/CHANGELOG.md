# Changelog

## 1.1.2 (2027-01-02)

- The report slider and navigation buttons now have a minimum height of 44px, and the navigation buttons are at least 44px wide.
- The static scanner no longer flags clean `minmax(0, 1fr)` grids.

## 1.1.1 (2026-12-12)

- Description rewritten in the third person with a clear trigger.
- Fewer false hard findings on display type with tight line-height. Vertical-only overhang up to 35% of the font size with no clipping is now TEXT_EDGE_METRICS for review, and text boxes that only touch vertically by that much are TEXT_LEADING_TOUCH for review, not OVERLAP. A real sweep of a clean, well-built portfolio page used to report dozens of hard SPILL and OVERLAP ranges that a visual check showed were not visible problems. Text set with `text-box-trim` (box cut to the cap height on purpose) gets a larger allowance, 60% of the font size.
- Line-length checks (S5) skip headings. They are meant for body prose, and long display headlines were being flagged as LINE_TOO_SHORT.
- On that real page the hard findings went from 71 to 1 after these fixes. The one left is a text-spacing overlap at 768 px.

## 1.1.0

- Added optional px media-query probes, explicit breakpoints, and selectable Chromium or Playwright WebKit.
- Added the exact-measurement CI gate. Engine, version, detector fingerprint, same page and settings, readiness, and measured widths must match before declaring an outcome.
- Paired runs replay previous measured widths, even if they are not on the new initial grid. Inherited child overflow no longer duplicates an already-oversized wrapper; independently protruding descendants are still checked.
- Added synthetic action-row and nested fractional-query fixtures for verification.

## 1.0.0

- Added fast and exhaustive Chromium sweeps, evidence capture, reports, and a static fallback.
- Added fixture cases for distinct layout failures, intentional scrollers, delayed resize and an isolated one-pixel break.
- After approved changes, paired sweeps detect remaining findings and compare reachable content.

Verification: exact expected hard ranges in the primary fixture, zero in its repaired variant, and preserved reachable content. Confirmed the 713 px one-width issue and the S6 spacing findings at 1440, 768 and 390 px. Tested the ledger demo and licensed Bootstrap starter read-only. Verified local installs in Claude Code and the skills CLI; live comparative model evaluations and Claude.ai upload remain unverified.
