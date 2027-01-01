---
name: decision-log
description: Extracts and audits lightweight Design Decision Records from threads, notes, or PRs, checking rationale, rejected options, evidence, and reversal triggers. Use to document or check design decisions.
license: CC-BY-NC-4.0
metadata:
  author: Shreeraj Narwade (https://shreerajnarwade.com)
  version: "1.0.0"
---

# decision-log

Turn messy Slack threads, Figma comments, meeting notes, or PR discussions into concise, searchable Design Decision Records (DDRs) that capture what was decided, why, what was rejected, what rests on evidence vs assumptions, and when to revisit the call.

Skill by Shreeraj Narwade, shreerajnarwade.com

## When to use

- Recording why an interaction, IA, scope, or product design choice was made so teams stop re-litigating settled calls.
- Extracting structured rationale from a chat thread, design review transcript, or PR comment history.
- Auditing an existing DDR folder for missing alternatives, unverified claims, or missing reversal triggers.

Do not use for tracking ongoing visual taste preferences (use a taste journal instead), writing portfolio case studies, or giving design critique.

## Workflow

Read `references/ddr-template.md` for the DDR template, tagging rules, and checker rule IDs.

### Step 1: Isolate one decision (read-only)

1. Read the source thread, notes, or PR comments without modifying any source files.
2. Identify the single core design decision. If the source contains multiple independent decisions (e.g., navigation pattern AND pricing table layout), split them into separate DDRs so each record stays atomic and searchable.
3. Done when: you have one concrete decision statement and a clear scope.

### Step 2: Draft the DDR with all six required blocks

Write the record in Markdown using `references/ddr-template.md`:

1. **Header metadata:** `ID` (e.g. `DDR-004`), `Date` (YYYY-MM-DD), `Status` (`Proposed`, `Accepted`, `Superseded`, or `Reverted`), `Owner`, and `Scope`. If a field is missing from the source material, mark it explicitly as `[Gap: not stated in source]` rather than inventing a date, owner, or status.
2. **`## Context & Constraints`:** What user problem, technical limit, or timeline forced a call right now.
3. **`## Decision`:** One concrete paragraph stating what the team chose. Never write vague stubs like `TBD` or `TODO`; if the source lacks a required fact, list it under an explicit `[Gap: ...]` note instead of inventing details.
4. **`## Alternatives Considered`:** At least **two** distinct rejected options, each with the concrete reason it was rejected. Never invent fake strawman options; if the thread only discussed one option, say so explicitly and flag it as an open gap.
5. **`## Evidence & Assumptions`:** Tag every supporting claim as either `[Verified: <source>]` (usability test, analytics query, support ticket, engineering constraint) or `[Assumption]` (untested belief). Strip vague weasel proof ("users want", "everyone agreed", "best practice").
6. **`## Tradeoffs & Risks`:** Name at least one real downside or cost accepted by this choice.
7. **`## Revisit If`:** State a concrete, observable condition or metric that should trigger re-opening the decision (never "if needed" or "later").

Done when: all six sections are filled in plain language with zero placeholders and clear Verified vs Assumption tags.

### Step 3: Validate and optionally index

Always output the complete DDR directly in your reply first.

If you have local file and shell access, run the deterministic checker on the saved DDR file or folder:
```bash
python3 scripts/check_ddr.py <ddr-file-or-dir> [--index]
```
If you are working in chat without shell access, self-check the draft against all six rules (`MISSING_HEADER_FIELDS`, `MISSING_PROBLEM_OR_DECISION`, `INSUFFICIENT_ALTERNATIVES`, `UNGROUNDED_CLAIM`, `MISSING_TRADEOFFS`, `MISSING_REVERSAL_TRIGGER`) and list any remaining source gaps plainly.

Done when: `scripts/check_ddr.py` reports 0 hard findings.

## Guardrails

- Never fabricate research evidence, metrics, or stakeholder agreement that is not in the source material. If a belief has no source, tag it `[Assumption]`.
- Never overwrite source transcripts or chat exports.
- Keep each DDR concise (about 250 to 450 words) so engineers and future teammates actually read it.
