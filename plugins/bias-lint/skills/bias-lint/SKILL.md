---
name: bias-lint
description: "Audits UX surveys, participant screeners, and interview guides for leading phrasing, hypotheticals, double-barreled items, screener giveaways, and broken scales. Use before fielding research."
license: CC-BY-NC-4.0
metadata:
  author: "Shreeraj Narwade (https://shreerajnarwade.com)"
  version: "1.0.0"
---

# bias-lint

Audit a UX survey, participant screener, or interview guide before it reaches users. Catch biased wording, screener giveaways, and broken response scales with a deterministic local linter, then rewrite every flagged item into a neutral, behavior-anchored question.

Skill by Shreeraj Narwade, shreerajnarwade.com

## When to use

- Reviewing a draft UX survey, questionnaire, or NPS/CSAT follow-up before sending it out.
- Checking a recruitment screener so professional test-takers cannot guess the right answer.
- Reviewing a user interview discussion guide for leading, hypothetical, or closed yes/no questions.

## Workflow

Follow these steps in order. Do not modify the user's original instrument file.

### Step 1: Identify instrument sections and run the linter

1. Determine which sections the input contains: `Screener`, `Interview Guide`, or `Survey`. If the user pasted text inline without saving a file, write a temporary copy in a scratch path or parse the exact questions without altering the source.
2. Run the deterministic linter:
   ```bash
   python3 scripts/lint_questions.py <path-to-instrument>
   ```
3. Read the JSON output. Every `hard` finding identifies a concrete defect (`LEADING_PHRASING`, `HYPOTHETICAL_SPECULATION`, `DOUBLE_BARRELED`, `SCREENER_GIVEAWAY`, `IMBALANCED_SCALE`, `OVERLAPPING_RANGE`, `CLOSED_INTERVIEW_TRAP`).

**Done when:** You have the linter's JSON findings and know the exact line and rule for each defect.

### Step 2: Run the semantic judgment pass

The script catches structural and lexical patterns. You must also inspect every question for subtler bias that regexes miss (see `references/rules.md`):

1. **Order and priming effects:** Does an earlier question mention your brand, feature name, or pain point before an unprompted recall question?
2. **Jargon and internal terms:** Does a question use company-internal names users do not recognize?
3. **Missing opt-outs:** Does a required survey item lack "Not applicable", "I don't remember", or "Prefer not to answer" where needed?
4. **Construct mismatch:** Does each question actually answer one of the stated research goals, or is it "nice to know" filler?

**Done when:** Every item has been checked by both the script and your semantic pass, with zero unreviewed items.

### Step 3: Rewrite every flagged item

For each flagged item, produce a drop-in replacement that fixes the defect without losing the research intent. Leave items that pass both the linter and semantic review verbatim; do not rewrite, split, or add unrequested questions:

- **Leading -> Neutral bipolar:** Replace "How easy was X?" with "How easy or difficult was X?" or "Walk me through what happened when you tried X."
- **Hypothetical -> Past behavior:** Replace "Would you pay for X?" with "Tell me about the last time you solved this problem. What did you use, and what did it cost?"
- **Double-barreled -> Split:** Break into two separate items, one construct per question.
- **Screener giveaway -> Multi-select with decoys:** Replace "Do you use Figma? (Yes/No)" with "Which of these tools have you used for work in the past 30 days? (Select all that apply)" with 5+ plausible options including decoys and "None of the above".
- **Imbalanced scale -> Symmetric scale:** Use equal positive and negative poles with a clear midpoint (for example, 5-point Very difficult to Very easy).
- **Overlapping range -> Mutually exclusive buckets:** Fix boundary collisions (for example, `0`, `1-2`, `3-5`, `6-10`, `11+`).
- **Closed interview trap -> Open recall:** Replace "Did you like the dashboard?" with "Walk me through the last time you checked the dashboard. What were you looking for?"

**Done when:** Every flagged item has an exact original quote, the rule triggered, a plain-English reason, and a concrete replacement ready to paste.

### Step 4: Deliver the audit report

Output a structured Markdown report with:

1. **Summary table:** Total items audited, hard defects found (by rule), semantic flags, and pass/fail readiness verdict ("Ready to field" only when hard defects = 0).
2. **Line-by-line findings and rewrites:** Grouped by section (`Screener`, `Interview Guide`, `Survey`). Show original text, rule ID, why it skews data, and the clean rewrite.
3. **Clean revised instrument:** A complete, copy-paste-ready version of the fixed screener, guide, or survey.
4. **Limits note:** State that automated linting plus review reduces wording bias, but does not replace a pilot run with 1 or 2 real participants.

**Done when:** The user has both the itemized audit and a clean, ready-to-field instrument, and the original file is untouched.

## References

- `references/rules.md`: Rule definitions, lookalike exceptions, and rewrite patterns.
- `scripts/lint_questions.py`: Deterministic Python standard-library linter.
