#!/usr/bin/env python3
"""Deterministic AI-generated UI component craft scanner.

Standard library only. Works on Linux, macOS, and Windows.

Usage:
  python3 scripts/craft_scan.py <file-or-dir> [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SCAN_EXTS = {".tsx", ".jsx", ".ts", ".js", ".vue", ".svelte", ".html", ".css"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", "__pycache__", "coverage"}
SKIP_FILE_RE = re.compile(r"(\.test\.|\.spec\.|\.stories\.|\.d\.ts$)", re.I)


def mask_comments(text: str) -> str:
    """Replace comment contents with spaces while preserving line numbers."""
    def repl(m: re.Match) -> str:
        return re.sub(r"[^\n]", " ", m.group(0))

    text = re.sub(r"\{/\*.*?\*/\}", repl, text, flags=re.S)
    text = re.sub(r"/\*.*?\*/", repl, text, flags=re.S)
    text = re.sub(r"<!--.*?-->", repl, text, flags=re.S)
    text = re.sub(r"(?<!:)//[^\n]*", repl, text)
    return text


def line_at(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def scan_file(path: Path, rel: str) -> list[dict]:
    raw = path.read_text(encoding="utf-8", errors="ignore")
    masked = mask_comments(raw)
    findings: list[dict] = []
    seen: set[tuple[str, int]] = set()

    def add(rule: str, severity: str, lineno: int, detail: str) -> None:
        key = (rule, lineno)
        if key in seen:
            return
        seen.add(key)
        findings.append({
            "rule": rule,
            "severity": severity,
            "where": f"{rel}:{lineno}",
            "detail": detail,
        })

    # 1. NOOP_HANDLER
    for m in re.finditer(r"\bon(?:Click|Submit|Change)\s*=\s*\{\s*(?:async\s*)?\([^)]*\)\s*=>\s*\{\s*\}\s*\}", masked):
        add("NOOP_HANDLER", "hard", line_at(masked, m.start()), "Empty no-op event handler")

    # 1b. NOOP_HANDLER, Vue template syntax: @click="() => {}" or v-on:click="async () => {}"
    for m in re.finditer(r"""(?:@|\bv-on:)(?:click|submit|change)(?:\.[\w.]+)?\s*=\s*["']\s*(?:async\s*)?(?:\([^)]*\)|[a-zA-Z_]\w*)\s*=>\s*\{\s*\}\s*["']""", masked):
        add("NOOP_HANDLER", "hard", line_at(masked, m.start()), "Empty no-op event handler (Vue template)")

    # 2. DEBUG_HANDLER
    for m in re.finditer(r"\bon(?:Click|Submit)\s*=\s*\{\s*(?:async\s*)?\([^)]*\)\s*=>\s*(?:\{\s*)?(?:console\.(?:log|debug|warn)|alert)\s*\(", masked):
        add("DEBUG_HANDLER", "hard", line_at(masked, m.start()), "Interactive handler only calls console.log or alert")

    # 3. DEAD_HREF
    for m in re.finditer(r"""\bhref\s*=\s*(?:["']#["']|["']javascript:void\(0\)["']|\{\s*["']#["']\s*\})""", masked, re.I):
        add("DEAD_HREF", "hard", line_at(masked, m.start()), "Dead placeholder href (# or javascript:void(0))")

    # 4. PLACEHOLDER_COPY
    for m in re.finditer(r"\b(Lorem\s+ipsum|dolor\s+sit\s+amet|John\s+Doe|Jane\s+Doe|Acme\s+Corp|foo@example\.com)\b", masked, re.I):
        add("PLACEHOLDER_COPY", "hard", line_at(masked, m.start()), f"Placeholder demo copy '{m.group(1)}' in component")

    # 5. JSX_TODO_VISIBLE
    for m in re.finditer(r">[^<{]*\b(TODO|FIXME|TBD)\b[^<}]*<", masked):
        add("JSX_TODO_VISIBLE", "hard", line_at(masked, m.start()), f"Visible '{m.group(1)}' marker rendered in UI markup")

    # 6. FAKE_LOADING_DELAY
    if "clearTimeout" not in masked:
        for m in re.finditer(r"\bsetTimeout\s*\([^;]{0,220}?\bset(?:Is)?(?:Loading|Submitting|Saving|Success)\s*\(", masked, re.S):
            add("FAKE_LOADING_DELAY", "hard", line_at(masked, m.start()), "Simulated setTimeout loading/submit delay in UI component")

    # 7. CLICKABLE_DIV
    for m in re.finditer(r"<(div|span)\b([^>]*\bonClick\s*=[^>]*)>", masked, re.S):
        attrs = m.group(2)
        has_role = bool(re.search(r"""\brole\s*=\s*["']button["']""", attrs))
        has_key = bool(re.search(r"\bonKey(?:Down|Up|Press)\s*=", attrs))
        if not (has_role and has_key):
            add("CLICKABLE_DIV", "hard", line_at(masked, m.start()), f"Clickable <{m.group(1)}> missing button semantics and keyboard handler")

    # 8. OUTLINE_NONE_NO_FOCUS
    for m in re.finditer(r"""(?:className|class)\s*=\s*["']([^"']*\boutline-none\b[^"']*)["']""", masked):
        cls = m.group(1) or ""
        if "focus-visible:" not in cls and "focus:ring" not in cls:
            add("OUTLINE_NONE_NO_FOCUS", "hard", line_at(masked, m.start()), "outline-none removes focus ring without a focus-visible replacement")
    for m in re.finditer(r"\boutline\s*:\s*(?:none|0)\b", masked):
        window = masked[max(0, m.start() - 120):min(len(masked), m.end() + 250)]
        if ":focus-visible" not in window:
            add("OUTLINE_NONE_NO_FOCUS", "hard", line_at(masked, m.start()), "CSS outline: none without :focus-visible replacement")

    # 9. Z_INDEX_WAR
    for m in re.finditer(r"\bz-\[\s*(9{3,}|[1-9]\d{3,})\s*\]|\bz-index\s*:\s*(9{3,}|[1-9]\d{3,})\b", masked):
        add("Z_INDEX_WAR", "hard", line_at(masked, m.start()), f"Extreme z-index value '{m.group(0).strip()}'")

    # 10. VIEWPORT_H_SCREEN
    for m in re.finditer(r"""(?<![a-zA-Z0-9_-])h-screen(?![a-zA-Z0-9_-])|\bheight\s*:\s*100vh\b""", masked):
        add("VIEWPORT_H_SCREEN", "hard", line_at(masked, m.start()), "Fixed 100vh / h-screen clips mobile browser chrome; use min-h-dvh / 100dvh")

    # 11. TRANSITION_ALL
    for m in re.finditer(r"""(?<![a-zA-Z0-9_-])transition-all(?![a-zA-Z0-9_-])|\btransition\s*:\s*all\b""", masked):
        add("TRANSITION_ALL", "hard", line_at(masked, m.start()), "transition-all animates layout properties; specify explicit properties")

    # 12. SLOP_GRADIENT_BLOB
    for m in re.finditer(r"""(?:className|class)\s*=\s*["']([^"']*)["']""", masked):
        cls = m.group(1)
        if re.search(r"\bbg-gradient-to-[a-z]+\b", cls) and re.search(r"\bfrom-(?:purple|indigo|fuchsia|violet)-", cls) and "blur-3xl" in cls:
            add("SLOP_GRADIENT_BLOB", "hard", line_at(masked, m.start()), "Decorative purple/indigo blur-3xl gradient blob cliche")
    for m in re.finditer(r"<(?:button|a)\b[^>]*\banimate-bounce\b[^>]*>", masked, re.S):
        add("SLOP_GRADIENT_BLOB", "hard", line_at(masked, m.start()), "animate-bounce on interactive button/CTA")

    # 13. INDEX_KEY_INTERACTIVE (review)
    for m in re.finditer(r"\.map\s*\(\s*\([^,]+,\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\)\s*=>", masked):
        idx_var = m.group(1)
        chunk = masked[m.start():m.start() + 350]
        if re.search(rf"\bkey\s*=\s*\{{\s*{re.escape(idx_var)}\s*\}}", chunk) and re.search(r"<(?:input|textarea|select|button)\b|\bon(?:Delete|Remove|Change)\b", chunk):
            add("INDEX_KEY_INTERACTIVE", "review", line_at(masked, m.start()), f"Array index '{idx_var}' used as key in interactive list")

    # 14. IMPORTANT_OVERRIDE (review)
    if path.suffix == ".css":
        for m in re.finditer(r"!important\b", masked):
            add("IMPORTANT_OVERRIDE", "review", line_at(masked, m.start()), "!important override in component CSS")

    return findings


def scan_target(target: Path) -> list[dict]:
    findings: list[dict] = []
    if target.is_file():
        return scan_file(target, target.name)
    for f in sorted(target.rglob("*")):
        if not f.is_file():
            continue
        if any(part in SKIP_DIRS for part in f.relative_to(target).parts):
            continue
        if f.suffix not in SCAN_EXTS or SKIP_FILE_RE.search(f.name):
            continue
        rel = f.relative_to(target).as_posix()
        findings.extend(scan_file(f, rel))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", help="Component file or directory to scan")
    parser.add_argument("--json", action="store_true", help="Output JSON findings")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    if not target.exists():
        print(json.dumps({"error": f"Target not found: {target}"}), file=sys.stderr)
        return 2

    findings = scan_target(target)
    if args.json:
        print(json.dumps({"findings": findings}, indent=2))
    else:
        if not findings:
            print("CLEAN: 0 findings")
        for f in findings:
            print(f"[{f['severity'].upper()}] {f['rule']} at {f['where']}: {f['detail']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
