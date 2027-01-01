#!/usr/bin/env python3
"""Deterministic Design Decision Record (DDR) validator and index builder (Python stdlib only).

Usage:
  python3 scripts/check_ddr.py <ddr-file-or-dir> [--index] [--markdown]

Outputs JSON by default:
  {"target": "...", "findings": [{"rule": "...", "severity": "hard"|"review"|"advisory", "where": "...", "excerpt": "...", "fix_hint": "..."}], "summary": {...}}
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

VALID_STATUSES = {"proposed", "accepted", "superseded", "reverted"}
PLACEHOLDER_RE = re.compile(r"\b(?:TBD|TODO|TK|FIXME)\b|\[(?:fill in|insert|placeholder|add here)\]", re.I)
WEASEL_RE = re.compile(r"\b(?:users want|everyone agreed|best practice|studies show|obvious choice|common sense)\b", re.I)
VAGUE_REVISIT_RE = re.compile(r"^\s*[-*]?\s*(?:if needed|later|as needed|tbd|when necessary|someday|in the future|n/a|none)(?:\s+(?:later|on|needed))?\.?\s*$", re.I)


def extract_sections(text: str) -> dict[str, tuple[int, str]]:
    sections: dict[str, tuple[int, str]] = {}
    current_key = "_top"
    current_line = 1
    buf: list[str] = []
    for idx, line in enumerate(text.splitlines(), 1):
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            sections[current_key] = (current_line, "\n".join(buf).strip())
            current_key = m.group(1).strip().lower()
            current_line = idx
            buf = []
        else:
            buf.append(line)
    sections[current_key] = (current_line, "\n".join(buf).strip())
    return sections


def find_section(sections: dict[str, tuple[int, str]], prefixes: tuple[str, ...]) -> tuple[str | None, int, str]:
    for key, (line_no, body) in sections.items():
        for p in prefixes:
            if key.startswith(p) or p in key:
                return key, line_no, body
    return None, 1, ""


def validate_ddr(path: Path, rel: str) -> tuple[list[dict], dict]:
    findings: list[dict] = []
    try:
        text = path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return findings, {}

    sections = extract_sections(text)
    top = sections.get("_top", (1, ""))[1]

    # 1. Header fields
    id_m = re.search(r"\bID\*{0,2}\s*:\s*\*{0,2}\s*([A-Za-z0-9_-]+)", top, re.I)
    date_m = re.search(r"\bDate\*{0,2}\s*:\s*\*{0,2}\s*(\d{4}-\d{2}-\d{2})", top, re.I)
    status_m = re.search(r"\bStatus\*{0,2}\s*:\s*\*{0,2}\s*([A-Za-z]+)", top, re.I)
    owner_m = re.search(r"\bOwner\*{0,2}\s*:\s*\*{0,2}\s*(.+)", top, re.I)

    missing_hdr = []
    if not id_m:
        missing_hdr.append("ID")
    if not date_m:
        missing_hdr.append("Date (YYYY-MM-DD)")
    if not status_m or status_m.group(1).strip().lower() not in VALID_STATUSES:
        missing_hdr.append("Status (Proposed|Accepted|Superseded|Reverted)")
    if not owner_m or not owner_m.group(1).strip():
        missing_hdr.append("Owner")

    if missing_hdr:
        findings.append({
            "rule": "MISSING_HEADER_FIELDS",
            "severity": "hard",
            "where": f"{rel}:1",
            "excerpt": "Missing: " + ", ".join(missing_hdr),
            "fix_hint": "Include ID, Date (YYYY-MM-DD), Status, and Owner in the DDR header.",
        })

    # 2. Context & Decision
    ctx_k, ctx_l, ctx_b = find_section(sections, ("context", "problem"))
    dec_k, dec_l, dec_b = find_section(sections, ("decision",))
    if not ctx_k or len(ctx_b) < 20 or not dec_k or len(dec_b) < 20 or PLACEHOLDER_RE.search(ctx_b + "\n" + dec_b):
        findings.append({
            "rule": "MISSING_PROBLEM_OR_DECISION",
            "severity": "hard",
            "where": f"{rel}:{dec_l if dec_k else ctx_l}",
            "excerpt": "Context/Decision missing, too short, or contains placeholder text.",
            "fix_hint": "Write concrete Context & Constraints and Decision sections with no TBD/TODO placeholders.",
        })

    # 3. Alternatives Considered (>= 2 bullets with rejection reason)
    alt_k, alt_l, alt_b = find_section(sections, ("alternatives", "options considered"))
    if not alt_k or not alt_b:
        findings.append({
            "rule": "INSUFFICIENT_ALTERNATIVES",
            "severity": "hard",
            "where": f"{rel}:1",
            "excerpt": "Missing '## Alternatives Considered' section.",
            "fix_hint": "List at least 2 distinct rejected options with concrete reasons each was rejected.",
        })
    else:
        bullets = [ln.strip() for ln in alt_b.splitlines() if re.match(r"^[-*]\s+\S", ln.strip())]
        has_reasons = sum(
            1 for b in bullets
            if re.search(r"\b(?:rejected|ruled out|dropped|because|too |adds |breaks |obscures |lacks |cost|slow|risk|complex|requires|conflicts|fails)\b", b, re.I)
        )
        if len(bullets) < 2 or has_reasons < 2:
            findings.append({
                "rule": "INSUFFICIENT_ALTERNATIVES",
                "severity": "hard",
                "where": f"{rel}:{alt_l}",
                "excerpt": f"Found {len(bullets)} option bullets ({has_reasons} with rejection reason); need at least 2.",
                "fix_hint": "Document at least 2 rejected alternatives and explain why each was rejected.",
            })

    # 4. Evidence & Assumptions
    ev_k, ev_l, ev_b = find_section(sections, ("evidence", "assumptions"))
    if not ev_k or not ev_b:
        findings.append({
            "rule": "UNGROUNDED_CLAIM",
            "severity": "hard",
            "where": f"{rel}:1",
            "excerpt": "Missing '## Evidence & Assumptions' section.",
            "fix_hint": "Add Evidence & Assumptions and tag each item as [Verified: <source>] or [Assumption].",
        })
    else:
        has_tag = bool(re.search(r"\[(?:Verified\s*:[^\]]+|Assumption)\]", ev_b, re.I))
        weasel = WEASEL_RE.search(ev_b)
        if not has_tag or weasel:
            reason = f"Weasel phrase '{weasel.group(0)}' without concrete source" if weasel else "Items lack [Verified: <source>] or [Assumption] tags"
            findings.append({
                "rule": "UNGROUNDED_CLAIM",
                "severity": "hard",
                "where": f"{rel}:{ev_l}",
                "excerpt": reason,
                "fix_hint": "Tag each claim as [Verified: <source>] or [Assumption] and remove vague proof like 'users want' or 'best practice'.",
            })

    # 5. Tradeoffs & Risks
    tr_k, tr_l, tr_b = find_section(sections, ("tradeoff", "risk", "consequence"))
    if not tr_k or len(tr_b) < 15 or re.match(r"^\s*[-*]?\s*(?:none|n/a|no downsides|zero risk)\.?\s*$", tr_b, re.I):
        findings.append({
            "rule": "MISSING_TRADEOFFS",
            "severity": "hard",
            "where": f"{rel}:{tr_l}",
            "excerpt": "Missing or empty '## Tradeoffs & Risks' section.",
            "fix_hint": "Name at least one concrete downside, cost, or risk accepted by this decision.",
        })

    # 6. Revisit If / Reversal Trigger
    rv_k, rv_l, rv_b = find_section(sections, ("revisit", "reversal"))
    if not rv_k or len(rv_b) < 15 or VAGUE_REVISIT_RE.match(rv_b) or PLACEHOLDER_RE.search(rv_b):
        findings.append({
            "rule": "MISSING_REVERSAL_TRIGGER",
            "severity": "hard",
            "where": f"{rel}:{rv_l}",
            "excerpt": "Missing or non-falsifiable '## Revisit If' trigger.",
            "fix_hint": "State a concrete, observable condition or metric that should trigger revisiting this decision.",
        })

    title_m = re.search(r"^#\s+(.+)", text, re.M)
    meta = {
        "file": rel,
        "id": id_m.group(1) if id_m else "?",
        "date": date_m.group(1) if date_m else "?",
        "status": status_m.group(1) if status_m else "?",
        "owner": owner_m.group(1).strip() if owner_m else "?",
        "title": title_m.group(1).strip() if title_m else rel,
    }
    return findings, meta


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="DDR Markdown file or directory")
    parser.add_argument("--index", action="store_true", help="Print a Markdown index table of scanned DDRs to stderr")
    parser.add_argument("--markdown", action="store_true", help="Print Markdown validation report instead of JSON")
    args = parser.parse_args()

    target = Path(args.target)
    if not target.exists():
        print(json.dumps({"error": f"Target not found: {target}", "findings": []}))
        return 1

    files = [target] if target.is_file() else sorted(
        f for f in target.rglob("*.md") if f.is_file() and f.name.upper() != "DDR-INDEX.MD"
    )
    findings: list[dict] = []
    metas: list[dict] = []
    for f in files:
        rel = f.name if target.is_file() else str(f.relative_to(target))
        flist, meta = validate_ddr(f, rel)
        findings.extend(flist)
        metas.append(meta)

    hard = sum(1 for f in findings if f["severity"] == "hard")
    result = {
        "target": str(target),
        "findings": findings,
        "summary": {"files": len(files), "total": len(findings), "hard": hard},
    }

    if args.index:
        lines = ["| ID | Date | Status | Title | Owner |", "| --- | --- | --- | --- | --- |"]
        for m in metas:
            lines.append(f"| {m['id']} | {m['date']} | {m['status']} | {m['title']} | {m['owner']} |")
        print("\n".join(lines), file=sys.stderr)

    if args.markdown:
        print(f"# decision-log check: {target.name}\n")
        print(f"Checked {len(files)} file(s): {hard} hard defects.\n")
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
