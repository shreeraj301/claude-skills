#!/usr/bin/env python3
"""Deterministic design critique linter (Python stdlib only).

Usage:
  python3 scripts/lint_critique.py <critique-file-or-dir> [--markdown]

Outputs JSON by default:
  {"target": "...", "findings": [{"rule": "...", "severity": "hard"|"review"|"advisory", "where": "...", "excerpt": "...", "fix_hint": "..."}], "summary": {...}}
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SYCOPHANTIC_PATTERNS = [
    re.compile(r"\blooks (?:great|awesome|amazing|fantastic|wonderful)\b", re.I),
    re.compile(r"\b(?:really|super|very) clean\b", re.I),
    re.compile(r"\blove this\b|\bi love the\b", re.I),
    re.compile(r"\b(?:great|nice|awesome|fantastic) (?:job|work)\b", re.I),
    re.compile(r"\bsuper intuitive\b|\bvery intuitive\b", re.I),
]

VAGUE_ADJ_PATTERNS = [
    re.compile(r"\bfeels? (?:a bit )?(?:off|weird|dated|clunky|awkward|confusing)\b", re.I),
    re.compile(r"\blooks? (?:a bit )?(?:messy|cluttered|busy|dated|weird|off)\b", re.I),
    re.compile(r"\bdoesn['\x27]t pop\b|\bmake it pop\b", re.I),
    re.compile(r"\btoo busy\b|\bnot modern\b|\bnot intuitive\b", re.I),
]

PRESCRIPTION_PATTERNS = [
    re.compile(r"^\s*[-*]\s*(?:just )?(?:make|change|move|add|remove|swap|turn|replace) (?:the |this |that |it )", re.I),
    re.compile(r"^\s*(?:just )?(?:make|change|move|add|remove) the (?:button|font|color|header|card|icon)\b", re.I),
    re.compile(r"\bi would (?:just )?(?:make|change|move|use|put)\b", re.I),
]

LOW_FI_STAGES = {"concept", "wireframe", "flow"}

VISUAL_POLISH_PATTERNS = [
    re.compile(r"\b(?:drop shadow|box-shadow|border-radius|corner radius|kerning|letter-spacing|gradient|hex color|#[0-9a-fA-F]{3,6}|icon stroke|micro-animation|font weight)\b", re.I),
]

HEADER_STAGE_RE = re.compile(r"^\s*(?:\*\*)?Stage(?:\*\*)?\s*:\s*([A-Za-z-]+)", re.I | re.M)
HEADER_GOAL_RE = re.compile(r"^\s*(?:\*\*)?Goal(?:\*\*)?\s*:\s*(.+)", re.I | re.M)
SECTION_RE = re.compile(r"^\s*#{1,3}\s*(?:Blocking|Polish|Open questions)\b", re.I | re.M)


def scan_file(path: Path, rel: str) -> list[dict]:
    findings: list[dict] = []
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return findings

    stage_m = HEADER_STAGE_RE.search(text)
    goal_m = HEADER_GOAL_RE.search(text)
    stage = stage_m.group(1).strip().lower() if stage_m else ""

    if not stage_m or not goal_m or not SECTION_RE.search(text):
        missing = []
        if not goal_m:
            missing.append("Goal:")
        if not stage_m:
            missing.append("Stage:")
        if not SECTION_RE.search(text):
            missing.append("severity section (Blocking / Polish / Open questions)")
        findings.append({
            "rule": "MISSING_STRUCTURE",
            "severity": "hard",
            "where": f"{rel}:1",
            "excerpt": ", ".join(missing),
            "fix_hint": "Add Target/User/Goal/Stage header fields and group notes under Blocking, Polish, and Open questions.",
        })

    in_notes_section = False
    for idx, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if not s:
            continue
        if re.match(r"^#{1,3}\s*(?:Blocking|Polish)\b", s, re.I):
            in_notes_section = True
            continue
        if re.match(r"^#{1,3}\s*(?:Open questions|What works|Context|Summary)\b", s, re.I):
            in_notes_section = False
            continue

        where = f"{rel}:{idx}"
        excerpt = s[:140]

        for pat in SYCOPHANTIC_PATTERNS:
            if pat.search(s):
                findings.append({
                    "rule": "SYCOPHANTIC_PRAISE",
                    "severity": "hard",
                    "where": where,
                    "excerpt": excerpt,
                    "fix_hint": "Remove empty flattery; if something works, name the specific element and how it helps the user goal.",
                })
                break

        for pat in VAGUE_ADJ_PATTERNS:
            if pat.search(s):
                findings.append({
                    "rule": "VAGUE_ADJECTIVE",
                    "severity": "hard",
                    "where": where,
                    "excerpt": excerpt,
                    "fix_hint": "Replace vague subjective adjectives with a concrete observable element and its user impact.",
                })
                break

        has_obs_impact = ("observe:" in s.lower() and "impact:" in s.lower())
        is_question = s.endswith("?")
        if not has_obs_impact and not is_question:
            for pat in PRESCRIPTION_PATTERNS:
                if pat.search(s):
                    findings.append({
                        "rule": "UNANCHORED_PRESCRIPTION",
                        "severity": "hard",
                        "where": where,
                        "excerpt": excerpt,
                        "fix_hint": "State the observed element and user impact first, then pose a question or bounded option instead of a command.",
                    })
                    break

        if stage in LOW_FI_STAGES:
            for pat in VISUAL_POLISH_PATTERNS:
                if pat.search(s):
                    findings.append({
                        "rule": "STAGE_MISMATCH",
                        "severity": "hard",
                        "where": where,
                        "excerpt": excerpt,
                        "fix_hint": f"Stage is '{stage}'; defer visual polish nitpicks until visual or ship-ready review.",
                    })
                    break

        if in_notes_section and re.match(r"^[-*]\s+", s):
            if "observe:" not in s.lower() and "impact:" not in s.lower():
                # Skip lines that were already flagged as pure prescription or praise
                already = any(f["where"] == where and f["rule"] in ("UNANCHORED_PRESCRIPTION", "SYCOPHANTIC_PRAISE", "VAGUE_ADJECTIVE") for f in findings)
                if not already and len(s) > 8 and not re.match(r"^[-*]\s*none\b", s, re.I):
                    findings.append({
                        "rule": "NO_OBSERVATION_ANCHOR",
                        "severity": "hard",
                        "where": where,
                        "excerpt": excerpt,
                        "fix_hint": "Format each critique bullet with explicit Observe:, Impact:, and Question/Option: fields.",
                    })

    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="Critique Markdown/text file or directory")
    parser.add_argument("--markdown", action="store_true", help="Print Markdown report instead of JSON")
    args = parser.parse_args()

    target = Path(args.target)
    if not target.exists():
        print(json.dumps({"error": f"Target not found: {target}", "findings": []}))
        return 1

    files = [target] if target.is_file() else sorted(
        f for f in target.rglob("*") if f.is_file() and f.suffix.lower() in {".md", ".txt"}
    )
    findings: list[dict] = []
    for f in files:
        rel = f.name if target.is_file() else str(f.relative_to(target))
        findings.extend(scan_file(f, rel))

    hard = sum(1 for f in findings if f["severity"] == "hard")
    result = {
        "target": str(target),
        "findings": findings,
        "summary": {"total": len(findings), "hard": hard},
    }
    if args.markdown:
        print(f"# critique-notes lint report: {target.name}\n")
        print(f"Found {hard} hard defects.\n")
        if findings:
            print("| Where | Rule | Excerpt | Fix hint |")
            print("| --- | --- | --- | --- |")
            for f in findings:
                ex = f["excerpt"].replace("|", "\\|")
                print(f"| {f['where']} | `{f['rule']}` | {ex} | {f['fix_hint']} |")
    else:
        print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
