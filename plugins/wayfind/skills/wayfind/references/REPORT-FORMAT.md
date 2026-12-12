# Evidence and comparison

Run `python3 <skill>/scripts/build_report.py evidence/wayfind-evidence.json --out report/`. Accepted optional inputs are `--after rerun/wayfind-evidence.json` and `--judgments copy.json`.

The judgment file keys entries by screen ID (such as `start` or `step-1`). An example: `{"start":{"complete":true,"lines":[{"line":"Welcome back!","type":"banner","rule":"W4.3","why":"It adds no orientation or task guidance.","status":"proposed"}]}}`. After re-review, optional `afterComplete:true` confirms the new screen's copy was reviewed; mark only actually removed lines `deleted`. Add new findings to a separate report if the rerun discovers new filler. Only share evidence safe for the audience.

The reporter produces a measured Markdown matrix and a standalone HTML comparison. Baseline-only reports say no after run was supplied. Count screen IDs separately from observations across viewports/cache modes. Preserve statuses, field counts and paired screenshots; do not turn an untested rule into a pass. Screenshots are captured at the same configured viewport and fixed initial scroll where possible; rerun comparison verifies both.
