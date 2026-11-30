#!/usr/bin/env python3
"""Deterministic taste-lock pattern scanner, drift detector, and journal validator."""

from __future__ import annotations

import argparse
import fnmatch
import json
import pathlib
import re
import subprocess
import sys
from dataclasses import dataclass, asdict
from typing import Any

DEFAULT_INCLUDES = [
    "*.tsx",
    "*.jsx",
    "*.ts",
    "*.js",
    "*.css",
    "*.scss",
    "*.sass",
    "*.less",
    "*.html",
    "*.vue",
    "*.svelte",
    "*.astro",
    "*.mdx",
]

DEFAULT_EXCLUDES = [
    "node_modules/**",
    ".git/**",
    ".next/**",
    ".nuxt/**",
    ".svelte-kit/**",
    ".astro/**",
    "dist/**",
    "build/**",
    "out/**",
    "coverage/**",
    ".taste-lock/**",
    "**/*.min.css",
    "**/*.min.js",
    "**/*.d.ts",
]

GENERIC_FONT_FAMILIES = {
    "serif",
    "sans-serif",
    "monospace",
    "cursive",
    "fantasy",
    "system-ui",
    "ui-sans-serif",
    "ui-serif",
    "ui-monospace",
    "ui-rounded",
    "emoji",
    "math",
    "fangsong",
    "inherit",
    "initial",
    "unset",
    "revert",
    "revert-layer",
}

JOURNAL_ID_RE = re.compile(r"\b(TL-[KLE]\d{2,})\b")
# Accepts [SUPERSEDED], [SUPERSEDED by TL-L04], [ARCHIVED], [RETIRED: reason], any case.
RETIRED_TAG_RE = re.compile(r"\[\s*(SUPERSEDED|ARCHIVED|RETIRED)\b[^\]]*\]", re.IGNORECASE)
JOURNAL_HEADING_RE = re.compile(
    r"^#{2,4}\s+(?:\[?(TL-[KLE]\d{2,})\]?)(.*)$",
    re.MULTILINE,
)
HEX_COLOR_RE = re.compile(
    r"(?<![&\w/#-])#([0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b"
)
CSS_FONT_FAMILY_RE = re.compile(r"font-family\s*:\s*([^;}\n`]+)", re.IGNORECASE)
JSX_FONT_FAMILY_RE = re.compile(
    r"fontFamily\s*:\s*['\"]([^'\"]+)['\"]", re.IGNORECASE
)
TW_ARBITRARY_FONT_RE = re.compile(r"font-\[['\"]?([^'\"\]]+)['\"]?\]")
ALLOW_MARKER_RE = re.compile(r"taste-lock-allow:\s*(TL-E\d{2,})")


@dataclass
class Finding:
    rule_id: str
    kind: str  # "killed", "disguised", "token-drift", "forbidden-property"
    file: str
    line: int
    match: str
    message: str
    replacement: str


def find_project_root(start: pathlib.Path) -> pathlib.Path:
    cur = start.resolve()
    for candidate in [cur, *cur.parents]:
        if (candidate / ".taste-lock").is_dir():
            return candidate
    return cur


def normalize_hex(raw_hex: str) -> str:
    h = raw_hex.strip().lower()
    if not h.startswith("#"):
        h = "#" + h
    body = h[1:]
    if len(body) in (3, 4):
        body = "".join(ch * 2 for ch in body)
    return "#" + body[:6]


def matches_any_glob(rel_posix: str, globs: list[str]) -> bool:
    name = pathlib.PurePosixPath(rel_posix).name
    for pattern in globs:
        pat = pattern.replace("\\", "/")
        if pat.startswith("**/") and fnmatch.fnmatch(rel_posix, pat[3:]):
            return True
        if fnmatch.fnmatch(rel_posix, pat):
            return True
        if "/" not in pat and fnmatch.fnmatch(name, pat):
            return True
    return False


def is_excluded(rel_posix: str, excludes: list[str]) -> bool:
    for pat in excludes:
        norm = pat.replace("\\", "/").rstrip("/")
        if norm.endswith("/**"):
            prefix = norm[:-3]
            if rel_posix == prefix or rel_posix.startswith(prefix + "/"):
                return True
        if matches_any_glob(rel_posix, [norm]):
            return True
    return False


