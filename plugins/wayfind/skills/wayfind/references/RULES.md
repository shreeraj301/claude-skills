# Rules

A screen is a route or a distinct modal/wizard state. A flow is an ordered set of agreed screen transitions. Report each rule as Pass, Fail, N/A, Needs human check, or Not tested. The last three are not passes. Advisory rows never count toward a failure.

| Rule | Pass / fail test |
| --- | --- |
| W1.1 Where | Exactly one non-empty level-one heading intersects the initial viewport. |
| W1.2 Location | Each navigation landmark containing a link to this route or an ancestor section has exactly one relevant current item, using aria-current=page, location, or step. A class alone does not count. No relevant navigation is N/A. |
| W1.3 Title | Document title is nonempty and unique across distinct routes in this flow. Normalized heading occurs in the title, or its first segment is contained in the heading. Shared titles for distinct same-route states require review rather than a WCAG claim. |
| W1.A Depth (advisory) | On routes at least two levels deep, look for a breadcrumb or parent link. |
| W2.1 Forward | Exactly one apparent primary action in the initial viewport, excluding header/navigation. Evidence: submit, data-primary, or visually prominent fill versus its parent. Multiple or poorly differentiated visual candidates need human review unless they are clearly competing primaries. No candidate at all is Needs human check, because index and reading pages can rightly have none. |
| W2.A Label (advisory) | The label says what happens. Generic Continue can be correct in a wizard. |
| W3.1 Destination | Within two seconds Back must restore the previous path, query, and heading (or agreed screen identity for a same-URL state). Watch for a redirect over the next 1.5 seconds. |
| W3.2 State | Declared safe dummy fields retain their values; scroll returns within 5% of the saved document height. Record expected/observed values and cache mode. A missing cache restore is not proof the behavior passed with the cache. |
| W3.3 Consistency | On applicable screens, one accessible Back control, matching placement within 24px and consistent accessible name pattern, font family, size and color. No control on a deeper nonmodal screen is a failure if browser Back is its only way out. |
| W3.4 Parity | Recreate the same history and compare browser Back with the in-app control. An explicitly intended parent link may differ; note the exception. |
| W3.A Modal and submit (advisory) | When safe, check Escape and Back close the intended layer. Do not submit a real form. Mobile edge gestures are not tested. |
| W4 Copy | Diagnose supporting lines, not product content or user data. See [TEXT-RUBRIC.md](TEXT-RUBRIC.md). |
| W5.1 Re-run | Replay the same flow and modes. W1–W4 need a measured pass or a documented owner-approved exception; missing evidence is not a pass. |
| W5.2 Preservation | Compare names, targets, roles, headings and fields, preserving multiplicity. Replay interactions; an inventory cannot prove all listeners survived. |
| W5.3 Evidence | Save matched viewport and scroll-position captures for changed screens. Never label unmatched screenshots a verified pair. |

W3 failure codes: LEFT_APP (true cross-origin departure/no prior entry); SKIPPED (known earlier screen); NO_ENTRY (stays at destination); BACK_TRAP (expected screen appears, then redirects); WRONG_DESTINATION (none of these matched); STATE_LOST; SCROLL_LOST; BACK_INCONSISTENT; NO_BACK_CONTROL; BACK_MISMATCH. Record observations, not speculative implementation causes.

## Why these checks exist

[Kevin Lynch, The Image of the City](https://mitpress.mit.edu/9780262620017/the-image-of-the-city/) provides paths, edges, districts, nodes, and landmarks as a way to describe a readable city. Here they are flows, boundaries, product sections, decisions, and persistent anchors. [Arthur and Passini, Wayfinding](https://wellcomecollection.org/works/wsr8u9zp) connects spatial navigation and decision making: make the route legible before adding another sign.

[Nielsen heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/) connect visible status and user control to the audit. See [Page Titled](https://www.w3.org/WAI/WCAG22/Understanding/page-titled.html), [Location (AAA)](https://www.w3.org/WAI/WCAG22/Understanding/location.html), [Consistent Navigation](https://www.w3.org/WAI/WCAG22/Understanding/consistent-navigation.html), [Consistent Help](https://www.w3.org/WAI/WCAG22/Understanding/consistent-help.html), [aria-current](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Attributes/aria-current), [APG breadcrumbs](https://www.w3.org/WAI/ARIA/apg/patterns/breadcrumb/) and [NN/g breadcrumbs](https://www.nngroup.com/articles/breadcrumbs/). The single-heading, one-primary-action, and title-matching rules are wayfind conventions, not standalone WCAG requirements.

For W3.2 and W3.4, FOCUS_LOST is measured only for an explicitly declared focus target. W3.4 compares draft and scroll when app Back lands on the same screen as browser Back; an intentional different parent path cannot prove draft, scroll, or focus on the previous screen.
