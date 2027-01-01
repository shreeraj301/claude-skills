Target: Export modal
User: Data analyst
Goal: Export filtered rows to CSV
Stage: ship-ready

## Blocking
- **Observe:** The modal says "Exporting 12,400 rows" even when a date filter narrows the table to 84 rows. **Impact:** Analysts doubt whether their filter is respected. **Option:** Bind the count to the active filter and label the toggle "Filtered rows (84)" vs "All rows (12,400)".

## Polish
- **Observe:** The Cancel and Export buttons sit 4px apart on mobile. **Impact:** High mis-tap risk. **Option:** Stack full-width buttons with a 12px gap below 480px.

## Open questions
- Is there a row cap where export switches to async email delivery?
