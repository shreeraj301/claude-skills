# DDR-001: Slide-over drawer for invoice details

- **ID:** DDR-001
- **Date:** 2027-01-01
- **Status:** Accepted
- **Owner:** Maya Patel
- **Scope:** Billing table

## Context & Constraints
Finance admins compare invoice line items against the main list to reconcile totals. A centered modal covered the list and slowed reconciliation.

## Decision
Use a 560px right-hand slide-over drawer for invoice details so admins keep the main list visible and step through rows with arrow keys.

## Alternatives Considered
- **Centered modal:** Rejected because it obscures the invoice table and breaks side-by-side comparison.
- **Full dedicated page:** Rejected because navigating back resets table scroll and filter state, adding 2 weeks of router work.

- **Inline row expansion:** Dropped because nested tables break fixed column alignment on small screens.

## Evidence & Assumptions
- [Verified: Nov 2026 usability test, 4 of 6 finance admins opened 3+ invoices in a row while checking totals]
- [Assumption] Arrow-key row navigation will be discovered once the drawer stays open beside the table.

## Tradeoffs & Risks
- Narrower 560px width forces wide tax tables to wrap on 1280px laptops.

## Revisit If
- More than 20% of invoice-detail sessions occur below 768px width, or tax tables require more than 6 visible columns.
