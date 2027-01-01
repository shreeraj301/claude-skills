Target: Billing settings screen
User: Finance admin
Goal: Download last month's invoice PDF
Stage: visual

## Blocking
- **Observe:** The "Download PDF" action is hidden inside a three-dot menu on each invoice row. **Impact:** Finance admins downloading 10 invoices must click 20 times. **Option:** Expose a direct download icon on hover/focus or add bulk select.

## Polish
- **Observe:** Status badges ("Paid", "Overdue") share the same 12px neutral pill style. **Impact:** Overdue invoices blend into paid rows during a quick scan. **Option:** Pair a distinct icon and high-contrast label for Overdue.

## Open questions
- Do admins ever need CSV export alongside PDF?
