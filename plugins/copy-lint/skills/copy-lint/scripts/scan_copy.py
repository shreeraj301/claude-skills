#!/usr/bin/env python3
"""Deterministic UX microcopy and error-message linter (Python stdlib only).

Usage:
  python3 scripts/scan_copy.py <file-or-dir> [--glossary glossary.json] [--markdown]

Outputs JSON by default:
  {"target": "...", "findings": [{"rule": "...", "severity": "hard"|"review"|"advisory", "where": "...", "excerpt": "...", "fix_hint": "..."}], "summary": {...}}
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

TEXT_EXTS = {".json", ".md", ".txt", ".tsx", ".jsx", ".ts", ".js", ".html", ".htm", ".yaml", ".yml", ".vue", ".svelte"}

DEAD_END_PATTERNS = [
    re.compile(r"\bsomething went wrong\b", re.I),
    re.compile(r"\ban (?:unexpected |unknown )?error (?:has )?occurred\b", re.I),
    re.compile(r"\bunexpected error\b", re.I),
    re.compile(r"\bunknown error\b", re.I),
    re.compile(r'^\s*["\x27]?(?:invalid input|operation failed|request failed|error occurred|failed to load|something broke)[.!]*["\x27]?\s*$', re.I),
    re.compile(r'["\x27](?:invalid input|operation failed|request failed|unknown error)[.!]*["\x27]', re.I),
]

USER_BLAME_PATTERNS = [
    re.compile(r"\byou failed to\b", re.I),
    re.compile(r"\byou forgot to\b", re.I),
    re.compile(r"\byou entered an? (?:invalid|wrong|incorrect|bad)\b", re.I),
    re.compile(r"\byou must have (?:entered|typed|made)\b", re.I),
    re.compile(r"\byour mistake\b", re.I),
    re.compile(r"\billegal (?:input|character|value|operation|request)\b", re.I),
]

RAW_TECH_PATTERNS = [
    re.compile(r"\b(?:ECONNREFUSED|ETIMEDOUT|ENOTFOUND|ERR_[A-Z0-9_]+)\b"),
    re.compile(r"\b(?:NullPointerException|TypeError:|ReferenceError:|SyntaxError:|SQLSTATE\[)\b"),
    re.compile(r"\b(?:HTTP\s*[45]\d\d|500 Internal Server Error|502 Bad Gateway|503 Service Unavailable|404 Not Found)\b", re.I),
    re.compile(r"\bundefined is not (?:an object|a function)\b", re.I),
    re.compile(r"\bJSON\.?parse\b|\bstack trace\b|\bsegfault\b", re.I),
]

VAGUE_CTA_PATTERNS = [
    re.compile(r"\bclick here\b", re.I),
    re.compile(r'["\x27>]\s*(?:submit|ok|yes|no|learn more|click me)\s*["\x27<]', re.I),
    re.compile(r'^\s*(?:button|cta|label|action|confirm|cancel)\s*[:=]\s*["\x27]?(?:submit|ok|yes|click here|learn more)["\x27]?\s*$', re.I),
]

PLURAL_HACK_RE = re.compile(r"\b[A-Za-z]{2,}\(s\)", re.I)

JARGON_FILLER_PATTERNS = [
    re.compile(r"\bwe apologize for (?:the |any )?inconvenience\b", re.I),
    re.compile(r"\bplease be advised\b", re.I),
    re.compile(r"\bkindly note\b", re.I),
    re.compile(r"\bplease note that\b", re.I),
]


def has_unclosed_placeholder(text: str) -> bool:
    for m in re.finditer(r"\{\{[A-Za-z0-9_.-]+(?!\}\})", text):
        tail = text[m.end():m.end() + 20]
        if "}}" not in tail:
            return True
    for m in re.finditer(r"(?<![{])\{[A-Za-z_][A-Za-z0-9_.-]*(?![}\w.-])", text):
        rest = text[m.end():m.end() + 15]
        if "}" not in rest and ":" not in rest:
            return True
    return False


def is_comment_or_import(line: str, ext: str) -> bool:
    s = line.strip()
    if not s:
        return True
    if ext in {".ts", ".tsx", ".js", ".jsx"}:
        if s.startswith(("import ", "export type ", "//", "/*", "*")):
            return True
    if ext == ".md" and s.startswith("<!--"):
        return True
    return False


def scan_line(line: str, rel_where: str, ext: str, banned: dict[str, str]) -> list[dict]:
    findings: list[dict] = []
    if is_comment_or_import(line, ext):
        return findings

    stripped = line.strip()
    excerpt = stripped[:140]

    for pat in DEAD_END_PATTERNS:
        if pat.search(line):
            findings.append({
                "rule": "DEAD_END_ERROR",
                "severity": "hard",
                "where": rel_where,
                "excerpt": excerpt,
                "fix_hint": "Replace with 3-part error anatomy: what happened, why (if known), and exact next step.",
            })
            break

    for pat in USER_BLAME_PATTERNS:
        if pat.search(line):
            findings.append({
                "rule": "USER_BLAME",
                "severity": "hard",
                "where": rel_where,
                "excerpt": excerpt,
                "fix_hint": "Rewrite without blaming the user; state the requirement or next step neutrally.",
            })
            break

    for pat in RAW_TECH_PATTERNS:
        if pat.search(line):
            findings.append({
                "rule": "RAW_TECH_LEAK",
                "severity": "hard",
                "where": rel_where,
                "excerpt": excerpt,
                "fix_hint": "Remove internal error codes or stack jargon; explain the impact and recovery in plain words.",
            })
            break

    for pat in VAGUE_CTA_PATTERNS:
        if pat.search(line):
            findings.append({
                "rule": "VAGUE_CTA",
                "severity": "hard",
                "where": rel_where,
                "excerpt": excerpt,
                "fix_hint": "Use a specific Verb + Object label (e.g. 'Save changes', 'Delete project').",
            })
            break

    if PLURAL_HACK_RE.search(line) or has_unclosed_placeholder(line):
        findings.append({
            "rule": "PLACEHOLDER_BROKEN",
            "severity": "hard",
            "where": rel_where,
            "excerpt": excerpt,
            "fix_hint": "Fix unclosed template variables or replace '(s)' hacks with proper singular/plural forms.",
        })

    for term, replacement in banned.items():
        if re.search(rf"\b{re.escape(term)}\b", line, re.I):
            findings.append({
                "rule": "VOICE_TERM_DRIFT",
                "severity": "hard",
                "where": rel_where,
                "excerpt": excerpt,
                "fix_hint": f"Replace banned term '{term}' with '{replacement}'.",
            })

    for pat in JARGON_FILLER_PATTERNS:
        if pat.search(line):
            findings.append({
                "rule": "JARGON_FILLER",
                "severity": "advisory",
                "where": rel_where,
                "excerpt": excerpt,
                "fix_hint": "Trim hollow apology or corporate filler to keep UI copy concise.",
            })
            break

    return findings


def scan_target(target: Path, banned: dict[str, str]) -> list[dict]:
    files = [target] if target.is_file() else sorted(
        f for f in target.rglob("*") if f.is_file() and f.suffix.lower() in TEXT_EXTS
    )
    all_findings: list[dict] = []
    for f in files:
        try:
            text = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        rel = f.name if target.is_file() else str(f.relative_to(target))
        for idx, line in enumerate(text.splitlines(), 1):
            all_findings.extend(scan_line(line, f"{rel}:{idx}", f.suffix.lower(), banned))
    return all_findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="File or directory to scan")
    parser.add_argument("--glossary", help="Optional JSON file with {'banned': {'term': 'replacement'}}")
    parser.add_argument("--markdown", action="store_true", help="Print a Markdown summary table instead of JSON")
    args = parser.parse_args()

    target = Path(args.target)
    if not target.exists():
        print(json.dumps({"error": f"Target not found: {target}", "findings": []}))
        return 1

    banned: dict[str, str] = {}
    if args.glossary:
        gpath = Path(args.glossary)
        if gpath.is_file():
            data = json.loads(gpath.read_text(encoding="utf-8"))
            banned = {str(k): str(v) for k, v in data.get("banned", {}).items()}

    findings = scan_target(target, banned)
    hard = sum(1 for f in findings if f["severity"] == "hard")
    advisory = sum(1 for f in findings if f["severity"] != "hard")
    result = {
        "target": str(target),
        "findings": findings,
        "summary": {"total": len(findings), "hard": hard, "advisory": advisory},
    }

    if args.markdown:
        print(f"# copy-lint report: {target.name}\n")
        print(f"Found {hard} hard defects and {advisory} advisory notes.\n")
        if findings:
            print("| Where | Rule | Severity | Excerpt | Fix hint |")
            print("| --- | --- | --- | --- | --- |")
            for f in findings:
                ex = f["excerpt"].replace("|", "\\|")
                print(f"| {f['where']} | `{f['rule']}` | {f['severity']} | {ex} | {f['fix_hint']} |")
    else:
        print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