def strip_comments_preserving_lines(text: str, suffix: str) -> str:
    """Replace comment bodies with spaces while preserving newline counts and allow markers."""
    out = list(text)
    n = len(text)
    i = 0
    in_single = False
    in_double = False
    in_template = False

    def blank_span(start: int, end: int) -> None:
        snippet = text[start:end]
        if ALLOW_MARKER_RE.search(snippet):
            return
        for idx in range(start, end):
            if out[idx] != "\n":
                out[idx] = " "

    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""

        if in_single:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == "\n" or ch == "'":
                in_single = False
            i += 1
            continue
        if in_double:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == "\n" or ch == '"':
                in_double = False
            i += 1
            continue
        if in_template:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == "`":
                in_template = False
            i += 1
            continue

        if text.startswith("{/*", i):
            end = text.find("*/}", i + 3)
            end = n if end == -1 else end + 3
            blank_span(i, end)
            i = end
            continue
        if text.startswith("/*", i):
            end = text.find("*/", i + 2)
            end = n if end == -1 else end + 2
            blank_span(i, end)
            i = end
            continue
        if text.startswith("<!--", i):
            end = text.find("-->", i + 4)
            end = n if end == -1 else end + 3
            blank_span(i, end)
            i = end
            continue
        if ch == "/" and nxt == "/" and suffix not in {".css", ".scss", ".sass", ".less"}:
            prev = text[i - 1] if i > 0 else " "
            if prev != ":":  # keep URLs like https:// intact
                end = text.find("\n", i)
                end = n if end == -1 else end
                blank_span(i, end)
                i = end
                continue

        if ch == "'" and (i == 0 or not text[i - 1].isalnum()):
            in_single = True
        elif ch == '"':
            in_double = True
        elif ch == "`":
            in_template = True
        i += 1

    return "".join(out)


def parse_journal_ids(journal_path: pathlib.Path) -> tuple[dict[str, str], list[str]]:
    """Return mapping of TL-* ID -> status ('active' or 'superseded') and any parse notes."""
    ids: dict[str, str] = {}
    notes: list[str] = []
    if not journal_path.is_file():
        return ids, [f"Missing journal file: {journal_path}"]

    text = journal_path.read_text(encoding="utf-8-sig")
    for match in JOURNAL_HEADING_RE.finditer(text):
        entry_id = match.group(1)
        tail = match.group(2)
        status = "superseded" if RETIRED_TAG_RE.search(tail) else "active"
        ids[entry_id] = status
    if not ids:
        for found in JOURNAL_ID_RE.findall(text):
            ids.setdefault(found, "active")
    return ids, notes


def compile_matcher(spec: Any, default_kind: str) -> tuple[re.Pattern[str], str, str]:
    """Compile a string or dict signature spec into (regex, scope, note)."""
    if isinstance(spec, str):
        return re.compile(spec), "line", default_kind
    if not isinstance(spec, dict) or "pattern" not in spec:
        raise ValueError(f"Invalid pattern entry: {spec!r}")
    pat_text = spec["pattern"]
    kind = spec.get("kind", "regex")
    scope = spec.get("scope", "line")
    note = spec.get("note", default_kind)
    flags = re.IGNORECASE if spec.get("ignore_case") else 0
    if scope == "file":
        flags |= re.MULTILINE | re.DOTALL
    if kind == "literal":
        pat_text = re.escape(pat_text)
    elif kind != "regex":
        raise ValueError(f"Unsupported pattern kind '{kind}' in {spec!r}")
    return re.compile(pat_text, flags), scope, note


