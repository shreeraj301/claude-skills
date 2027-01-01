# copy-lint rules and anatomy

Reference guide for `copy-lint`.

## Hard defect rules (detected by `scripts/scan_copy.py`)

| Rule ID | What it catches | Example bad string | Better rewrite |
| --- | --- | --- | --- |
| `DEAD_END_ERROR` | Generic errors with no cause or next action | "Something went wrong." / "Invalid input." | "We could not save your invoice. Check your internet connection and try again." |
| `USER_BLAME` | Hostile phrasing that faults the user | "You failed to enter a valid email." | "Enter an email address with an @ symbol, like name@company.com." |
| `RAW_TECH_LEAK` | Stack traces, exception names, HTTP/SQL codes | "Error 500: ECONNREFUSED" | "Our servers are not responding right now. Try again in a few minutes." |
| `VAGUE_CTA` | Non-specific buttons/links or ambiguous destructive labels | "Click here" / "Submit" / "OK" | "Download invoice PDF" / "Delete workspace" |
| `PLACEHOLDER_BROKEN` | Unclosed template variables or `word(s)` plural hacks | "Deleted {count item(s)" | "Deleted {count} items" (with singular/plural keys) |
| `VOICE_TERM_DRIFT` | Banned term from the provided glossary JSON | "Utilize your account" (when glossary bans "utilize") | "Use your account" |

## Advisory rules

| Rule ID | What it catches |
| --- | --- |
| `JARGON_FILLER` | Hollow apologies or corporate filler ("We apologize for the inconvenience", "Please be advised", "Kindly note", "Seamlessly"). |

## 3-part error anatomy

Every error message should answer three questions in 1 to 2 short sentences:

1. **What happened** in plain words ("Your card was declined" or "Could not upload report.pdf").
2. **Why** if known and safe to share ("The file is 18 MB, and the limit is 10 MB").
3. **What to do next** ("Compress the file or split it into two parts, then upload again").

## Default voice card (when no guide is supplied)

- **Tone:** Calm, direct, helpful. Never scolding, never overly chirpy.
- **Formality:** Everyday English. Contractions ("can't", "didn't") are fine.
- **Punctuation:** One period per sentence. No exclamation marks in error messages.
- **Buttons:** 1 to 3 words, sentence case, Verb + Object ("Save draft", "Remove member").

## Glossary JSON format

Optional `--glossary` file accepted by `scripts/scan_copy.py`:

```json
{
  "banned": {
    "utilize": "use",
    "in order to": "to",
    "sign in to": "log in to"
  }
}
```
