# Reports and proof

Each page produces squeeze.json with measured widths, findings, notes, reachable inventories, frames and local evidence. Report a CSS origin as likely unless checked in the local source/DevTools and confirmed by changing the relevant property.

- Run python3 scripts/build_report.py before/squeeze.json --after after/squeeze.json --out report. Omit --after for a baseline-only report. Keep hard findings, advisories and human review separate. The standalone HTML shows width ranges and captured screenshots; distinguish sample intervals from fully measured spans.
- For video add --capture-frames to the sweep, then run python3 scripts/render_sweep.py before/squeeze.json --out report. The MP4 is 12 frames/sec when FFmpeg is available; otherwise use the standalone HTML flipbook.
- With an approved fix, re-run with the same settings and --compare before/squeeze.json. Compare reachable inventories and same-width screenshots. Include remaining findings, unmeasured scope, and approved exceptions.
- Replay with matching data, browser, fonts, and overrides. Browser geometry is not WCAG conformance. Fixtures must never appear as real findings.

## CI comparison

node scripts/gate.mjs BEFORE_JSON CURRENT_JSON requires current-format measurements. It checks both requested and final URL, engine and version, detector fingerprint, height/range/step, wait/hide/menu/breakpoint configuration, readiness and navigation safety. It compares hard finding identity only at exact widths recorded in both reports, with separate text-spacing observations. Existing hard findings are not new; unrelated issues and unknown widths never clear a gate silently. Exit 1 signals a verified new finding, exit 2 signals missing or incompatible measurements, and exit 0 makes no claim outside recorded widths. Pin the same test data and OS/fonts for both runs. Local isolated sources are better CI targets than public pages with background writes.