def validate_project_config(
    rules_path: pathlib.Path, journal_path: pathlib.Path
) -> tuple[dict[str, Any] | None, list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    if not rules_path.is_file():
        errors.append(f"Missing rules file: {rules_path}")
        return None, errors, warnings

    try:
        rules = json.loads(rules_path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        errors.append(f"Invalid JSON in {rules_path}: {exc}")
        return None, errors, warnings

    if not isinstance(rules, dict):
        errors.append(f"{rules_path} root must be a JSON object")
        return None, errors, warnings

    killed_rules = rules.get("killed_rules", [])
    if not isinstance(killed_rules, list):
        errors.append("rules.json: 'killed_rules' must be a list")
        return None, errors, warnings

    exceptions = rules.get("exceptions", {})
    if exceptions and not isinstance(exceptions, dict):
        errors.append("rules.json: 'exceptions' must be an object keyed by TL-E* ID")

    journal_ids, journal_notes = parse_journal_ids(journal_path)
    warnings.extend(journal_notes)

    seen_rule_ids: set[str] = set()
    for idx, rule in enumerate(killed_rules):
        if not isinstance(rule, dict):
            errors.append(f"killed_rules[{idx}] must be an object")
            continue
        rid = rule.get("id", "")
        if not rid or not re.fullmatch(r"TL-K\d{2,}", rid):
            errors.append(f"killed_rules[{idx}]: invalid or missing id '{rid}' (expected TL-K01 format)")
        if rid in seen_rule_ids:
            errors.append(f"Duplicate rule id '{rid}' in rules.json")
        seen_rule_ids.add(rid)

        if not rule.get("replacement"):
            errors.append(f"{rid or f'killed_rules[{idx}]'}: missing mandatory 'replacement' positive guidance")

        patterns = rule.get("patterns", [])
        disguised = rule.get("disguised_patterns", [])
        audit_only = bool(rule.get("audit_only", False))
        if not patterns and not disguised and not audit_only:
            warnings.append(f"{rid}: has no patterns or disguised_patterns (set audit_only: true if intentional)")

        for bucket_name, items in (("patterns", patterns), ("disguised_patterns", disguised)):
            if not isinstance(items, list):
                errors.append(f"{rid}.{bucket_name} must be a list")
                continue
            for item in items:
                try:
                    compile_matcher(item, bucket_name)
                except (re.error, ValueError) as exc:
                    errors.append(f"{rid}.{bucket_name}: {exc}")

        for allow_pat in rule.get("allow_line_patterns", []):
            try:
                re.compile(allow_pat)
            except re.error as exc:
                errors.append(f"{rid}.allow_line_patterns '{allow_pat}': {exc}")

        for exc_id in rule.get("exception_ids", []):
            if exceptions and exc_id not in exceptions:
                warnings.append(f"{rid}: references unknown exception_id '{exc_id}'")

    enabled_rule_ids = {
        r.get("id") for r in killed_rules if isinstance(r, dict) and r.get("enabled", True) is not False
    }
    if journal_ids:
        for jid, status in sorted(journal_ids.items()):
            if jid.startswith("TL-K") and status == "active" and jid not in seen_rule_ids:
                errors.append(f"Active journal entry {jid} has no rule in {rules_path.name}")
            elif jid.startswith("TL-K") and status == "active" and jid not in enabled_rule_ids:
                warnings.append(f"{jid} is active in the journal but its rule is disabled (enabled: false)")
            elif jid.startswith("TL-K") and status == "superseded" and jid in enabled_rule_ids:
                warnings.append(
                    f"{jid} is marked superseded in the journal but its rule is still enabled; "
                    "set \"enabled\": false or remove it from rules.json"
                )

    return rules, errors, warnings


def collect_target_files(
    project_root: pathlib.Path,
    rules: dict[str, Any],
    mode: str,
    explicit_files: list[str],
    since: str | None = None,
) -> tuple[list[pathlib.Path], list[str]]:
    notes: list[str] = []
    scan_cfg = rules.get("scan", {})
    includes = scan_cfg.get("include", DEFAULT_INCLUDES)
    excludes = scan_cfg.get("exclude", DEFAULT_EXCLUDES)

    candidates: list[pathlib.Path] = []
    if mode == "files":
        for raw in explicit_files:
            p = pathlib.Path(raw)
            if not p.is_absolute():
                p = project_root / p
            if p.is_dir():
                for child in sorted(p.rglob("*")):
                    if child.is_file():
                        candidates.append(child)
            elif p.is_file():
                candidates.append(p)
            else:
                notes.append(f"Skipped missing path: {raw}")
    elif mode == "diff":
        proc = subprocess.run(
            ["git", "-C", str(project_root), "status", "--porcelain", "-z", "-uall"],
            capture_output=True,
            text=False,
        )
        if proc.returncode != 0:
            notes.append("No git repository found; falling back to full project UI scan (--all).")
            mode = "all"
        else:
            if since:
                committed = subprocess.run(
                    ["git", "-C", str(project_root), "diff", "--name-only", "-z", "--diff-filter=d", f"{since}...HEAD"],
                    capture_output=True,
                    text=False,
                )
                if committed.returncode != 0:
                    err = committed.stderr.decode("utf-8", errors="replace").strip().splitlines()
                    notes.append(f"Could not diff against '{since}' ({err[0] if err else 'git error'}); scanned uncommitted changes only.")
                else:
                    for name in committed.stdout.split(b"\x00"):
                        if name:
                            cp = project_root / name.decode("utf-8", errors="replace")
                            if cp.is_file():
                                candidates.append(cp)
            else:
                notes.append("--diff checks uncommitted and untracked files only; add --since <base> (for example --since main) to include committed changes.")
            raw_entries = proc.stdout.split(b"\x00")
            i = 0
            while i < len(raw_entries):
                entry = raw_entries[i]
                if not entry:
                    i += 1
                    continue
                status = entry[:2].decode("utf-8", errors="replace")
                path_part = entry[3:].decode("utf-8", errors="replace")
                if "R" in status or "C" in status:
                    i += 1
                    if i < len(raw_entries) and raw_entries[i]:
                        path_part = raw_entries[i].decode("utf-8", errors="replace")
                if "D" not in status:
                    p = project_root / path_part
                    if p.is_file():
                        candidates.append(p)
                    elif p.is_dir():
                        for child in sorted(p.rglob("*")):
                            if child.is_file():
                                candidates.append(child)
                i += 1

    if mode == "all":
        for p in sorted(project_root.rglob("*")):
            if p.is_file():
                candidates.append(p)

    selected: list[pathlib.Path] = []
    seen: set[pathlib.Path] = set()
    for p in candidates:
        resolved = p.resolve()
        if resolved in seen:
            continue
        seen.add(resolved)
        try:
            rel_posix = resolved.relative_to(project_root.resolve()).as_posix()
        except ValueError:
            rel_posix = resolved.as_posix()

        if mode != "files":
            if is_excluded(rel_posix, excludes):
                continue
            if not matches_any_glob(rel_posix, includes):
                continue
        else:
            if is_excluded(rel_posix, [".taste-lock/**"]):
                continue
        selected.append(resolved)

    return selected, notes


def line_is_excepted(
    line_text: str,
    rel_posix: str,
    rule_id: str,
    allow_paths: list[str],
    allow_line_patterns: list[str],
    registered_exceptions: dict[str, Any],
) -> bool:
    if allow_paths and matches_any_glob(rel_posix, allow_paths):
        return True
    for pat in allow_line_patterns:
        if re.search(pat, line_text):
            return True
    marker = ALLOW_MARKER_RE.search(line_text)
    if marker:
        exc_id = marker.group(1)
        if exc_id in registered_exceptions:
            exc_obj = registered_exceptions[exc_id]
            exc_rules = exc_obj.get("rule_ids", [])
            if exc_rules and rule_id not in exc_rules:
                return False
            exc_paths = exc_obj.get("paths", [])
            if not exc_paths or matches_any_glob(rel_posix, exc_paths):
                return True
    return False


def scan_file(
    file_path: pathlib.Path,
    project_root: pathlib.Path,
    rules: dict[str, Any],
) -> list[Finding]:
    findings: list[Finding] = []
    try:
        raw_text = file_path.read_text(encoding="utf-8-sig")
    except (UnicodeDecodeError, OSError):
        return findings

    try:
        rel_posix = file_path.resolve().relative_to(project_root.resolve()).as_posix()
    except ValueError:
        rel_posix = file_path.as_posix()

    suffix = file_path.suffix.lower()
    clean_text = strip_comments_preserving_lines(raw_text, suffix)
    raw_lines = raw_text.splitlines()
    clean_lines = clean_text.splitlines()
    registered_exceptions = rules.get("exceptions", {})

    # One finding per distinct match, so a line holding two killed forms
    # (say `linear-gradient(` and `bg-clip-text`) reports both in one run.
    seen_hits: set[tuple[str, str, int, str]] = set()

    def add_finding(item: Finding) -> None:
        key = (item.rule_id, item.file, item.line, item.match.lower())
        if key not in seen_hits:
            seen_hits.add(key)
            findings.append(item)

    # 1. Check killed_rules (direct + disguised patterns)
    for rule in rules.get("killed_rules", []):
        if rule.get("enabled", True) is False:
            continue
        rid = rule["id"]
        replacement = rule["replacement"]
        rule_summary = rule.get("summary", rid)
        allow_paths = list(rule.get("allow_paths", []))
        for exc_id in rule.get("exception_ids", []):
            exc_obj = registered_exceptions.get(exc_id, {})
            allow_paths.extend(exc_obj.get("paths", []))
        allow_line_patterns = list(rule.get("allow_line_patterns", []))

        if allow_paths and matches_any_glob(rel_posix, allow_paths):
            continue

        for kind, bucket_key in (("killed", "patterns"), ("disguised", "disguised_patterns")):
            for spec in rule.get(bucket_key, []):
                regex, scope, note = compile_matcher(spec, kind)
                if scope == "file":
                    for match in regex.finditer(clean_text):
                        start_line = clean_text.count("\n", 0, match.start()) + 1
                        end_line = clean_text.count("\n", 0, match.end()) + 1
                        span_lines = raw_lines[start_line - 1 : end_line]
                        if any(
                            line_is_excepted(
                                ln, rel_posix, rid, allow_paths, allow_line_patterns, registered_exceptions
                            )
                            for ln in span_lines
                        ):
                            continue
                        excerpt = " ".join(match.group(0).split())[:120]
                        add_finding(
                            Finding(
                                rule_id=rid,
                                kind=kind,
                                file=rel_posix,
                                line=start_line,
                                match=excerpt,
                                message=f"{rule_summary} ({note})",
                                replacement=replacement,
                            )
                        )
                else:
                    for idx, clean_line in enumerate(clean_lines):
                        raw_line = raw_lines[idx] if idx < len(raw_lines) else clean_line
                        if line_is_excepted(
                            raw_line, rel_posix, rid, allow_paths, allow_line_patterns, registered_exceptions
                        ):
                            continue
                        match = regex.search(clean_line)
                        if match:
                            add_finding(
                                Finding(
                                    rule_id=rid,
                                    kind=kind,
                                    file=rel_posix,
                                    line=idx + 1,
                                    match=match.group(0)[:120],
                                    message=f"{rule_summary} ({note})",
                                    replacement=replacement,
                                )
                            )

    # 2. Check optional token_lock drift (palette, fonts, forbidden properties)
    token_lock = rules.get("token_lock", {})
    if token_lock.get("enabled"):
        drift_excludes = token_lock.get("allow_paths", [])
        if not (drift_excludes and matches_any_glob(rel_posix, drift_excludes)):
            allowed_colors_raw = token_lock.get("allowed_colors", [])
            if allowed_colors_raw:
                allowed_colors = {normalize_hex(c) for c in allowed_colors_raw}
                color_replacement = token_lock.get(
                    "color_replacement",
                    f"Use only locked palette hexes: {', '.join(allowed_colors_raw)}",
                )
                for idx, clean_line in enumerate(clean_lines):
                    raw_line = raw_lines[idx] if idx < len(raw_lines) else clean_line
                    if line_is_excepted(
                        raw_line, rel_posix, "TL-DRIFT-COLOR", drift_excludes, [], registered_exceptions
                    ):
                        continue
                    for match in HEX_COLOR_RE.finditer(clean_line):
                        prefix_slice = clean_line[max(0, match.start() - 12) : match.start()]
                        if any(tok in prefix_slice.lower() for tok in ("href=", "to=", "url(", "id=")):
                            continue
                        norm = normalize_hex(match.group(0))
                        if norm not in allowed_colors:
                            add_finding(
                                Finding(
                                    rule_id="TL-DRIFT-COLOR",
                                    kind="token-drift",
                                    file=rel_posix,
                                    line=idx + 1,
                                    match=match.group(0),
                                    message=f"Unapproved hex color {match.group(0)} outside locked palette",
                                    replacement=color_replacement,
                                )
                            )

            allowed_fonts_raw = token_lock.get("allowed_fonts", [])
            if allowed_fonts_raw:
                allowed_fonts = {f.strip().lower() for f in allowed_fonts_raw}
                font_replacement = token_lock.get(
                    "font_replacement",
                    f"Use only locked font families: {', '.join(allowed_fonts_raw)}",
                )
                for idx, clean_line in enumerate(clean_lines):
                    raw_line = raw_lines[idx] if idx < len(raw_lines) else clean_line
                    if line_is_excepted(
                        raw_line, rel_posix, "TL-DRIFT-FONT", drift_excludes, [], registered_exceptions
                    ):
                        continue
                    candidates_found: list[str] = []
                    for rx in (CSS_FONT_FAMILY_RE, JSX_FONT_FAMILY_RE, TW_ARBITRARY_FONT_RE):
                        for m in rx.finditer(clean_line):
                            candidates_found.append(m.group(1))
                    for decl in candidates_found:
                        if "var(" in decl:
                            continue
                        parts = [p.strip().strip("'\"") for p in decl.split(",")]
                        for part in parts:
                            low = part.lower()
                            if not low or low in GENERIC_FONT_FAMILIES:
                                continue
                            if low not in allowed_fonts:
                                add_finding(
                                    Finding(
                                        rule_id="TL-DRIFT-FONT",
                                        kind="token-drift",
                                        file=rel_posix,
                                        line=idx + 1,
                                        match=part,
                                        message=f"Unapproved font family '{part}' outside locked typography",
                                        replacement=font_replacement,
                                    )
                                )

            for prop_rule in token_lock.get("forbidden_properties", []):
                prop_name = prop_rule.get("property", "").strip()
                if not prop_name:
                    continue
                allow_values = {v.strip().lower() for v in prop_rule.get("allow_values", ["none", "initial", "unset"])}
                prop_rx = re.compile(rf"(?<![\w-]){re.escape(prop_name)}\s*:\s*([^;}}\n]+)", re.IGNORECASE)
                camel = re.sub(r"-([a-z])", lambda mm: mm.group(1).upper(), prop_name.lower())
                # React inline styles: style={{ boxShadow: "0 4px 8px #000" }} or boxShadow: theme.x
                jsx_rx = re.compile(
                    rf"(?<![\w-]){re.escape(camel)}\s*:\s*(?:([\"'`])(.*?)\1|([^,}}\n]+))"
                ) if camel != prop_name.lower() else None
                prop_id = prop_rule.get("id", f"TL-PROP-{prop_name.upper()}")
                prop_rep = prop_rule.get("replacement", f"Remove {prop_name} and use the locked surface rule.")
                for idx, clean_line in enumerate(clean_lines):
                    raw_line = raw_lines[idx] if idx < len(raw_lines) else clean_line
                    if line_is_excepted(raw_line, rel_posix, prop_id, drift_excludes, [], registered_exceptions):
                        continue
                    hits = [(m.group(0), m.group(1)) for m in prop_rx.finditer(clean_line)]
                    if jsx_rx is not None:
                        for m in jsx_rx.finditer(clean_line):
                            hits.append((m.group(0), m.group(2) if m.group(2) is not None else (m.group(3) or "")))
                    for whole, raw_val in hits:
                        val = raw_val.strip().strip("'\"`").lower()
                        if val and val not in allow_values:
                            add_finding(
                                Finding(
                                    rule_id=prop_id,
                                    kind="forbidden-property",
                                    file=rel_posix,
                                    line=idx + 1,
                                    match=whole[:120],
                                    message=f"Forbidden CSS property '{prop_name}: {raw_val.strip()}'",
                                    replacement=prop_rep,
                                )
                            )

    return findings


def format_findings_text(findings: list[Finding]) -> str:
    out = []
    for item in findings:
        out.append(
            f"  [{item.rule_id} | {item.kind}] {item.file}:{item.line} -> {item.match}\n"
            f"    Why flagged: {item.message}\n"
            f"    Use instead: {item.replacement}"
        )
    return "\n".join(out)


def run_hook(args: argparse.Namespace) -> int:
    """PostToolUse hook: exit 2 + stderr is what Claude Code feeds back to Claude."""
    payload: dict[str, Any] = {}
    try:
        raw = sys.stdin.read() if not sys.stdin.isatty() else ""
        payload = json.loads(raw) if raw.strip() else {}
    except (json.JSONDecodeError, OSError):
        payload = {}

    base = pathlib.Path(payload.get("cwd") or args.project)
    project_root = find_project_root(base)
    if not (project_root / ".taste-lock" / "rules.json").is_file():
        return 0  # Taste Lock not set up in this project: stay silent.

    rules, val_errors, _ = validate_project_config(
        project_root / ".taste-lock" / "rules.json", project_root / ".taste-lock" / "journal.md"
    )
    if val_errors or rules is None:
        print("Taste Lock: journal/rules invalid, scan skipped:\n  " + "\n  ".join(val_errors), file=sys.stderr)
        return 1  # non-blocking: shown to the user, not treated as a regression

    tool_input = payload.get("tool_input") or {}
    edited = tool_input.get("file_path") or tool_input.get("path")
    if edited:
        files, _ = collect_target_files(project_root, rules, "files", [edited])
        scan_cfg = rules.get("scan", {})
        includes = scan_cfg.get("include", DEFAULT_INCLUDES)
        excludes = scan_cfg.get("exclude", DEFAULT_EXCLUDES)
        kept = []
        for f in files:
            try:
                rel = f.relative_to(project_root.resolve()).as_posix()
            except ValueError:
                continue  # edited file is outside this project
            if matches_any_glob(rel, includes) and not is_excluded(rel, excludes):
                kept.append(f)
        files = kept
    else:
        files, _ = collect_target_files(project_root, rules, "diff", [])

    findings: list[Finding] = []
    for fpath in files:
        findings.extend(scan_file(fpath, project_root, rules))
    if not findings:
        return 0
    print(
        f"Taste Lock: {len(findings)} regression(s) against .taste-lock/journal.md. "
        "Fix them with the 'Use instead' guidance (or flag a user-approved exception) before continuing:\n"
        + format_findings_text(findings),
        file=sys.stderr,
    )
    return 2


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", default=".", help="Project root (or path inside project)")
    scope_group = parser.add_mutually_exclusive_group()
    scope_group.add_argument("--diff", action="store_true", help="Scan git-modified and untracked UI files")
    scope_group.add_argument("--all", action="store_true", help="Scan all matching UI files in project")
    scope_group.add_argument("--files", nargs="+", help="Explicit file(s) or directories to scan")
    parser.add_argument("--validate", action="store_true", help="Validate journal.md and rules.json consistency")
    parser.add_argument("--no-validate", action="store_true", help="Skip journal/rules validation before scanning")
    parser.add_argument("--json", action="store_true", help="Output structured JSON")
    parser.add_argument("--since", metavar="REF", help="With --diff: also scan files changed in commits since REF (git diff REF...HEAD)")
    parser.add_argument(
        "--hook",
        action="store_true",
        help="Claude Code PostToolUse mode: read the hook JSON on stdin, scan the edited file, "
        "print findings to stderr and exit 2 so Claude sees them. Silent no-op when the project has no .taste-lock/.",
    )
    args = parser.parse_args()

    if args.hook:
        return run_hook(args)

    project_root = find_project_root(pathlib.Path(args.project))
    taste_dir = project_root / ".taste-lock"
    rules_path = taste_dir / "rules.json"
    journal_path = taste_dir / "journal.md"

    rules: dict[str, Any] | None = None
    val_errors: list[str] = []
    val_warnings: list[str] = []

    if args.validate or not args.no_validate:
        rules, val_errors, val_warnings = validate_project_config(rules_path, journal_path)
    else:
        if rules_path.is_file():
            rules = json.loads(rules_path.read_text(encoding="utf-8-sig"))
        else:
            val_errors.append(f"Missing rules file: {rules_path}")

    if val_errors:
        if args.json:
            print(json.dumps({"ok": False, "validation_errors": val_errors, "warnings": val_warnings}, indent=2))
        else:
            for err in val_errors:
                print(f"ERROR: {err}", file=sys.stderr)
            for warn in val_warnings:
                print(f"WARN: {warn}", file=sys.stderr)
        return 1

    assert rules is not None

    if args.validate and not (args.diff or args.all or args.files):
        if args.json:
            print(json.dumps({"ok": True, "validation_errors": [], "warnings": val_warnings}, indent=2))
        else:
            print(f"OK: validated {journal_path.name} and {rules_path.name} ({len(rules.get('killed_rules', []))} rules)")
            for warn in val_warnings:
                print(f"WARN: {warn}")
        return 0

    mode = "files" if args.files else ("all" if args.all else "diff")
    files, scan_notes = collect_target_files(project_root, rules, mode, args.files or [], args.since)

    all_findings: list[Finding] = []
    for fpath in files:
        all_findings.extend(scan_file(fpath, project_root, rules))

    payload = {
        "ok": len(all_findings) == 0,
        "project": str(project_root),
        "mode": mode,
        "files_checked": len(files),
        "finding_count": len(all_findings),
        "warnings": val_warnings + scan_notes,
        "findings": [asdict(item) for item in all_findings],
    }

    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        for warn in val_warnings + scan_notes:
            print(f"NOTE: {warn}")
        print(f"Taste Lock scan ({mode}): checked {len(files)} file(s), found {len(all_findings)} regression(s).")
        if all_findings:
            print(format_findings_text(all_findings))

    return 2 if all_findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
