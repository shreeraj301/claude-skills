#!/usr/bin/env python3
"""Score scripts/static_audit.py against the fixtures in fixtures/static/.

Usage: python plugins/agent-legible/tests/run_static.py
Planted and variant files must produce their expected category. Clean and
lookalike files must produce no HIGH finding. Prints counts; exit code is
always 0, because the misses listed in ../TESTLOG.md are known and open.
"""
import json, subprocess, sys
from pathlib import Path

here = Path(__file__).resolve().parent
audit = here.parent / "skills" / "agent-legible" / "scripts" / "static_audit.py"
base = here / "fixtures" / "static"
tally = {}
for case in json.loads((base / "expected.json").read_text(encoding="utf-8")):
    out = subprocess.run([sys.executable, str(audit), "--input", str(base / case["file"]), "--format", "json"],
                         capture_output=True, text=True)
    findings = json.loads(out.stdout)["findings"]
    cats = [(f["category"], f["severity"]) for f in findings]
    if "expect_category" in case:
        ok = any(c == case["expect_category"] for c, _ in cats)
    else:
        ok = not any(s == "HIGH" for _, s in cats)
    good, total = tally.get(case["kind"], (0, 0))
    tally[case["kind"]] = (good + ok, total + 1)
    print(f"{'ok  ' if ok else 'MISS'} {case['file']}  {cats}")
for kind, (good, total) in tally.items():
    print(f"{kind}: {good} of {total} as expected")
