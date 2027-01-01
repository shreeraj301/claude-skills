---
name: copy-lint
description: Audits UI microcopy and error messages for dead-end wording, user blame, raw codes, and vague labels, then rewrites them with a voice guide. Use when reviewing or fixing UI copy and error text.
license: CC-BY-NC-4.0
metadata:
  author: Shreeraj Narwade (https://shreerajnarwade.com)
  version: "1.0.0"
---

# copy-lint

Audit user-facing UI strings, error messages, empty states, and button labels against concrete UX writing rules, then rewrite failing strings using a voice guide while preserving every code placeholder verbatim.

Skill by Shreeraj Narwade, shreerajnarwade.com

## When to use

- Reviewing or fixing error messages, validation copy, empty states, confirmation dialogs, or button labels in code, JSON locale files, or copy decks.
- Auditing AI-generated or developer-written UI strings before shipping.
- Enforcing a team voice guide or banned-term glossary across interface copy.

Do not use for long-form marketing landing pages, blog posts, or portfolio case studies.

## Workflow

Read `references/rules-and-anatomy.md` for the full rule catalog, 3-part error anatomy, and voice card template.

### Step 1: Scan target copy (read-only)

1. Identify the target file or folder containing user-facing strings (locale JSON, UI components, Markdown copy table, or plain text).
2. If a voice guide or glossary file exists in the project, load it. If none exists, ask at most 3 quick questions: tone (e.g. calm, direct, warm), formality (contractions allowed or not), and any banned words. If the user does not answer, default to plain, direct, human prose with contractions.
3. Run the deterministic scanner without modifying any target files:
   ```bash
   python3 scripts/scan_copy.py <target> [--glossary <glossary.json>]
   ```
4. Done when: you have the full JSON or table of findings with rule IDs and file:line locations, and the original files are untouched.

### Step 2: Triage findings

1. Separate **hard defects** (`DEAD_END_ERROR`, `USER_BLAME`, `RAW_TECH_LEAK`, `VAGUE_CTA`, `PLACEHOLDER_BROKEN`, `VOICE_TERM_DRIFT`) from **advisory polish** (`JARGON_FILLER`).
2. Flag any string that contains interpolation placeholders (`{count}`, `%s`, `{{name}}`, `${id}`) or HTML/Markdown tags so they are locked against accidental edits.
3. Done when: every finding is categorized with its exact location and locked tokens.

### Step 3: Rewrite with strict UX anatomy

Apply these rules to every failing string:

1. **Error messages (3-part anatomy):** State (a) what happened in plain words, (b) why it happened if known without blaming the user, and (c) the exact next step the user can take. Never use dead ends like "Something went wrong" or "Invalid input".
2. **Buttons and links (verb + object):** Replace vague labels ("Click here", "Submit", "OK", "Yes") with the specific action and object (e.g. "Delete project", "Save changes", "Try again"). Destructive confirmations must name the irreversible effect.
3. **Zero user blame and zero tech leaks:** Remove words like "You failed", "You forgot", "Illegal", HTTP status codes, stack traces, and internal error codes.
4. **Placeholder and plural parity:** Preserve every variable placeholder verbatim. Replace clumsy plural hacks like `file(s)` with proper singular/plural forms or count-first phrasing.
5. **Voice alignment:** Apply the loaded voice guide and glossary terms consistently. Do not add exclamation marks, hollow apologies ("We apologize for the inconvenience"), or corporate filler.

Present rewrites in a side-by-side table: `Location | Rule | Before | After | Why`. When the user pastes a JSON locale snippet or code block, also include the complete ready-to-paste updated snippet with all keys and placeholders intact.

Done when: every hard defect has a concrete rewrite that passes the 3-part anatomy or verb+object rule and keeps all placeholders intact.

### Step 4: Verify the rewrite

1. Apply rewrites only to a copy or after the user confirms edits.
2. Re-run `python3 scripts/scan_copy.py` on the updated strings.
3. Confirm 0 hard defects remain and every placeholder from the original strings appears unchanged in the rewritten strings.
4. Done when: the verification scan reports 0 hard findings and placeholder parity is confirmed.

## Guardrails

- Never invent product capabilities or recovery paths that do not exist in the app (if a retry button does not exist, do not write "Click Retry"; ask or offer a real fallback like contacting support or checking input).
- Never alter code logic, variable names, translation keys, or interpolation syntax.
- Never overwrite user files without explicit permission.
