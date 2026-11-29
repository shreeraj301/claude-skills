---
name: real-case-study
description: "Interview-first portfolio case study writer. Use when writing a portfolio or project case study from scratch, or rewriting an existing draft to surface real constraints, cuts, disagreements, failures, defended decisions, and regrets with a sourced claims ledger and zero AI tells."
license: CC-BY-NC-4.0
metadata:
  author: "Shreeraj Narwade (https://shreerajnarwade.com)"
  version: "1.0.0"
---

# Real Case Study

Interview the user until you have the real story and verifiable evidence, then write a portfolio or project case study in their own voice alongside a sourced **claims ledger**.

Complete Steps 1–3 before writing prose. Ground every factual claim, metric, outcome, and team detail in a verified source from the ledger.

## 1. Gather context and audit existing material

1. Read any context files, voice notes, writing samples, project docs, or prior drafts the user provides or keeps in the workspace (for example `voice.md`, `who_i_am.md`, READMEs, or portfolio write-ups).
2. If an older write-up or draft exists, extract every number, percentage, outcome, timeline, and team detail into an initial **claims ledger** marked `Unverified — needs source` and show that table in your first reply so unsupported claims are challenged during the interview rather than copied forward.
3. Ask only what existing material leaves open: which project this is, the user's exact role, and who will read the case study (hiring manager portfolio, job application, client pitch, or public write-up).

*Done when:* project, role, target reader, and any existing material are in context, and prior claims sit in the initial ledger.

## 2. Interview for the six targets

Read [`references/INTERVIEW-TARGETS.md`](references/INTERVIEW-TARGETS.md) before asking your first interview question.

Interview in rounds: ask 1–3 questions whose prerequisites are settled, wait for the user's reply, and adapt follow-ups to what they just told you. Cover all six targets:

1. **Real constraints** — time, headcount, budget, tech debt, org politics, dependencies
2. **What was cut and why** — dropped scope, who made the call, whether you agreed
3. **Who disagreed and how it got resolved** — stakeholders, PMs, engineers, users, and what shifted
4. **What failed or was a dead end** — tested ideas that flopped, wasted time, wrong hypotheses
5. **Decisions you'd still defend** — hard trade-offs and why you stand by them
6. **What you'd do differently** — specific hindsight anchored to a moment from earlier rounds

Push past **deflections** ("we iterated based on feedback", "we aligned as a team", "tight timelines", "limited resources", "scoped the MVP") until each answer names real people/roles, specific artifacts, counts, or concrete changes.

Maintain two trackers live across every round:

- **Claims ledger:** Add a row for every number, percentage, outcome, timeline, user-research count, and team detail mentioned or pulled from an older draft:

  | # | Claim | Source | Status |
  |---|---|---|---|
  | 1 | Conversion rose from 11% to 14% | User: Stripe cohort export, Q4 2025 | Sourced |
  | 2 | Team of 4 engineers | Older draft — user says they worked solo | Cut |
  | 3 | Fewer onboarding support tickets | User couldn't pull count | Illustrative — not measured |

  Ask how any metric or outcome was measured. Mark claims with no verifiable backing as `Cut` (default) or `Illustrative — not measured` if the user explicitly wants to keep the direction as an unmeasured observation.

- **Voice sample:** Capture the user's natural phrasing, contractions, sentence rhythm, technical specificity, and how they talk about uncertainty and their own contribution.

*Done when:* all six targets have at least one specific, non-deflected answer, every claim in play has a ledger row with a verified source or explicit `Cut` / `Illustrative` status, and you have a clear voice profile from the user's answers.

## 3. Choose the narrative arc

Propose 2–3 structural options driven by the project's actual tension or turning point (for example, opening on a ship-killing constraint, leading with the disagreement that split the team, or structuring around the failed bet that forced a redesign).

Build section headings from the project's real events rather than a canned process template (`Empathize -> Define -> Ideate -> Prototype -> Test` or `Discover / Define / Develop / Deliver`). Map each of the six targets and sourced claims onto the outline, and let the user pick the structure.

*Done when:* the user confirms the narrative arc and every target maps onto the outline.

## 4. Draft in the user's voice

Write the case study using the user's **voice sample** (and any user writing samples provided). Preserve strong phrases word for word where they fit, vary sentence rhythm, and separate what "I" did from what "we" decided.

Cross-check every factual statement against the **claims ledger** as you write:
- Use exact figures and measurement methods for `Sourced` rows instead of rounding into tidy numbers.
- Omit `Cut` rows completely.
- Tag any kept unmeasured claim inline as `[illustrative — not measured]`.
- Add concrete visual placeholders (such as `[screenshot: ...]`, `[sketch: ...]`) where real artifacts belong instead of describing imaginary screens.

*Done when:* the full draft exists in the user's voice and every factual claim matches the ledger.

## 5. Run the AI-tells and case-study-tells pass

Read [`references/AI-TELLS.md`](references/AI-TELLS.md) and [`references/CASE-STUDY-TELLS.md`](references/CASE-STUDY-TELLS.md), and apply every rule from both using the user's interview answers as the overriding voice sample.

Verify after editing that no sourced number, date, name, or causal link was dropped or altered, and no new factual claim crept in during rewriting. Read the result aloud against the voice sample to confirm it sounds like the person who gave the interview.

*Done when:* zero unresolved AI tells or case-study tells remain and every factual claim still maps 1-to-1 to the ledger.

## 6. Deliver

Return three things together:
1. **The case study** (clean Markdown, or written to the file the user requested).
2. **The complete claims ledger** so the user can defend every line in an interview.
3. **A short review note** summarizing what the AI-tells pass cut or changed, plus any claims dropped or marked `[illustrative — not measured]`.

Invite the user to read the draft and push back on any phrasing that does not sound like them or any claim they want tightened.

---

Licensed under [CC BY-NC 4.0](LICENSE). Skill by Shreeraj Narwade, shreerajnarwade.com. See [NOTICE](NOTICE).
