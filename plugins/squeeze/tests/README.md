# Browser evaluations

Serve this directory on localhost, then audit one fixture URL at a time. Fixtures use no remote assets, data, or endpoints. They demonstrate detector behavior only, not real-site findings.

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

Ranges are inclusive CSS-pixel widths. Compare **hard** findings separately from advisories, and allow either selector order for overlap:

| Fixture | Expected hard findings |
| --- | --- |
| `fixtures/e1-broken.html` | `SIDEWAYS` on `#hero-image`, 320–439; `OVERLAP` between `#wordmark` and `#nav-label`, 860–1000; `SPILL` on `#spill`, 320–399; `SMALL_TARGET` on `#tiny`, exactly 390; `COVERED` on `#covered`, 620–680. |
| `fixtures/e1-broken.html?repaired` | Zero. Headings, links, images and controls must not be removed from the 1440, 768 and 390 px inventories. |
| `fixtures/e2-clean.html` | Zero. |
| `fixtures/e3-hidden-overflow.html` | `HIDDEN_OVERFLOW` on `#clipped`, 320–499, not a regular sideways-scroll finding. |
| `fixtures/e4-carousel.html` | Zero. The carousel scrolls intentionally, not the root. |
| `fixtures/e5-debounced.html` | `SIDEWAYS` on `#debounced`, 540–560. Its resize handler waits 100 ms; compare against the settled DOM. |
| `fixtures/e6-one-pixel.html` | The 8 px fast sweep misses 713 px; the 1 px sweep finds `SIDEWAYS` on `#island` at exactly 713. |

For E1, test the default sweep first and then compare the same widths against the repaired query. The fixture exposes `window.fixtureFormSubmissions`, which must remain zero; assert that no submit event or document navigation was triggered. The 20 px target is intentionally placed next to a normal-sized target to fail the spacing exception too. The sticky header's button remains geometrically covered by a fixed noninteractive element during center and top scroll checks. That click hit-test is not a keyboard focus conformance determination.

E7 has a label that fits at default spacing and clips only with the S6 override. The expected findings are one at each of 1440, 768 and 390 px. After installing Playwright in the working directory, run node plugins/squeeze/tests/eval.mjs to test the whole suite. Add --media only to also capture the baseline sweep frames. No external site is contacted by the fixture suite.

## Version 1.1 probes and gates

Run node plugins/squeeze/tests/v-next.mjs for Chromium and add --webkit for Playwright WebKit. E8 is a synthetic action row, not Ledger screenshots or source; its expected SIDEWAYS span is 640–862 px with no duplicate finding on controls carried by the wrapper. A repair wraps the controls rather than removing them, then captures the same width. E9 is a held-out fractional media range under @supports; it keeps the independently protruding child at 716 px without double-counting the wrapper or a contained sibling. E6 also checks that the ordinary sample does not invent a measurement at 713 px, an explicit or CSSOM breakpoint sees it, and a gate with only one side measured returns exit 2. The suite checks same-URL reports and rejects changed engine version, wait configuration, detector builds, incomplete readiness, and missing text-spacing checks.
