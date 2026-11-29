---
name: state-sheet
description: "Turns one Figma frame or screenshot into a sheet of every state the screen needs (loading, empty, error, offline, long text and more) with copy and a handoff table. Use before building a screen."
license: CC-BY-NC-4.0
metadata:
  author: "Shreeraj Narwade (https://shreerajnarwade.com)"
  version: "1.0.1"
---

# State Sheet

Turn one happy-path Figma frame or screen screenshot into a complete, labeled sheet of every real-world state that screen needs **before any code is written**: suggested copy, a visual Figma-page review sheet when supported, and a structured **Trigger -> What It Shows -> User Recovery** handoff matrix.

Produce the state spec and review sheet first; write application code only if the user explicitly moves to implementation later.

## 1. Read the input without stalling

1. **Screenshot or pasted image:** Inspect the layout, visual hierarchy, color/tone, visible copy, controls, and dynamic data slots directly.
2. **Figma URL (`figma.com/design/...?node-id=...`):**
   - When Figma MCP read tools (`get_design_context`, `get_metadata`, `get_screenshot`) are connected, fetch both the rendered frame image and node metadata (auto-layout, sizing, text truncation, component variants). Follow any connected Figma read prerequisite skill if present.
   - When Figma MCP is unavailable, ask the user once for an exported PNG/screenshot of the frame.
3. **Start immediately:** Do not pause for a multi-round interview. Where product policy is unstated in the picture (for example, viewer read-only vs blocked screen, or soft-delete Undo vs hard confirm), pick the safest standard UX default and tag it `[Assumption]` in **Open Design Decisions**.

*Done when:* the target frame or screenshot is inspected and any missing Figma read path has fallen back to an image.

## 2. Inventory visible screen anatomy

Before generating states, record a concise inventory grounded strictly in what appears on the screen:
- **Screen role & primary user goal**
- **Visible regions & controls** (navigation, headers, search/filters, lists/cards/tables, avatars/media, counters/badges, buttons, form inputs, tabs)
- **Dynamic data slots** (names, emails, dates, metrics, currencies, thumbnails, status pills)

Every state and line of copy must attach to an element in this inventory. Leave unshown features out.

*Done when:* every visible region, control, and dynamic data slot is listed with zero invented UI.

## 3. Select the states: 15 core, plus up to 2 conditional

Read [`references/STATE-CATALOG.md`](references/STATE-CATALOG.md) and select the full state set for this screen. The sheet always has the same shape:
- **Core set (up to 15):** evaluate canonical states `S01`–`S15` against the Step 2 inventory. Keep every one that applies. When one clearly does not fit (for example, `S11 Missing Media` on a text-only form), mark it `N/A` in one line and swap in the closest state from the **Screen-Specific Swap Pool**. If nothing in the pool fits either, leave it `N/A`; never invent a state to reach 15.
- **Conditional addenda (0–2):** add `S16` (Form & Input States) only when the screen has inputs, editors, filters, or toggles, and `S17` (Interactive Micro-States) only when it has clickable controls. Write both as compact summaries, not full state cards.

So a typical list or settings screen gets 15 core states plus 1–2 addenda (15–17 entries), and a static read-only screen may get 15 or fewer. Report the count as `<core> core + <addenda> conditional`.

*Done when:* every core slot is either a screen-grounded state or a one-line `N/A` with its reason, the applicable addenda are present, and each state has a chrome invariant and recovery path.

## 4. Author real copy and stress fixtures

Read [`references/COPY-RULES.md`](references/COPY-RULES.md) and write ready-to-paste copy for every state:
- Match the mockup's exact terminology, capitalization policy, and voice.
- Give every error/empty/offline/permission state a calm statement of what happened and an explicit recovery action (never generic filler like `"Oops!"` or `"Something went wrong"`).
- Populate stress states (`S10`–`S14`) with concrete fixtures tailored to the screen's actual slots: missing optional fields, initials/glyph fallback, a real 40-character name or unbroken string, `1` vs `1,000+` items, and translated copy (plan for about +35% on sentences; short labels such as buttons and tabs can double or more).

*Done when:* every selected state has complete copy slots and concrete stress-test text matching the screen's language.

## 5. Deliver the state sheet and handoff matrix

Read [`references/OUTPUT-FORMAT.md`](references/OUTPUT-FORMAT.md) and produce the deliverables cleanly:
1. **Markdown State Sheet + Master Handoff Matrix (always):** Output the Screen Anatomy Inventory, the `ID | Category | State | Trigger | What It Shows | Suggested Copy | User Recovery | Dev / Handoff Notes` table, per-state copy/layout blocks, and Handoff Edge Cases & Open Decisions.
2. **Visual HTML Contact Sheet (when visual/artifact rendering is available or requested):** Build a self-contained HTML board styled like a Figma canvas page with labeled miniature frames for every state and the handoff table underneath. In CLI-only codebases where no artifact viewer exists, deliver the Markdown sheet cleanly and offer to save `<screen>-state-sheet.html` rather than writing unexpected files into the repo unasked.
3. **Figma Canvas Writeback (explicit request only):** Mutate a Figma file only when the user explicitly asks to add frames to Figma and Figma write tools are available.

*Done when:* all applicable deliverables follow [`references/OUTPUT-FORMAT.md`](references/OUTPUT-FORMAT.md) and every `[Assumption]` is surfaced for design/PM sign-off.

## 6. Final grounding check

Before sending, verify:
- Every state references real regions and slots from Step 2 (zero hallucinated features).
- Every non-happy state names both what stays visible (`chrome invariant`) and how the user recovers.
- Zero banned filler phrases or placeholder strings appear in suggested copy.
- All numeric/text stress fixtures (`40-char name`, `1` vs `1,000`, translated labels, `missing avatar`) match the screen's actual layout constraints, and any character count you state is the real length of the string (count it; do not estimate).

---

Licensed under [CC BY-NC 4.0](LICENSE). Skill by Shreeraj Narwade, shreerajnarwade.com. See [NOTICE](NOTICE).
