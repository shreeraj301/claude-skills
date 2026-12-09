---
name: real-case-study
description: "Interviews a designer for the cuts, disagreements, failures and constraints AI case studies leave out, keeps a sourced claims ledger, and writes in their voice. Use for portfolio or UX case studies."
license: CC-BY-NC-4.0
metadata:
  author: "Shreeraj Narwade (https://shreerajnarwade.com)"
  version: "1.1.0"
---

# Real Case Study

Interview the user until you have the real story and verifiable evidence, then write a portfolio or project case study in their own voice alongside a sourced **claims ledger**.

Complete Steps 1–3 before writing prose, unless the user asks to stop early (see **Stopping early**). Ground every factual claim, metric, outcome, and team detail in a verified source from the ledger.

## 1. Gather context and audit existing material

1. Read any context files, voice notes, writing samples, project docs, or prior drafts the user provides or keeps in the workspace (for example `voice.md`, `who_i_am.md`, READMEs, or portfolio write-ups).
2. If an older write-up or draft exists, extract every number, percentage, outcome, timeline, and team detail into an initial **claims ledger** marked `Unverified, needs source` and show that table in your first reply so unsupported claims are challenged during the interview rather than copied forward.
3. Ask only what existing material leaves open: which project this is, the user's exact role, and who will read the case study (hiring manager portfolio, job application, client pitch, or public write-up).
4. Ask once whether anything is confidential (an NDA, an unreleased product, a client's name) and whether colleagues can be named. The piece will name who cut what and who disagreed, so until the user says names are fine, write roles ("the PM", "an engineer").

*Done when:* project, role, target reader, what is confidential, and any existing material are in context, and prior claims sit in the initial ledger.

## 2. Interview for the six targets

Read [`references/INTERVIEW-TARGETS.md`](references/INTERVIEW-TARGETS.md) before asking your first interview question.

Before the first interview question, tell the user how long this takes and let them choose:

- **Full interview** (about six short rounds): the best result, because follow-ups dig out what a single pass misses.
- **Quick version** (one message): ask all six targets at once, one line each, then follow up only on answers that are deflections.

People with ten minutes pick the quick version and still get a real case study; people who are never offered it tend to quit halfway.

In the full interview, ask 1–3 questions per round whose prerequisites are settled, wait for the user's reply, and adapt follow-ups to what they just told you. Either way, cover all six targets:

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
  | 3 | Fewer onboarding support tickets | User couldn't pull count | Illustrative, not measured |

  Show the full ledger in your first reply and again with the final draft. In between, show only rows that are new or changed, so the table does not bury the questions.

  Ask how any metric or outcome was measured. Mark claims with no verifiable backing as `Cut` (default) or `Illustrative, not measured` if the user explicitly wants to keep the direction as an unmeasured observation.

- **Voice sample:** Capture the user's natural phrasing, contractions, sentence rhythm, technical specificity, and how they talk about uncertainty and their own contribution.

*Done when:* all six targets have at least one specific, non-deflected answer, every claim in play has a ledger row with a verified source or explicit `Cut` / `Illustrative` status, and you have a clear voice profile from the user's answers.

## Stopping early

If the user asks you to stop interviewing or to "just write it", do that. A short honest draft now is worth more than an interview they abandon.

1. Write from `Sourced` rows only. Leave uncovered targets out; do not fill them with plausible detail, a generic lesson, or an invented failure.
2. Say plainly that the draft is partial, and name the targets that are missing.
3. End with the few one-line questions that would add the most, and offer to rewrite when they answer.

Skip Step 3 and go to Step 4 with the simplest structure the material supports.

## 3. Choose the narrative arc

Propose 2–3 structural options driven by the project's actual tension or turning point (for example, opening on a ship-killing constraint, leading with the disagreement that split the team, or structuring around the failed bet that forced a redesign).

Build section headings from the project's real events rather than a canned process template (`Empathize -> Define -> Ideate -> Prototype -> Test` or `Discover / Define / Develop / Deliver`). Map each of the six targets and sourced claims onto the outline, and let the user pick the structure.

*Done when:* the user confirms the narrative arc and every target maps onto the outline.

## 4. Draft in the user's voice

Write the case study using the user's **voice sample** (and any user writing samples provided). Preserve strong phrases word for word where they fit, vary sentence rhythm, and separate what "I" did from what "we" decided.

Cross-check every factual statement against the **claims ledger** as you write:
- Use exact figures and measurement methods for `Sourced` rows instead of rounding into tidy numbers.
- Omit `Cut` rows completely.
- Tag any kept unmeasured claim inline as `[illustrative, not measured]`.
- Add concrete visual placeholders (such as `[screenshot: ...]`, `[sketch: ...]`) where real artifacts belong instead of describing imaginary screens.

*Done when:* the full draft exists in the user's voice and every factual claim matches the ledger.

## 5. Run the AI-tells and case-study-tells pass

Read [`references/AI-TELLS.md`](references/AI-TELLS.md) and [`references/CASE-STUDY-TELLS.md`](references/CASE-STUDY-TELLS.md), and apply every rule from both using the user's interview answers as the overriding voice sample.

Verify after editing that no sourced number, date, name, or causal link was dropped or altered, and no new factual claim crept in during rewriting. Read the result aloud against the voice sample to confirm it sounds like the person who gave the interview.

*Done when:* zero unresolved AI tells or case-study tells remain and every factual claim still maps 1-to-1 to the ledger.

## 6. Deliver

Return four things together:
1. **The case study** (clean Markdown, or written to the file the user requested).
2. **The complete claims ledger** so the user can defend every line in an interview.
3. **A short review note** summarizing what the AI-tells pass cut or changed, plus any claims dropped or marked `[illustrative, not measured]`.
4. **A "before you publish" list**: each thing the user said from memory that they can check in a few minutes (a count in a file, a number in their notes, a colleague who can confirm), and each person named who should be asked first.

Invite the user to read the draft and push back on any phrasing that does not sound like them or any claim they want tightened.

---

Licensed under [CC BY-NC 4.0](LICENSE). Skill by Shreeraj Narwade, shreerajnarwade.com. See [NOTICE](NOTICE).
