# bias-lint rules reference

## Deterministic rules (`scripts/lint_questions.py`)

| Rule ID | Severity | What it catches | Lookalike exceptions (must NOT flag) |
|---|---|---|---|
| `LEADING_PHRASING` | hard | Loaded adjectives, presuppositions ("how easy was", "wouldn't you agree", "why do you love/hate", "how seamless") | Balanced bipolar wording ("how easy or difficult", "satisfied or dissatisfied", "what worked well and what got in your way") |
| `HYPOTHETICAL_SPECULATION` | hard | Future-tense or speculative intent ("would you use", "would you pay", "if we built", "how often would you") | Past-behavior recall ("when was the last time you paid for", "have you ever used") or polite requests ("would you mind walking me through") |
| `DOUBLE_BARRELED` | hard | Two distinct constructs joined in one question ("fast and reliable", "clear and accurate", "pricing and support") | Bipolar scales ("easy or difficult"), fixed idioms ("pros and cons", "terms and conditions", "copy and paste"), or single named flows |
| `SCREENER_GIVEAWAY` | hard | Binary Yes/No eligibility check in a Screener section ("Do you use X? Yes/No") | Multi-select with 4+ options/decoys, or consent/scheduling logistics ("Are you available...", "Do you consent...") |
| `IMBALANCED_SCALE` | hard | Asymmetric rating scale (e.g., 3 positive + 1 negative, or missing one pole) | Symmetric 5- or 7-point scales with equal positive/negative poles |
| `OVERLAPPING_RANGE` | hard | Numeric buckets that collide on boundaries (`1-3`, `3-5`) or leave gaps (`1-2`, `4-6`) | Mutually exclusive contiguous buckets (`0`, `1-2`, `3-5`, `6+`) |
| `CLOSED_INTERVIEW_TRAP` | hard | Binary yes/no question in an Interview Guide ("Did you like...", "Was it useful...") | Open recall questions ("Tell me about...", "Walk me through..."), or closed items in a Survey section |

## Semantic pass checklist

1. **Priming / order:** Unprompted recall must come before mentioning product names or hypotheses.
2. **Internal jargon:** Replace internal feature or team names with user vocabulary.
3. **Opt-outs:** Add "Not applicable", "Don't remember", or "Prefer not to answer" on forced-choice items.
4. **Pilot check:** Recommend a 1-person dry run before fielding to catch domain-specific ambiguity.
