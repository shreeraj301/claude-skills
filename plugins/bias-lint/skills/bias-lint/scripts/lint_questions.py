#!/usr/bin/env python3
"""Deterministic linter for UX surveys, participant screeners, and interview guides.

Standard library only. Read-only. Prints JSON:
  {"findings": [{"rule": ..., "severity": "hard"|"review"|"advisory", "where": ..., "detail": ..., "excerpt": ...}], "summary": {...}}
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

LEADING_PATTERNS = [
    r"\bhow\s+(?:easy|simple|intuitive|helpful|useful|seamless|smooth|fast|quick|great|enjoyable|frustrating|annoying|confusing|bad)\s+(?:was|is|were|are|did)\b",
    r"\bwouldn['’]?t\s+you\s+agree\b",
    r"\bdon['’]?t\s+you\s+(?:think|agree|feel)\b",
    r"\bdo\s+you\s+agree\s+that\b",
    r"\bwhy\s+do\s+you\s+(?:love|hate|dislike|prefer)\b",
    r"\bhow\s+much\s+did\s+you\s+(?:enjoy|like|love|hate)\b",
    r"\bhow\s+quickly\s+were\s+you\s+able\b",
    r"\bhow\s+well\s+did\s+our\s+(?:new|improved|better)\b",
    r"\bwhat\s+makes\s+.+?\s+so\s+(?:great|good|easy|bad|frustrating)\b",
]

BALANCED_EXEMPT = re.compile(
    r"\b(?:easy\s+or\s+difficult|difficult\s+or\s+easy|"
    r"satisfied\s+or\s+dissatisfied|dissatisfied\s+or\s+satisfied|"
    r"helpful\s+or\s+unhelpful|useful\s+or\s+useless|"
    r"clear\s+or\s+unclear|fast\s+or\s+slow|simple\s+or\s+complex|"
    r"agree\s+or\s+disagree|likely\s+or\s+unlikely|"
    r"good\s+or\s+bad|positive\s+or\s+negative|"
    r"worked\s+well\s+and\s+what\s+(?:didn['’]?t|got\s+in\s+your\s+way|was\s+hard))\b",
    re.I,
)

HYPOTHETICAL_PATTERNS = [
    r"\bwould\s+you\s+(?:use|pay|buy|purchase|subscribe|switch|upgrade|recommend|try|download|adopt|sign\s+up)\b",
    r"\bhow\s+(?:often|much|likely)\s+would\s+you\b",
    r"\bif\s+we\s+(?:built|added|launched|offered|created|removed|changed)\b",
    r"\bimagine\s+(?:we|a\s+tool|that\s+you\s+had)\b",
    r"\bhow\s+likely\s+would\s+you\s+be\s+to\s+(?:buy|pay|use|switch)\b",
]

DOUBLE_BARRELED_PAIRS = [
    r"\b(?:fast|quick|speed)\s+and\s+(?:reliable|accurate|easy|intuitive|affordable|secure)\b",
    r"\b(?:easy|simple)\s+to\s+(?:find|use|learn)\s+and\s+(?:understand|use|navigate|trust|complete)\b",
    r"\b(?:useful|helpful|clear)\s+and\s+(?:enjoyable|accurate|engaging|intuitive|reliable|trustworthy|relevant)\b",
    r"\b(?:design|interface|ui|layout)\s+and\s+(?:pricing|price|performance|speed|support|reliability|navigation)\b",
    r"\b(?:onboarding|setup|checkout|search)\s+and\s+(?:support|billing|pricing|reporting|navigation)\b",
    r"\b(?:quality|accuracy)\s+and\s+(?:speed|price|pricing|value|support)\b",
    r"\b(?:find|locate)\s+and\s+(?:understand|compare|evaluate)\b",
]

DOUBLE_BARRELED_IDIOM_EXEMPT = re.compile(
    r"\b(?:pros\s+and\s+cons|terms\s+and\s+conditions|copy\s+and\s+paste|"
    r"trial\s+and\s+error|back\s+and\s+forth|day\s+and\s+night|"
    r"friends\s+and\s+family|name\s+and\s+email)\b",
    re.I,
)

LOGISTICS_EXEMPT = re.compile(
    r"\b(?:consent|record(?:ed|ing)|available|availability|age\s+18|18\s+or\s+older|"
    r"timezone|time\s+zone|video\s+call|microphone|webcam|quiet\s+place|nda|agreement)\b",
    re.I,
)

CLOSED_INTERVIEW_RE = re.compile(
    r"^\s*(?:did\s+you\s+(?:like|enjoy|find|think|feel|use)|"
    r"was\s+(?:it|the|that|this)\s+(?:easy|hard|useful|helpful|clear|confusing|good|bad)|"
    r"do\s+you\s+(?:like|think|feel|prefer|want|need)|"
    r"is\s+(?:it|the|that|this)\s+(?:easy|hard|useful|helpful|clear|good|bad|intuitive))\b",
    re.I,
)

POS_WORDS = {"excellent", "very good", "great", "good", "strongly agree", "agree", "very satisfied", "satisfied", "very easy", "easy", "very likely", "likely", "very helpful", "helpful", "love"}
NEG_WORDS = {"poor", "very poor", "bad", "terrible", "strongly disagree", "disagree", "very dissatisfied", "dissatisfied", "very difficult", "difficult", "very unlikely", "unlikely", "very unhelpful", "unhelpful", "hate", "somewhat disagree"}
NEU_WORDS = {"neutral", "neither", "okay", "ok", "average", "fair", "neither agree nor disagree", "neither easy nor difficult", "neither satisfied nor dissatisfied"}


def parse_items(text: str) -> list[dict]:
    """Parse markdown/plain-text research instrument into sections and question items."""
    lines = text.splitlines()
    section = "survey"
    items: list[dict] = []
    cur: dict | None = None

    for idx, raw in enumerate(lines, start=1):
        line = raw.strip()
        if not line:
            continue

        # Detect section headings
        hm = re.match(r"^#{1,4}\s+(.+)$", line)
        if hm:
            heading = hm.group(1).lower()
            if "screener" in heading or "recruit" in heading or "eligib" in heading:
                section = "screener"
            elif "interview" in heading or "discussion" in heading or "moderator" in heading:
                section = "interview"
            elif "survey" in heading or "questionnaire" in heading:
                section = "survey"
            cur = None
            continue

        # Detect numbered or Q-prefixed question
        qm = re.match(r"^(?:Q\d+[.:)]|\d+[.)])\s+(.+)$", line)
        if qm:
            cur = {
                "line": idx,
                "section": section,
                "text": qm.group(1).strip(),
                "options": [],
            }
            items.append(cur)
            continue

        # Detect option lines under current question
        if cur is not None:
            om = re.match(r"^(?:[-*]|\[[ xX]?\]|\([a-zA-Z0-9]\)|[a-zA-Z][.)])\s+(.+)$", line)
            if om:
                opt = re.sub(r"^\[[ xX]?\]\s*", "", om.group(1).strip())
                cur["options"].append(opt)
                continue
            # Inline options like "Options: A / B / C" or "Scale: A | B | C"
            im = re.match(r"^(?:options|choices|scale|answers)\s*:\s*(.+)$", line, re.I)
            if im:
                parts = [p.strip() for p in re.split(r"\s*(?:\||/|,)\s*", im.group(1)) if p.strip()]
                cur["options"].extend(parts)
                continue

    return items


def check_numeric_ranges(options: list[str]) -> str | None:
    ranges: list[tuple[int, int, str]] = []
    for opt in options:
        # Match numeric ranges like "1-3", "3 - 5", "1 to 3"
        m = re.search(r"\b(\d+)\s*(?:-|to|–)\s*(\d+)\b", opt)
        if m:
            lo, hi = int(m.group(1)), int(m.group(2))
            if lo <= hi:
                ranges.append((lo, hi, opt))
            continue
        # Single exact number like "0" or "0 times"
        m0 = re.match(r"^\s*(\d+)\b(?!\s*(?:\+|or\s+more|plus))", opt)
        if m0 and not re.search(r"\b(?:to|-)\b", opt):
            v = int(m0.group(1))
            ranges.append((v, v, opt))
    if len(ranges) < 2:
        return None
    ranges.sort(key=lambda r: (r[0], r[1]))
    for i in range(len(ranges) - 1):
        a_lo, a_hi, a_txt = ranges[i]
        b_lo, b_hi, b_txt = ranges[i + 1]
        if b_lo <= a_hi:
            return f"overlapping ranges '{a_txt}' and '{b_txt}' both include {b_lo}"
        if b_lo > a_hi + 1:
            return f"gap between ranges '{a_txt}' and '{b_txt}' misses {a_hi + 1}"
    return None


def check_scale_balance(options: list[str]) -> str | None:
    if len(options) < 3:
        return None
    pos = 0
    neg = 0
    neu = 0
    matched = 0
    for opt in options:
        norm = re.sub(r"^\d+\s*[-:.]?\s*", "", opt.lower()).strip()
        if norm in POS_WORDS:
            pos += 1
            matched += 1
        elif norm in NEG_WORDS:
            neg += 1
            matched += 1
        elif norm in NEU_WORDS:
            neu += 1
            matched += 1
    if matched >= 3 and (pos > 0 or neg > 0) and pos != neg:
        return f"asymmetric rating scale ({pos} positive vs {neg} negative options)"
    return None


def lint_text(text: str) -> dict:
    items = parse_items(text)
    findings: list[dict] = []

    for it in items:
        q = it["text"]
        where = f"line {it['line']}"
        sec = it["section"]
        opts = it["options"]

        # Extract inline parenthetical options e.g. "(Yes / No)"
        inline_yn = bool(re.search(r"\(\s*yes\s*/\s*no\s*\)", q, re.I))
        norm_opts = [o.lower().strip() for o in opts]
        is_yn = inline_yn or (len(norm_opts) == 2 and set(norm_opts) == {"yes", "no"})

        # 1. LEADING_PHRASING
        if not BALANCED_EXEMPT.search(q):
            for pat in LEADING_PATTERNS:
                if re.search(pat, q, re.I):
                    findings.append({
                        "rule": "LEADING_PHRASING",
                        "severity": "hard",
                        "where": where,
                        "detail": "Question presupposes a direction or uses loaded phrasing.",
                        "excerpt": q[:120],
                    })
                    break

        # 2. HYPOTHETICAL_SPECULATION
        for pat in HYPOTHETICAL_PATTERNS:
            if re.search(pat, q, re.I):
                findings.append({
                    "rule": "HYPOTHETICAL_SPECULATION",
                    "severity": "hard",
                    "where": where,
                    "detail": "Asks users to predict future behavior instead of recalling past actions.",
                    "excerpt": q[:120],
                })
                break

        # 3. DOUBLE_BARRELED
        if not BALANCED_EXEMPT.search(q) and not DOUBLE_BARRELED_IDIOM_EXEMPT.search(q):
            db_hit = False
            for pat in DOUBLE_BARRELED_PAIRS:
                if re.search(pat, q, re.I):
                    db_hit = True
                    break
            if db_hit:
                findings.append({
                    "rule": "DOUBLE_BARRELED",
                    "severity": "hard",
                    "where": where,
                    "detail": "Bundles two distinct attributes into one question.",
                    "excerpt": q[:120],
                })

        # 4. SCREENER_GIVEAWAY
        if sec == "screener" and is_yn and not LOGISTICS_EXEMPT.search(q):
            findings.append({
                "rule": "SCREENER_GIVEAWAY",
                "severity": "hard",
                "where": where,
                "detail": "Binary Yes/No eligibility question telegraphs the qualifying answer.",
                "excerpt": q[:120],
            })

        # 5. IMBALANCED_SCALE
        scale_err = check_scale_balance(opts)
        if scale_err:
            findings.append({
                "rule": "IMBALANCED_SCALE",
                "severity": "hard",
                "where": where,
                "detail": scale_err,
                "excerpt": f"{q[:80]} | options={opts}",
            })

        # 6. OVERLAPPING_RANGE
        range_err = check_numeric_ranges(opts)
        if range_err:
            findings.append({
                "rule": "OVERLAPPING_RANGE",
                "severity": "hard",
                "where": where,
                "detail": range_err,
                "excerpt": f"{q[:80]} | options={opts}",
            })

        # 7. CLOSED_INTERVIEW_TRAP
        if sec == "interview" and CLOSED_INTERVIEW_RE.search(q) and not LOGISTICS_EXEMPT.search(q):
            findings.append({
                "rule": "CLOSED_INTERVIEW_TRAP",
                "severity": "hard",
                "where": where,
                "detail": "Closed yes/no question in an interview guide invites one-word answers.",
                "excerpt": q[:120],
            })

    by_rule: dict[str, int] = {}
    for f in findings:
        by_rule[f["rule"]] = by_rule.get(f["rule"], 0) + 1

    return {
        "findings": findings,
        "summary": {
            "items_checked": len(items),
            "hard_count": sum(1 for f in findings if f["severity"] == "hard"),
            "by_rule": by_rule,
        },
    }


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/lint_questions.py <instrument.md>", file=sys.stderr)
        return 2
    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"File not found: {path}", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8")
    result = lint_text(text)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
