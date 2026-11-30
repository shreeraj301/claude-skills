# Contributing

These skills aim to be the best at the one job each does. A change ships only if it keeps every skill above this bar.

## The bar

1. **Proven.** Every bundled script has fixture tests in `tests/`, and CI runs them on Python 3.10 and 3.13. The scripts also run on 3.9; check that locally if you change them, since current CI images no longer ship 3.9. A scanner fix lands with the fixture line that would have caught the bug, and that test fails on the old code.
2. **Shown.** Each skill's README shows a real output: a report, a sheet or a before and after, made from a real project.
3. **Honest.** Every claim in a description or README is something a test or a sample output shows. If a skill doesn't cover a case, the README says so.
4. **Crafted.** Visual outputs use a fixed template and meet WCAG 2.2 AA: contrast, keyboard paths, visible focus, reduced motion.

## Run the tests

```bash
python -m unittest discover -s tests -v
```

Standard library only. The tests copy each fixture into a temp folder, so nothing in `tests/fixtures/` is changed.

## Fixtures

```text
tests/fixtures/
  drift-triage/system/        a small product: compact tokens, a Badge primitive, one peer screen
  drift-triage/new-screen.tsx one line per known kind of drift
  drift-triage/one-line.css   several declarations per line
  taste-lock/project/        journal.md and rules.json from references/JOURNAL-SCHEMA.md, plus a Hero with killed forms
  agent-legible/broken.html  one of each blocker
  agent-legible/fixed.html   the same page, repaired; must audit clean
```

To report a miss, add the smallest line that shows it to the matching fixture, add an assertion, and open a PR. A failing test is the most useful bug report.

## Writing rules for skill files and docs

- `description` in `SKILL.md` stays at 200 characters or fewer, in the third person, and says when to use the skill.
- Plain words. No em dashes.
- Keep `SKILL.md` short. Detail goes in `references/`, read only at the step that needs it.

## Releasing

Bump the version in `SKILL.md`, `plugin.json` and `.claude-plugin/marketplace.json`, add a `CHANGELOG.md` entry, then run `python scripts/build-zips.py`. CI rebuilds the zips on `main` and attaches them to a `v*` tag.
