# Copy rules and stress fixtures

Write real, screen-ready UI copy for every state on the sheet. Never leave placeholder copy (`"Lorem ipsum"`, `"Error message here"`, `"Empty state text"`).

---

## 1. Inherit the mockup's voice and vocabulary

Read the screenshot or Figma frame carefully before writing a word:
- **Exact nouns and verbs:** If the screen calls items `"Workspaces"`, use `"Workspaces"` (never switch to `"Teams"` or `"Projects"` in empty/error states).
- **Capitalization policy:** Match the mockup per element type (`Sentence case` for buttons/headings if the mockup uses it; `Title Case` only if the mockup consistently uses Title Case). Default to sentence case when mixed or unclear.
- **Device verbs:** Use `"Select"` when both desktop and touch are plausible, `"Click"` for desktop-only UI, `"Tap"` for mobile-only UI.

## 2. Calibrate tone to the stakes

| State context | Tone | Example |
|---|---|---|
| First-use empty, success | Warm, plain, forward-moving | `"No invoices yet. Create one to track client payments."` |
| Loading, partial data, scale | Neutral, quiet, minimal | `"Loading invoices..."` / `"Showing 1,248 invoices"` |
| Load/action errors, offline, validation | Calm, direct, zero jokes, zero blame | `"Couldn't save changes. Check your connection and try again."` |
| Destructive confirmation, permission block | Explicit about object, scope, and recovery | `"Delete 'Q3 Brand Audit'? 14 files will be permanently removed."` |

## 3. Copy formulas per state type

- **Empty (First Use):** `[No <objects> yet]` + `[1-sentence explanation of what appears here]` + `[Verb + object CTA]`.
- **Empty (No Results):** `[No <objects> matching "<query>"]` (or active filters) + `[Check spelling or widen your filters]` + `[Clear filters]`.
- **Load Error:** `[Couldn't load <object>]` + `[Brief plain reason if helpful]` + `[Try again]`.
- **Action Error:** `[Couldn't <action>. Your edits are still here.]` + `[Specific next step or Retry]`.
- **Offline:** `[You're offline]` + `[Showing saved data from <time> / Reconnect to <action>]` + `[Retry]`.
- **No Permission:** `[You need <role> access to <action>]` + `[Who can grant it or how to unlock]` + `[Request access / Back to <parent>]`.
- **Success (Reversible):** `[<Object> <past-tense verb>]` + `[Undo]`.
- **Destructive Confirm:** Title `[<Verb> "<object name>"?]` + Body `[Consequence + item count if >1]` + Buttons `[<Verb> <object>]` and `[Cancel]`.
- **Form Validation Error:** `[What needs fixing in plain English]` placed directly under the input (e.g., `"Enter a date as DD/MM/YYYY"`, `"Choose a password with at least 8 characters"`).

## 4. Clichés to replace on sight

| Avoid | Replace with |
|---|---|
| `"Oops!"`, `"Uh oh!"`, `"Whoops"` | Direct statement of what failed |
| `"Something went wrong"` | Name the failed action/resource + next step |
| `"Please try again later"` (no action) | `"Check your connection and try again"` + `Try again` button |
| `"Successfully saved"` / `"Done!"` | `"Changes saved"` / `"Project created"` |
| `"Are you sure?"` + `"Yes"` / `"No"` | `"Delete 'Draft v2'?"` + `"Delete draft"` / `"Cancel"` |
| `"Click here"` / bare `"Learn more"` | `"Read export guide"` / `"Learn more about roles"` |
| `"Invalid input"` / `"Invalid email"` | `"Enter an email address like name@company.com"` |
| `"Please"` in routine buttons/errors | Cut it and start with the action verb |
| `"N/A"` or `"null"` in user-facing cards | Neutral dash `—`, clear label (`"No bio added"`), or collapsed row |

## 5. Ready-to-use stress test fixtures

Copy realistic, concrete test data into the stress states (`S10`–`S14`) so designers and developers test real breakage instead of tidy dummy names:

- **40-character name:** `Alexandria Featherstone-Montague-Vaughan` (40 chars) or `Dr. Chandrasekhar Venkatasubramanian Jr.` (40 chars)
- **Long unbroken email / handle / ID:** `alexandria.featherstone.montague@enterprise-workspace.co.uk` (59 chars) / `ws_01J9X8K7M6N5P4Q3R2S1T0UVWXYZ` (31 chars)
- **Long card/page title (90 chars):** `Q4 Enterprise Billing Migration & Multi-Region Compliance Rollout Checklist (Draft v3, EU)`
- **Missing avatar fallback pair:** Name `Samira Patel` -> Initials `SP`; no name -> generic user silhouette glyph
- **Scale extremes:**
  - `1` item: `1 member` (singular; zero plural `s` bug)
  - `1,000+` items: `1,248 members`, `Page 1 of 50`, unread counter badge `99+` (when space-constrained)
- **Translation expansion test strings** *(adapt to the mockup's actual buttons/tabs)*. Plan for about +35% on sentences; short labels grow much more, as these real pairs show:
  - `"Save"` (4) -> `"Speichern"` (9, +125%) / French `"Enregistrer"` (11, +175%)
  - `"Save changes"` (12) -> `"Änderungen speichern"` (20, +67%)
  - `"Settings"` (8) -> `"Einstellungen"` (13, +62%)
  - `"Invite member"` (13) -> `"Mitglied einladen"` (17, +31%)
  - `"No matching results found"` (25) -> `"Keine passenden Ergebnisse gefunden"` (35, +40%)
- **Message formatting rule for engineers:** Write full-sentence ICU strings with placeholders (`"{count, plural, one {# item} other {# items}}"`) rather than string concatenation around numbers, and note `Intl.NumberFormat` / `Intl.DateTimeFormat` for numbers and dates.
