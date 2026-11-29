# Drift Guard Report Template

Deliver findings in this structure.

**Verdict rules** (first match wins; Suppressed items never count):
1. `High Drift`: any Misuse — Extend Existing or Pattern Non-Reuse finding, or more than 5 Drop-in Fix findings.
2. `Needs Design Review`: any New Pattern Candidate.
3. `Minor Drift`: 1–5 Drop-in Fix findings and nothing else.
4. `Clean`: no findings in any bucket.

Two runs on the same diff must reach the same verdict. If a finding's bucket is uncertain, say so in the Decision Queue rather than changing the verdict rule. Omit empty bucket sections so clean areas stay quiet. Never assign an arbitrary numeric score out of 100; lead with concrete triage counts and the decision queue.

```markdown
## Drift Guard Verdict: [Clean | Minor Drift | Needs Design Review | High Drift]

[1–2 concise sentences stating scope reviewed, total findings by bucket (e.g., 4 drop-in misuses, 1 component extension, 1 pattern non-reuse, 1 new pattern candidate), and the single highest-leverage action before merge.]

## Checked Scope & System Baseline
- **Target:** [Git diff `main...HEAD` (X UI files) | Screen `src/app/...` | Pasted snippet]
- **Stack & Libraries:** [e.g., Tailwind v4 (`@theme`), CSS custom properties, shadcn/ui (`@/components/ui`)]
- **Token Sources:** [Exact paths read]
- **Existing Primitives Checked:** [Key components inspected, e.g., `Button`, `Badge`, `Dialog`, `FormField`, `PageHeader`]
- **Peer Screens Compared:** [1–3 paths, e.g., `src/app/settings/profile/page.tsx`]
- **Scan Method:** [`<skill-dir>/scripts/drift_scan.py` + manual structural review | Manual fallback]

## Decision Queue: New Pattern or Misuse?

| # | Item | Location | Triage | System Match / Decision Needed |
|---|---|---|---|---|
| 1 | Hardcoded primary hex `#2563eb` | `BillingPage.tsx:42` | Misuse (Drop-in Fix) | Use `bg-primary` (`--color-primary`) |
| 2 | `StatusPill` local component | `BillingPage.tsx:88` | Misuse (Extend Existing) | Replace with `Badge` (`components/ui/badge.tsx`); add `warning` variant if needed |
| 3 | Hand-rolled `<form>` error text | `BillingPage.tsx:119` | Pattern Non-Reuse | Match `FormField` pattern from `settings/profile/page.tsx:54` |
| 4 | `UsageBreakdownDrawer` | `UsageBreakdownDrawer.tsx:1` | New Pattern Candidate | Decide: promote to `components/ui/` + tokenize drawer width, or replace with existing `Sheet` |

## Findings by Triage Bucket

### Misuse — Drop-in Fix
- **`file:line`** — `[offending code snippet]`
  - **Existing system match:** `[token or component path + exact value]`
  - **Fix:** `[exact replacement]`

### Misuse — Extend Existing
- **`file:line`** — `[duplicate or forked component]`
  - **Existing primitive:** `[path + current variants/props]`
  - **Why it drifted:** `[missing variant/size/slot]`
  - **Fix:** `[extend shared component and replace local copy]`

### Pattern Non-Reuse
- **`file:line`** — `[divergent screen pattern]`
  - **Peer screen precedent:** `[peer file:line + composite component used]`
  - **Fix:** `[align layout/error/empty state with shared pattern]`

### New Pattern Candidates (Needs Design Review)
- **`file:line`** — `[new component, layout, or unrepresented token need]`
  - **Gap:** `[why no existing token/primitive/pattern covers it]`
  - **Design decision:** `[Promote & tokenize X, OR simplify using Y]`

## Suppressed & Not Assessed
- **Suppressed exceptions:** [Count + brief reason, e.g., 3 SVG icon strokes, 1 `var(--...)` arbitrary value]
- **Not assessed / Partial:** [Anything unparsed or unavailable, e.g., dynamic runtime theme helpers in `theme.ts`, visual contrast/rendered layout]
```

## Report Rules
- Every claim about an existing token, component, or peer screen must cite the exact file and line (or symbol) you directly observed.
- Never invent a component or token that was not read in the repository.
- Keep snippets short (one line or key prop/class list).
- If the verdict is `Clean`, state clearly what was checked and confirm zero token, duplicate-component, or pattern-reuse drift was found.
