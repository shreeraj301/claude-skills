#!/usr/bin/env python3
"""Deterministic product discovery & decision brief auditor.

Standard library only. Read-only. Prints JSON:
  {"findings": [{"rule": ..., "severity": "hard"|"review"|"advisory", "where": ..., "detail": ..., "excerpt": ...}], "summary": {...}}
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PROBLEM_HEADING_RE = re.compile(
    r"^#{1,4}\s+(?:.*?(?:problem|pain|opportunity|user\s+need|workaround|why\s+now|context\s+and\s+problem))",
    re.I | re.M,
)
PROBLEM_LABEL_RE = re.compile(r"^(?:Problem|User\s+problem|Pain\s+point|Current\s+workaround)\s*:", re.I | re.M)

ALT_HEADING_RE = re.compile(
    r"^#{1,4}\s+(?:.*?(?:alternatives|options\s+considered|other\s+options|tradeoffs|do\s+nothing))",
    re.I | re.M,
)
ALT_LABEL_RE = re.compile(r"^(?:Alternatives|Options\s+considered|Do\s+nothing\s+option)\s*:", re.I | re.M)

KILL_RE = re.compile(
    r"(?:kill\s+criteria|we\s+are\s+wrong\s+if|stop\s+if|pivot\s+if|do\s+not\s+build\s+if|falsif(?:y|ication)|disconfirm(?:ing)?\s+evidence|abort\s+if)",
    re.I,
)

SWEEPING_CLAIM_RE = re.compile(
    r"\b(?:most\s+(?:users|customers|designers|teams)|"
    r"users\s+(?:want|need|love|hate|will\s+gladly|are\s+asking\s+for|constantly)|"
    r"customers\s+(?:want|need|are\s+asking\s+for|demand|expect)|"
    r"everyone\s+(?:wants|needs|hates|uses)|"
    r"\d{1,3}%\s+of\s+(?:users|customers|teams))\b",
    re.I,
)

EVIDENCE_MARKER_RE = re.compile(
    r"(?:\[E\d+\]|source\s*:|\bn\s*=\s*\d+|\b\d+\s+of\s+\d+\b|"
    r"interview(?:s|ed)?|support\s+tickets?|zendesk|intercom|analytics|telemetry|"
    r"survey\s+\(|usability\s+test|session\s+recordings?|https?://)",
    re.I,
)

HYPOTHESIS_FRAMING_RE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:hypothesis|assumption|unverified|riskiest\s+assumption|belief)\s*:",
    re.I,
)

METRIC_SECTION_RE = re.compile(
    r"^#{1,4}\s+(?:.*?(?:metrics?|success|measurement|kpi|goals?))\b",
    re.I,
)

VANITY_TERMS = re.compile(
    r"\b(?:page\s*views?|impressions?|clicks?|click-through|downloads?|sign-?ups?|registrations?|time\s+on\s+page|social\s+shares?)\b",
    re.I,
)

BEHAVIORAL_TERMS = re.compile(
    r"\b(?:retention|retained|repeat\s+us(?:e|age)|weekly\s+active|daily\s+active|completed?|completion\s+rate|"
    r"resolved?|resolution|churn|paid\s+conversion|revenue|time\s+to\s+complete|error\s+rate|"
    r"support\s+tickets?\s+(?:reduced|drop|down)|task\s+success|activated\s+within)\b",
    re.I,
)


def audit_text(text: str) -> dict:
    findings: list[dict] = []
    lines = text.splitlines()

    # 1. MISSING_PROBLEM_STATEMENT
    has_problem = bool(PROBLEM_HEADING_RE.search(text) or PROBLEM_LABEL_RE.search(text))
    if not has_problem:
        findings.append({
            "rule": "MISSING_PROBLEM_STATEMENT",
            "severity": "hard",
            "where": "document",
            "detail": "Brief does not state a dedicated Problem, User Pain, or Current Workaround section.",
            "excerpt": (lines[0] if lines else "")[:120],
        })

    # 2. UNCITED_USER_CLAIM
    in_assumptions_section = False
    for idx, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line:
            continue
        if re.match(r"^#{1,4}\s+", line):
            in_assumptions_section = bool(re.search(r"\b(?:assumptions?|hypothes(?:is|es)|risks?)\b", line, re.I))
            continue
        if in_assumptions_section or HYPOTHESIS_FRAMING_RE.search(line):
            continue
        if SWEEPING_CLAIM_RE.search(line) and not EVIDENCE_MARKER_RE.search(line):
            findings.append({
                "rule": "UNCITED_USER_CLAIM",
                "severity": "hard",
                "where": f"line {idx}",
                "detail": "Sweeping or quantified user claim has no cited evidence source or sample size.",
                "excerpt": line[:130],
            })

    # 3. MISSING_KILL_CRITERIA
    if not KILL_RE.search(text):
        findings.append({
            "rule": "MISSING_KILL_CRITERIA",
            "severity": "hard",
            "where": "document",
            "detail": "Brief defines no falsifiable kill criteria or stop/pivot threshold.",
            "excerpt": "No kill/stop/pivot threshold found.",
        })

    # 4. SINGLE_OPTION_BIAS
    has_alts = bool(ALT_HEADING_RE.search(text) or ALT_LABEL_RE.search(text))
    if not has_alts:
        findings.append({
            "rule": "SINGLE_OPTION_BIAS",
            "severity": "hard",
            "where": "document",
            "detail": "Brief evaluates only one proposed solution with no Alternatives or Do-Nothing comparison.",
            "excerpt": "No Alternatives / Options Considered section found.",
        })

    # 5. VANITY_METRIC_ONLY
    # Extract metric section text or lines mentioning metric/KPI/measure
    metric_lines: list[tuple[int, str]] = []
    in_metrics = False
    for idx, raw in enumerate(lines, start=1):
        line = raw.strip()
        if re.match(r"^#{1,4}\s+", line):
            in_metrics = bool(METRIC_SECTION_RE.match(line))
            continue
        if in_metrics and line:
            metric_lines.append((idx, line))
        elif re.match(r"^(?:Metrics?|Success\s+metrics?|KPIs?)\s*:", line, re.I):
            metric_lines.append((idx, line))

    if metric_lines:
        combined_metrics = " ".join(txt for _, txt in metric_lines)
        if VANITY_TERMS.search(combined_metrics) and not BEHAVIORAL_TERMS.search(combined_metrics):
            findings.append({
                "rule": "VANITY_METRIC_ONLY",
                "severity": "hard",
                "where": f"line {metric_lines[0][0]}",
                "detail": "Success metrics rely solely on vanity counts (views/clicks/signups) with no behavioral outcome.",
                "excerpt": combined_metrics[:130],
            })

    by_rule: dict[str, int] = {}
    for f in findings:
        by_rule[f["rule"]] = by_rule.get(f["rule"], 0) + 1

    return {
        "findings": findings,
        "summary": {
            "lines_checked": len(lines),
            "hard_count": sum(1 for f in findings if f["severity"] == "hard"),
            "by_rule": by_rule,
        },
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/audit_bet.py <brief.md>", file=sys.stderr)
        return 2
    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"File not found: {path}", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8")
    result = audit_text(text)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
