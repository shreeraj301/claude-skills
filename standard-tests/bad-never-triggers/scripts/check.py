#!/usr/bin/env python3
"""Report prose lines over LIMIT characters. Prints JSON. Never writes."""
import json, re, sys
LIMIT = 100
path = sys.argv[1]
findings, fenced = [], False
with open(path, encoding="utf-8") as f:
    lines = f.read().splitlines()
for n, line in enumerate(lines, 1):
    if line.strip().startswith("```"):
        fenced = not fenced
        continue
    if len(line) <= LIMIT:
        continue
    intended = fenced or line.lstrip().startswith("|") or bool(re.search(r"https?://\S{40,}", line))
    findings.append({"rule": "LONG_LINE", "severity": "review" if intended else "hard",
                     "where": f"line {n}", "measured": len(line)})
print(json.dumps({"findings": findings}))
