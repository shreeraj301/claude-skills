---
name: drift-triage
description: "Checks a PR, diff or new screen against the codebase's design tokens, components and peer screens, and sorts drift into misuse or new pattern. Use when reviewing AI-built or vibe-coded UI."
license: CC-BY-NC-4.0
metadata:
  author: "Shreeraj Narwade (https://shreerajnarwade.com)"
  version: "1.0.1"
---

# Drift Triage

Audit new screens, components, and pull requests against the product's existing design system so AI-generated or rushed UI drift gets caught before merge without needing a Figma file or mockup.

Run read-only by default: deliver the triage report first, and edit product code only if the user explicitly asks to apply fixes. Every token, component, and peer screen you cite must come from files or tool output directly inspected in this session.

## 1. Pin the target scope

Identify what to audit in this order:
1. **Git / PR diff** (default inside a git repo with branch or working changes): resolve the diff against the base ref (for example `main...HEAD`, staged changes, or working tree) so pre-existing legacy drift is separated from new changes.
2. **Screen or directory paths:** use the explicit route, component, or directory paths the user named.
3. **Pasted snippet mode:** if no repository is mounted, inspect the pasted code alongside whatever token/component files the user supplies (or ask once for missing token/component context).

Confirm the target scope contains at least one UI, style, or markup file before continuing.

*Done when:* target mode, exact diff base or file paths, and non-empty UI changes are pinned.

## 2. Build the system baseline

Map the existing design system before judging any target file:
1. When shell execution is available, run [`scripts/drift_scan.py`](scripts/drift_scan.py) from the **project root** to extract the codebase inventory. `<skill-dir>` is the folder containing this SKILL.md; call the script by its full path so `--root .` means the project, not the skill:
   ```bash
   python "<skill-dir>/scripts/drift_scan.py" --root . --inventory --format json
   ```
   The script needs only Python 3.9+. If it prints `drift_scan: error: ...`, follow the message (wrong `--root`, not a git repo, or a missing path) instead of guessing.
2. Read [`references/STACK-DETECTION.md`](references/STACK-DETECTION.md) to handle any stack marked `partial` (for example computed JS Tailwind presets, CSS-in-JS themes, or monorepo packages), or to build the inventory manually when Python cannot run.
3. Capture four baseline facts:
   - **Token map:** colors, spacing, typography, radius, and shadows across CSS vars, Tailwind v3/v4 (`@theme`), SCSS, CSS-in-JS, or JSON tokens, plus optional `.drifttriage.json` rules.
   - **Reusable primitive catalog:** shared UI components (`components/ui/`, `primitives/`, workspace UI packages) and wrapped third-party libraries (Radix/shadcn, MUI, Chakra, AntD, Mantine).
   - **Tailwind palette policy:** when custom semantic color tokens exist without `.drifttriage.json` overriding it, treat raw Tailwind default palette classes (`bg-blue-500`, `text-gray-600`) as off-system drift. The scanner resolves each palette class to its hex value (a project token that redefines the step, such as `--color-blue-600` in `@theme`, wins; otherwise Tailwind's v3 or v4 default, matching the detected stack) and reports the nearest semantic token, so `bg-blue-600` can map to `--color-primary` when the values match.
   - **Peer screens:** read 2–3 existing screens performing a comparable job (list, form/settings, detail, or modal flow) to anchor composite patterns.

*Done when:* token map, primitive catalog, palette policy, and peer-screen baselines are in context, with any unparsed sources explicitly marked partial.

## 3. Scan across all three drift axes

1. When shell execution is available, scan the target scope against the baseline:
   ```bash
   python "<skill-dir>/scripts/drift_scan.py" --root . --check --diff main...HEAD --format json
   ```
   (Substitute `--paths <file ...>` when checking specific files or directories instead of a git diff, or when the project is not a git repo. Paths are relative to `--root`.) Files being checked are left out of `peerScreens`, so never cite a changed file as its own precedent.
2. Pair scanner candidates with direct structural reading across all three axes:
   - **Token drift:** hand-coded colors (`#hex`, `rgb`, `hsl`, `oklch`), raw spacing/sizing/radius/shadow/font values, inline `style={{...}}`, non-token Tailwind arbitrary values (`p-[17px]` vs allowed `p-[var(--gap)]`), and off-system palette utilities.
   - **Component duplication:** newly added components or local inline markup blocks recreating an existing primitive (`StatusPill` vs `Badge`, hand-rolled `<button>` or fixed backdrop vs `Button`/`Dialog`, or copy-pasted components forked for one variant).
   - **Pattern non-reuse:** page headers, form field wrappers + inline error blocks, toolbars, empty/loading/error states, or confirmation flows diverging from peer screens or shared composite components.

*Done when:* every candidate drift site has an exact `file:line` citation and verified system counterpart (or confirmed absence of one).

## 4. Triage: "New pattern or misuse of an existing one?"

Read [`references/CLASSIFICATION-RUBRIC.md`](references/CLASSIFICATION-RUBRIC.md) and classify every candidate into one bucket:
- **Misuse: Drop-in Fix:** an exact or near-match token, shared primitive, or pattern already handles this case.
- **Misuse: Extend Existing:** a shared primitive fits the role but lacks one variant, size, or slot, causing a duplicate or call-site style hack.
- **Pattern Non-Reuse:** a recurring multi-part flow diverged from peer screens and shared composite components.
- **New Pattern Candidate (Needs Design Review):** genuinely novel UI concept, unrepresented token role, or new layout pattern not present anywhere in the system; frame the concrete *promote + tokenize vs simplify* choice for the UX lead.
- **Suppressed / Intentional Exception:** SVG/icon paths, chart/data-viz configs, token definition files, `var(--...)` wrappers, `0`/`1px` hairlines, or `drift-triage-ignore` comments.

Verify every cited replacement token, component path, and peer screen exists before writing the report.

*Done when:* every candidate passes false-positive guardrails and sits in one verified triage bucket.

## 5. Deliver the drift report

Format the response using [`references/REPORT-TEMPLATE.md`](references/REPORT-TEMPLATE.md):
- Start with the **Verdict** and counts per bucket. Pick the verdict with the first rule that matches, top to bottom (Suppressed items never count):
  1. **High Drift:** any *Misuse: Extend Existing* or *Pattern Non-Reuse* finding, or more than 5 *Drop-in Fix* findings.
  2. **Needs Design Review:** any *New Pattern Candidate*.
  3. **Minor Drift:** 1–5 *Drop-in Fix* findings and nothing else.
  4. **Clean:** no findings in any bucket.
  A High Drift report still lists every New Pattern Candidate in the Decision Queue.
- Present the **Decision Queue** table answering *"New pattern or misuse of an existing one?"* at a glance.
- Group actionable details by triage bucket with `file:line`, compact code snippets, and concrete swaps or design-system questions.
- End with **Suppressed & Not Assessed** so uninspected runtime styles stay transparent.

---

Licensed under [CC BY-NC 4.0](LICENSE). Skill by Shreeraj Narwade, shreerajnarwade.com. See [NOTICE](NOTICE).
