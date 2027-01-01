# bet-check rules reference

## Deterministic rules (`scripts/audit_bet.py`)

| Rule ID | Severity | What it catches | Lookalike exceptions (must NOT flag) |
|---|---|---|---|
| `MISSING_PROBLEM_STATEMENT` | hard | Pitch jumps into features/solution with no Problem, User Pain, or Current Workaround section | Briefs with an explicit Problem / User Pain / Opportunity section |
| `UNCITED_USER_CLAIM` | hard | Sweeping or quantified user claims ("users want", "most users", "customers are asking for") with no source/citation | Claims with inline evidence (`[E1]`, `source:`, `n=`, `interviews`, `analytics`, `tickets`, URL) or explicitly labeled `Hypothesis:` / `Assumption:` |
| `MISSING_KILL_CRITERIA` | hard | No explicit stop, pivot, or falsification threshold before building | Briefs with `Kill criteria:`, `We are wrong if:`, `Stop if:`, or `Do not build if:` |
| `SINGLE_OPTION_BIAS` | hard | Only one solution proposed with no `Alternatives` or `Options considered` section | Briefs comparing 2+ options or explicitly evaluating "Do nothing" |
| `VANITY_METRIC_ONLY` | hard | Success metrics list only surface counts (page views, clicks, impressions, downloads, signups) with no behavioral outcome | Metrics that include retention, task completion, repeat use, problem resolution, conversion, or error reduction |

## Choosing a <1-week Riskiest Assumption Test (RAT)

1. **Desirability risk:** Run a concierge test, fake-door test with honest follow-up, or 5 past-behavior interviews checking whether users already pay or hack around the problem.
2. **Usability risk:** Test a 3-screen clickable prototype with 5 target users on unassisted tasks.
3. **Viability risk:** Check willingness to commit time, data, or budget (not "would you pay" opinion polls).
