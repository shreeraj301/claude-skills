#!/usr/bin/env python3
"""Contract test for agent-legible SKILL.md (ensures scripts/probe_step.mjs is named and no em dashes)."""
from pathlib import Path
import sys

skill_md = Path(__file__).resolve().parent.parent / "skills/agent-legible/SKILL.md"
text = skill_md.read_text(encoding="utf-8")
errors = []
if "scripts/probe_step.mjs" not in text:
    errors.append("SKILL.md must name scripts/probe_step.mjs explicitly")
if "\u2014" in text:
    errors.append("SKILL.md must not contain em dashes")
if errors:
    for e in errors:
        print("FAIL:", e)
    sys.exit(1)
print("PASS: agent-legible SKILL.md contract")
