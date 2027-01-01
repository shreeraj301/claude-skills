---
name: task-probe
description: "Audits usability test task scenarios for UI label leaks, step-by-step spoon-feeding, bundled goals, leading hints, and missing pass/fail criteria. Use before running usability sessions."
license: CC-BY-NC-4.0
metadata:
  author: "Shreeraj Narwade (https://shreerajnarwade.com)"
  version: "1.0.0"
---

# task-probe

Audit a usability test script before running sessions so tasks measure real findability and comprehension instead of word-search obedience. Run a deterministic local checker to catch UI label leaks, spoon-fed steps, bundled goals, leading hints, and missing pass/fail rubrics, then rewrite every flawed task into a realistic, goal-driven scenario.

Skill by Shreeraj Narwade, shreerajnarwade.com

## When to use

- Reviewing a draft usability test script or unmoderated test plan before recruiting participants.
- Checking whether task wording accidentally quotes button names, menu labels, or navigation paths from the UI.
- Turning bare feature checklists ("test export", "test permissions") into realistic user scenarios with observable pass/partial/fail criteria.

## Workflow

Follow these steps in order. Do not modify the user's original script file.

### Step 1: Collect UI labels and run the task auditor

1. If the user provides a prototype screen, navigation list, or component inventory alongside the test script, list exact UI labels under a `UI Labels:` header in a temporary copy (never alter the original).
2. Run the deterministic auditor:
   ```bash
   python3 scripts/audit_tasks.py <path-to-script>
   ```
3. Inspect the JSON findings. Every `hard` finding identifies a concrete validity flaw (`UI_LABEL_LEAK`, `STEP_BY_STEP_SPOONFEED`, `LEADING_OUTCOME_HINT`, `BUNDLED_MULTI_GOAL`, `MISSING_SUCCESS_CRITERIA`).

**Done when:** You have the auditor's JSON output with every flagged task and rule ID.

### Step 2: Check study-level realism and task independence

Inspect every task beyond what the script checks (see `references/rules.md`):

1. **Task order contamination:** Does Task 1 accidentally teach the participant where to look for Task 2? Flag tasks that should be counterbalanced or reordered.
2. **Realistic motivation:** Does the scenario give a plausible user situation and data (for example, a specific name, date, or budget) without turning into a wall of text?
3. **Observable rubric:** Can two observers agree on Pass, Pass with difficulty, or Fail without guessing what the participant "understood"?
4. **Neutral follow-up probes:** Are post-task probes non-leading ("What did you expect to happen there?" instead of "Was that button hard to see?")?

**Done when:** Every task has been audited for both script-level defects and study-level validity.

### Step 3: Rewrite every flawed task

For each flagged task, write a clean replacement containing four exact parts:

- **Scenario prompt (read to participant):** 2 to 3 sentences, goal-oriented, zero UI button/menu names, zero imperative UI verbs ("click", "tap", "select", "navigate to").
- **Start state (moderator only):** Exact URL, screen, or seeded test account state.
- **Success rubric:** Concrete observable Pass, Partial, and Fail criteria plus a time cap or give-up rule.
- **Neutral follow-up probes:** 1 to 2 open prompts to ask only after the participant finishes or stops.

**Done when:** Every flagged task has a drop-in rewrite and bundled tasks are split into independent single-goal tasks.

### Step 4: Deliver the audit report

Output a structured Markdown report with:

1. **Summary table:** Tasks audited, hard defects by rule, and readiness verdict ("Ready to run" only when hard defects = 0).
2. **Task-by-task audit:** Original task text, rule IDs triggered, why the flaw invalidates usability findings, and the clean rewrite.
3. **Ready-to-run revised script:** The complete clean script with start states, rubrics, and neutral probes.
4. **Limits note:** State that static task auditing catches wording leaks and rubric gaps, but cannot verify prototype dead-ends or broken test data; recommend one dry-run pilot session.

**Done when:** The user has both the audit findings and a clean, ready-to-run usability test script, and the original file is untouched.

## References

- `references/rules.md`: Rule definitions, lookalike exceptions, and scenario rewrite patterns.
- `scripts/audit_tasks.py`: Deterministic Python standard-library usability task auditor.
