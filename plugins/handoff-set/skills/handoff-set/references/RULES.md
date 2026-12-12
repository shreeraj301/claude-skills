# Checks and issue gate

H1: ORPHAN_ROUTE is a route without an entry/approved disposition. MISSING_SCREEN is a measured internal link unaccounted for. BROKEN_LINK also covers a declared route/state failing readiness or returning an error. Example: a Settings route still needs an entry point.

H2: use REAL, MOCK, or STUB. An unconfirmed source is UNCLASSIFIED_DATA; mocks and stubs without a type, sample, using screen or endpoint decision are NO_CONTRACT. Example: a fixture invoice list needs Invoice[] and a replacement source.

H3: DEAD_CONTROL means an approved click had no verified result or written disposition. Blocked, unapproved and ambiguous controls stay unverified. The click-through runs scoped actions at 1440 px and restores the start between actions. No external navigation, requests, writes, redirects, or WebSocket.

H4: Account for default, loading, refreshing, first-use empty, no results, full error, partial error, offline, no permission, missing data, missing images, long text, 1 vs 1,000+ items, translated text and success with undo. Use BUILT, DESIGNED ELSEWHERE, NOT NEEDED or MISSING, with evidence or a decision. A missing state is allowed only if documented under Not built. UNACCOUNTED_STATE is a gap, e.g. no disposition for failed saves.

H5: Review generated DTCG token candidates and visible raw values. UNTOKENISED_VALUE means candidate roles or visible untyped values remain unexplained. Computed candidates aren't a complete design system.

H6: UNDOCUMENTED_MOTION means an active or computed keyed animation lacks a row. Audit inactive/scripted and reduced-motion behavior from source. Example: document a button opacity transition including trigger, numeric timing and reduced-motion variant.

H7: A generated acceptance spec must pass against the prototype. Missing or stale evidence is SPEC_SELF_TEST_FAILED. A later build difference is a snag with per-width evidence, not a blanket production-readiness verdict.

Issue only if H1–H6 pass with required human confirmations and H7 proof matches the exact frozen baseline. Never issue static/untested or synthetic evidence as a real handoff.
