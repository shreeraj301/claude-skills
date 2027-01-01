#!/usr/bin/env python3
"""Deterministic usability test task auditor.

Standard library only. Read-only. Prints JSON:
  {"findings": [{"rule": ..., "severity": "hard"|"review"|"advisory", "where": ..., "detail": ..., "excerpt": ...}], "summary": {...}}
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SPOONFEED_PATTERNS = [
    r"\b(?:click|tap|press)\s+(?:on\s+)?(?:the|a)\s+[a-z0-9]",
    r"\b(?:open|expand)\s+the\s+(?:menu|dropdown|sidebar|drawer|tab|modal|settings|panel)\b",
    r"\bselect\s+.+?\s+from\s+the\s+(?:dropdown|menu|list)\b",
    r"\bnavigate\s+to\s+(?:the\s+)?[a-z0-9]",
    r"\bgo\s+to\s+the\s+\w+\s+(?:tab|page|menu|section|screen)\b",
    r"\bscroll\s+(?:down|up)\s+to\b",
    r"\btoggle\s+(?:on|off)\b",
    r"\buse\s+the\s+[A-Z][\w\s-]{1,25}\s+(?:button|menu|tab|filter|icon|dropdown)\b",
]

LEADING_HINT_PATTERNS = [
    r"\b(?:easily|effortlessly|seamlessly|quickly)\s+(?:find|locate|complete|create|set\s+up|finish|export|share)\b",
    r"\bdiscover\s+(?:our|the)\s+new\b",
    r"\bnotice\s+how\s+(?:easy|simple|fast|clear)\b",
    r"\bsee\s+how\s+(?:easily|quickly|fast|simple)\b",
    r"\btry\s+out\s+(?:our|the)\s+(?:new|improved|redesigned)\b",
]

BUNDLED_PATTERNS = [
    r"\band\s+then\s+also\b",
    r"\bafter\s+that,\s*also\b",
    r"\bfirst\b.+?\bthen\b.+?\band\s+finally\b",
    r"\bonce\s+you\s+(?:do|finish)\s+that,\s*(?:also\s+)?(?:go|change|update|export|delete|create|invite)\b",
]

UI_PATH_ARROW_RE = re.compile(r"\b[A-Z][A-Za-z0-9 ]{1,24}\s*(?:>|->|→)\s*[A-Z][A-Za-z0-9 ]{1,24}\b")


def parse_script(text: str) -> tuple[list[str], list[dict]]:
    """Parse UI labels and task blocks from a Markdown/plain-text usability test script."""
    lines = text.splitlines()
    ui_labels: list[str] = []
    tasks: list[dict] = []
    in_labels = False
    cur: dict | None = None

    for idx, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line:
            continue

        # Inline UI Labels: Foo, Bar, Baz
        m_inline_labels = re.match(r"^UI\s+Labels?\s*:\s*(.+)$", line, re.I)
        if m_inline_labels:
            for part in re.split(r"\s*[,|;]\s*", m_inline_labels.group(1)):
                p = part.strip().strip("\"'\x60")
                if p:
                    ui_labels.append(p)
            in_labels = False
            continue

        # Heading for UI Labels section
        if re.match(r"^#{1,4}\s+UI\s+Labels?\b", line, re.I):
            in_labels = True
            cur = None
            continue

        # Heading for a task: ## Task 1 ...
        m_task_h = re.match(r"^#{1,4}\s+(?:Task|Scenario)\s*\d*[:.\s-]*(.*)$", line, re.I)
        if m_task_h:
            in_labels = False
            cur = {
                "line": idx,
                "title": m_task_h.group(1).strip() or line.lstrip("# "),
                "prompt_lines": [],
                "has_success": False,
            }
            tasks.append(cur)
            continue

        # Numbered task line when not inside UI Labels: "1. ..." or "Task 1: ..."
        if not in_labels:
            m_task_n = re.match(r"^(?:Task\s+\d+[:.)]|\d+[.)])\s+(.+)$", line, re.I)
            if m_task_n:
                cur = {
                    "line": idx,
                    "title": f"Task at line {idx}",
                    "prompt_lines": [m_task_n.group(1).strip()],
                    "has_success": False,
                }
                tasks.append(cur)
                continue

        if in_labels:
            bm = re.match(r"^[-*]\s+(.+)$", line)
            if bm:
                ui_labels.append(bm.group(1).strip().strip("\"'\x60"))
            elif re.match(r"^#{1,4}\s+", line):
                in_labels = False
            continue

        if cur is not None:
            # Metadata lines that are moderator-only (not read to participant)
            if re.match(r"^(?:Success|Pass|Completion|Done\s+when|Success\s+criteria)\s*:", line, re.I):
                cur["has_success"] = True
                continue
            if re.match(r"^(?:Start\s+state|Moderator|Setup|Note|Probe|Follow-up|Time\s+cap)\s*:", line, re.I):
                continue
            # Prompt line (strip optional "Prompt:" or "Scenario:" prefix)
            clean_p = re.sub(r"^(?:Prompt|Scenario|Task)\s*:\s*", "", line, flags=re.I)
            cur["prompt_lines"].append(clean_p)

    return ui_labels, tasks


def audit_text(text: str) -> dict:
    ui_labels, tasks = parse_script(text)
    findings: list[dict] = []

    norm_labels = [lbl for lbl in ui_labels if len(lbl) >= 3]

    for t in tasks:
        prompt = " ".join(t["prompt_lines"]).strip()
        where = f"line {t['line']} ({t['title'][:40]})"

        # 1. UI_LABEL_LEAK
        leaked: list[str] = []
        m_arrow = UI_PATH_ARROW_RE.search(prompt)
        if m_arrow:
            leaked.append(m_arrow.group(0))
        for lbl in norm_labels:
            pat = r"(?<!\w)" + re.escape(lbl) + r"(?!\w)"
            if re.search(pat, prompt, re.I):
                leaked.append(lbl)
        if leaked:
            findings.append({
                "rule": "UI_LABEL_LEAK",
                "severity": "hard",
                "where": where,
                "detail": f"Task wording leaks UI label/path: {', '.join(sorted(set(leaked)))}.",
                "excerpt": prompt[:130],
            })

        # 2. STEP_BY_STEP_SPOONFEED
        for pat in SPOONFEED_PATTERNS:
            m = re.search(pat, prompt, re.I)
            if m:
                findings.append({
                    "rule": "STEP_BY_STEP_SPOONFEED",
                    "severity": "hard",
                    "where": where,
                    "detail": f"Task gives imperative UI instructions ('{m.group(0)}').",
                    "excerpt": prompt[:130],
                })
                break

        # 3. LEADING_OUTCOME_HINT
        for pat in LEADING_HINT_PATTERNS:
            m = re.search(pat, prompt, re.I)
            if m:
                findings.append({
                    "rule": "LEADING_OUTCOME_HINT",
                    "severity": "hard",
                    "where": where,
                    "detail": f"Task telegraphs ease or expected outcome ('{m.group(0)}').",
                    "excerpt": prompt[:130],
                })
                break

        # 4. BUNDLED_MULTI_GOAL
        for pat in BUNDLED_PATTERNS:
            if re.search(pat, prompt, re.I):
                findings.append({
                    "rule": "BUNDLED_MULTI_GOAL",
                    "severity": "hard",
                    "where": where,
                    "detail": "Task chains multiple independent goals into one scenario.",
                    "excerpt": prompt[:130],
                })
                break

        # 5. MISSING_SUCCESS_CRITERIA
        if not t["has_success"]:
            findings.append({
                "rule": "MISSING_SUCCESS_CRITERIA",
                "severity": "hard",
                "where": where,
                "detail": "Task has no observable Success/Pass completion criteria.",
                "excerpt": prompt[:130],
            })

    by_rule: dict[str, int] = {}
    for f in findings:
        by_rule[f["rule"]] = by_rule.get(f["rule"], 0) + 1

    return {
        "findings": findings,
        "summary": {
            "tasks_checked": len(tasks),
            "ui_labels_loaded": len(norm_labels),
            "hard_count": sum(1 for f in findings if f["severity"] == "hard"),
            "by_rule": by_rule,
        },
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/audit_tasks.py <script.md>", file=sys.stderr)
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
