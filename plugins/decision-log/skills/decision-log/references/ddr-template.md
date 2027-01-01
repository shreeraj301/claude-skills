# decision-log DDR template and rule catalog

Reference guide for `decision-log`.

## Minimal DDR template

```markdown
# DDR-001: Use a slide-over drawer instead of a modal for invoice details

- **ID:** DDR-001
- **Date:** 2027-01-01
- **Status:** Accepted
- **Owner:** Maya Patel (Product Design)
- **Scope:** Billing -> Invoice table

## Context & Constraints
Finance admins compare invoice line items against the main invoice list to reconcile monthly totals. Opening a centered modal covered the list and forced repeated open/close cycles.

## Decision
Use a 560px right-hand slide-over drawer for invoice details so admins can keep the main invoice list visible and step through rows with keyboard arrows.

## Alternatives Considered
- **Centered modal:** Rejected because it obscures the invoice table and breaks side-by-side comparison.
- **Full dedicated page:** Rejected because navigating back resets table scroll and filter state in the current router, adding 2 weeks of engineering work.

## Evidence & Assumptions
- [Verified: 4 of 6 finance admins in Nov 2026 usability sessions opened 3+ invoices in a row while checking the list]
- [Assumption] Keyboard up/down navigation across rows will be used once admins see the drawer stays open.

## Tradeoffs & Risks
- Narrower horizontal space (560px) means wide tax tables inside the drawer must wrap or stack on 1280px laptops.

## Revisit If
- More than 20% of invoice-detail sessions occur on viewports under 768px, or line-item tables exceed 6 required columns.
```

## Hard defects detected by `scripts/check_ddr.py`

| Rule ID | What it catches |
| --- | --- |
| `MISSING_HEADER_FIELDS` | Missing `ID:`, `Date:`, valid `Status:` (`Proposed`, `Accepted`, `Superseded`, `Reverted`), or `Owner:`. |
| `MISSING_PROBLEM_OR_DECISION` | Missing `## Context` / `## Problem` or `## Decision`, or placeholder text (`TBD`, `TODO`, `[fill in]`). |
| `INSUFFICIENT_ALTERNATIVES` | Missing `## Alternatives Considered`, fewer than 2 distinct option bullets, or options lacking a rejection reason. |
| `UNGROUNDED_CLAIM` | Missing `## Evidence & Assumptions`, missing `[Verified: ...]` / `[Assumption]` tags, or vague weasel claims ("users want", "everyone agreed", "best practice", "studies show") without a source. |
| `MISSING_TRADEOFFS` | Missing `## Tradeoffs & Risks` / `## Consequences` section, or claiming "none" / zero downsides. |
| `MISSING_REVERSAL_TRIGGER` | Missing `## Revisit If` / `## Reversal Trigger` section, or non-falsifiable trigger ("if needed", "later", "TBD"). |

## How `decision-log` differs from `taste-lock` and ADRs

- **`taste-lock`** tracks ongoing visual/aesthetic preferences (typography, spacing, color rules you approved or rejected).
- **Engineering ADRs** document backend architecture, databases, and infrastructure.
- **`decision-log`** documents product, UX, IA, and interaction decisions made in cross-functional threads so future designers, PMs, and engineers know *why* the UI works the way it does and *when* it is safe to change it.
