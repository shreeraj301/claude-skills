# Text rubric

Classify the line as heading, navigation, control label, error/status/warning/success, data, legal, or supporting copy. Only the last category is in scope. Keep a line that helps users place themselves, decide what to do, predict Back, or act safely. A format, limit, consequence, time estimate, or necessary unit earns its place.

| Example | Decision |
| --- | --- |
| PROJECTS above a Projects heading | W4.1: cut repeated eyebrow |
| “Manage your invoices” below Invoices with no new information | W4.1: cut paraphrase |
| “Clicking this button creates a new project” beside New project | W4.2: cut repeated action |
| “Type a name to filter” beneath a clearly labelled Name filter | W4.2: cut unless it conveys behavior not evident |
| “Welcome back! Let’s get things done.” | W4.3: cut filler |
| “Great job staying organised!” on a routine listing | W4.3: cut empty praise |
| “Click a column heading to sort” when controls already show sort | W4.4: cut redundant instruction |
| “DD/MM/YYYY” | Keep format |
| “Max 5 MB” | Keep limit |
| “This deletes 3 files” | Keep consequence |
| “Approval link expires in 2 days” | Keep timing and consequence |
| “Payment could not be sent” | Keep actual status/error |

The detector only proposes candidates. Review heading and control context; use the 50% non-stop-word overlap threshold as evidence, not as the only way to detect paraphrases. Quote the exact line and rule. Reject removal if it changes an accessible name, control description, status content, data, legal language, or necessary instructions. If a separate visual duplicate goes away, verify the accessible name/description is unchanged. Proposed deletions are not counted as applied deletions.
