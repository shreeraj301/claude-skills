#!/usr/bin/env python3
"""Contract test for agent-legible SKILL.md and static_audit.py hover edge cases."""
from pathlib import Path
import json
import subprocess
import sys

plugin_dir = Path(__file__).resolve().parent.parent
skill_md = plugin_dir / "skills/agent-legible/SKILL.md"
static_audit = plugin_dir / "skills/agent-legible/scripts/static_audit.py"
variant = plugin_dir / "tests/fixtures/static/variants/HOVER_GATED_CONTROL--css-inline-flex-hover.html"

text = skill_md.read_text(encoding="utf-8")
errors = []
if "scripts/probe_step.mjs" not in text:
    errors.append("SKILL.md must name scripts/probe_step.mjs explicitly")
if "\u2014" in text:
    errors.append("SKILL.md must not contain em dashes")
# Check static_audit catches CSS :hover display: inline-flex
res = subprocess.run(
    [sys.executable, str(static_audit), "--input", str(variant), "--format", "json"],
    capture_output=True,
    text=True,
    check=False,
)
if res.returncode != 0:
    errors.append(f"static_audit.py failed: {res.stderr}")
else:
    data = json.loads(res.stdout)
    cats = [f["category"] for f in data.get("findings", [])]
    if "HOVER_GATED_CONTROL" not in cats:
        errors.append(f"static_audit.py missed HOVER_GATED_CONTROL on display: inline-flex :hover rule (got {cats})")

if errors:
    for e in errors:
        print("FAIL:", e)
    sys.exit(1)
print("PASS: agent-legible contract + hover edge case")
