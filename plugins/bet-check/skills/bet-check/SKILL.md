---
name: bet-check
description: "Audits feature pitches and discovery briefs for solution-first framing, uncited user claims, missing kill criteria, single-option bias, and vanity metrics. Use before deciding to build."
license: CC-BY-NC-4.0
metadata:
  author: "Shreeraj Narwade (https://shreerajnarwade.com)"
  version: "1.0.0"
---

# bet-check

Stress-test a feature pitch, PRD, or discovery decision brief before spending design or engineering weeks on it. Run a deterministic local auditor to catch missing problem framing, uncited user claims, missing kill criteria, single-option bias, and vanity metrics, then map assumptions and design the cheapest Riskiest Assumption Test (RAT).

Skill by Shreeraj Narwade, shreerajnarwade.com

## When to use

- Reviewing a feature pitch, one-pager, or PRD before committing a sprint or design cycle.
- Turning a stakeholder request ("let's build X") into an evidence-backed problem statement, options comparison, and testable assumptions.
- Checking whether a product decision has explicit kill criteria and behavioral success metrics instead of vanity numbers.

## Workflow

Follow these steps in order. Do not modify the user's original brief file.

### Step 1: Run the deterministic brief auditor

1. If the user pasted a pitch inline, write a temporary copy in a scratch path without altering any original document.
2. Run the local auditor:
   ```bash
   python3 scripts/audit_bet.py <path-to-brief>
   ```
3. Read the JSON findings. Every `hard` finding marks a decision-quality gap (`MISSING_PROBLEM_STATEMENT`, `UNCITED_USER_CLAIM`, `MISSING_KILL_CRITERIA`, `SINGLE_OPTION_BIAS`, `VANITY_METRIC_ONLY`).

**Done when:** You have the auditor's JSON findings and know which structural gaps exist in the pitch.

### Step 2: Separate facts from assumptions and rank by risk

Inspect every claim in the brief (see `references/rules.md`):

1. **Evidence tag every claim:** Mark each user or business claim as `Verified` (with source/sample size), `Weak signal` (single anecdote or stakeholder opinion), or `Unverified assumption`.
2. **Classify assumption type:** Desirability (do users want this problem solved?), Usability (can they use it?), Feasibility (can we build/maintain it?), Viability (does it move a real business outcome?).
3. **Rank on Impact vs. Evidence Confidence:** Put high-impact, low-confidence assumptions at the top. Identify the single **#1 Riskiest Assumption** that, if false, kills the entire bet.

**Done when:** You have a ranked Assumption Map and one unambiguous #1 Riskiest Assumption.

### Step 3: Design the <1-week Riskiest Assumption Test (RAT)

For the #1 Riskiest Assumption, design the smallest test that can falsify it before building the full feature:

- **Hypothesis:** "If we [action/intervention] for [specific segment], then [observable behavior] within [timeframe]."
- **Cheapest test method:** Pick the lowest-cost method that tests real behavior (concierge/manual service, fake door with honest follow-up, clickable prototype task, data log audit, or 5-user behavioral interview) rather than an opinion poll.
- **Explicit kill criteria:** State the exact quantitative or behavioral threshold that triggers a stop or pivot ("We stop or pivot if fewer than X of Y participants do Z").
- **Alternatives comparison:** Compare the proposed bet against at least two alternatives, including "Do nothing / keep current workaround" and a narrower non-code or low-code option.

**Done when:** You have a concrete, falsifiable test plan with kill criteria and at least two real alternatives.

### Step 4: Deliver the stress-test brief

Output a structured Markdown report with:

1. **Audit summary:** Hard defects found by `scripts/audit_bet.py` and a clear Go / Test-First / Stop recommendation ("Go to build" only when hard defects = 0 and core desirability assumptions have real evidence).
2. **Claim and evidence ledger:** Each major claim from the pitch, its evidence status, and what is missing.
3. **Ranked Assumption Map:** Table of assumptions sorted by risk (Impact x Uncertainty).
4. **#1 Riskiest Assumption Test (RAT):** Method, target segment, sample size, timeline (<1 week), behavioral metric, and explicit kill criteria.
5. **Alternatives table:** Proposed bet vs. narrower option vs. do nothing (effort, upside, reversible/irreversible).
6. **Limits note:** State that brief auditing checks decision rigor and evidence hygiene, not market timing or engineering estimates; real user behavior still settles the bet.

**Done when:** The user has an evidence-audited decision brief and a runnable <1-week test plan, and the original file is untouched.

## References

- `references/rules.md`: Rule definitions, lookalike exceptions, and RAT selection guide.
- `scripts/audit_bet.py`: Deterministic Python standard-library discovery brief auditor.
