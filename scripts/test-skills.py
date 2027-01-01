#!/usr/bin/env python3
"""Unified quick-tier and deterministic test runner for shreeraj301/claude-skills.

Covers:
  - Zip content verification (scripts/build-zips.py --check)
  - Gate 1: package completeness, LICENSE, NOTICE, credit line, CC-BY-NC-4.0,
            no secrets or private paths, version in CHANGELOG, bundled file links
  - P1:     spec-valid frontmatter, folder/name match, description <= 200 chars,
            no em dashes in frontmatter, body <= 500 lines and ~5,000 tokens
  - P2:     no agent-specific tool or product names in SKILL.md
  - P7:     script portability (no hardcoded user/OS paths or agent-specific paths)
  - Skill deterministic tests (unit/static tests, plus browser tests unless --quick)

Usage:
  python3 scripts/test-skills.py [--quick] [--json] [--skill <name>]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CREDIT_LINE = "Skill by Shreeraj Narwade, shreerajnarwade.com"
DESC_MAX = 200
BODY_MAX_LINES = 500
BODY_MAX_TOKENS_EST = 5500
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SPEC_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}

PRIVATE_PATTERNS = [
    (r"[A-Za-z]:\\Users\\", "Windows user path"),
    (r"/Users/[A-Za-z]", "macOS user path"),
    (r"/home/[a-z]", "Linux home path"),
    (r"\bsk-[A-Za-z0-9]{20,}", "API key-like token"),
    (r"ghp_[A-Za-z0-9]{20,}", "GitHub personal access token"),
    (r"AIza[0-9A-Za-z\-_]{35}", "Google API key"),
]

AGENT_TERMS = [
    r"\bClaude Code\b",
    r"\bsubagents?\b",
    r"AskUserQuestion",
    r"\bSkill tool\b",
    r"\bCodex\b",
    r"\bCursor\b",
    r"\bGemini\b",
    r"\bChatGPT\b",
    r"/mnt/user-data",
]

PORTABILITY_BAD = [
    (r"/usr/local/lib/nodejs", "hardcoded Node binary path"),
    (r"/Users/[A-Za-z]", "hardcoded macOS user path"),
    (r"/home/[a-z]", "hardcoded Linux home path"),
    (r"[A-Za-z]:\\Users\\", "hardcoded Windows user path"),
    (r"/mnt/user-data", "agent sandbox path"),
]


def parse_frontmatter(text: str) -> tuple[dict | None, str]:
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        return None, text
    top: dict = {}
    cur = None
    for line in m.group(1).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0] in " \t" and cur is not None:
            k, _, v = line.strip().partition(":")
            top[cur] = top[cur] if isinstance(top[cur], dict) else {}
            top[cur][k.strip()] = v.strip().strip("\"'")
        else:
            k, _, v = line.partition(":")
            cur = k.strip()
            top[cur] = v.strip().strip("\"'")
    return top, text[m.end():]


def estimate_tokens(text: str) -> int:
    # Conservative word/char hybrid estimate (~4 chars per token)
    return max(len(text.split()), len(text) // 4)


def check_gate1_and_p1(skill_dir: Path) -> tuple[list[str], list[str], dict]:
    g1: list[str] = []
    p1: list[str] = []
    meta: dict = {}
    md = skill_dir / "SKILL.md"
    if not md.is_file():
        return ["SKILL.md missing"], ["SKILL.md missing"], meta

    text = md.read_text(encoding="utf-8")
    fm, body = parse_frontmatter(text)
    if fm is None:
        return ["missing YAML frontmatter"], ["missing YAML frontmatter"], meta

    name = str(fm.get("name", ""))
    desc = str(fm.get("description", ""))
    lic = str(fm.get("license", ""))
    version = (fm.get("metadata") or {}).get("version") if isinstance(fm.get("metadata"), dict) else None
    lines = len(text.splitlines())
    tokens = estimate_tokens(body)
    meta = {
        "name": name,
        "version": version or "",
        "desc_chars": len(desc),
        "lines": lines,
        "est_tokens": tokens,
    }

    # P1 checks
    if name != skill_dir.name:
        p1.append(f"name '{name}' does not match folder '{skill_dir.name}'")
    if not NAME_RE.match(name) or len(name) > 64:
        p1.append("name must be lowercase letters, digits and single hyphens (<=64 chars)")
    if not desc:
        p1.append("description is empty")
    if len(desc) > DESC_MAX:
        p1.append(f"description is {len(desc)} chars (max {DESC_MAX})")
    if "\u2014" in desc:
        p1.append("description contains an em dash")
    extra = set(fm) - SPEC_FIELDS
    if extra:
        p1.append(f"non-spec frontmatter fields: {sorted(extra)}")
    if lines > BODY_MAX_LINES:
        p1.append(f"SKILL.md is {lines} lines (limit {BODY_MAX_LINES})")
    if tokens > BODY_MAX_TOKENS_EST:
        p1.append(f"SKILL.md body ~{tokens} tokens (budget ~5000)")

    # Gate 1 checks
    if "CC-BY-NC-4.0" not in lic:
        g1.append(f"license must be CC-BY-NC-4.0 (got '{lic}')")
    if CREDIT_LINE not in text:
        g1.append(f"SKILL.md missing credit line '{CREDIT_LINE}'")
    for req in ("LICENSE", "NOTICE", "CHANGELOG.md"):
        if not (skill_dir / req).is_file():
            g1.append(f"{req} missing")
    notice = skill_dir / "NOTICE"
    if notice.is_file() and CREDIT_LINE not in notice.read_text(encoding="utf-8"):
        g1.append("NOTICE missing credit line")
    cl = skill_dir / "CHANGELOG.md"
    if not version:
        g1.append("metadata.version missing")
    elif cl.is_file() and version not in cl.read_text(encoding="utf-8"):
        g1.append(f"version {version} not found in CHANGELOG.md")

    # Referenced files exist and bundled files are mentioned
    for ref in sorted(set(re.findall(r"\b((?:scripts|references|assets)/[\w./-]+\.\w+)", body))):
        if not (skill_dir / ref).is_file():
            g1.append(f"SKILL.md references missing file {ref}")
    # Collect all text in SKILL.md, references/, and scripts/ for transitive reachability
    searchable_texts: dict[str, str] = {"SKILL.md": body}
    for sub in ("references", "scripts"):
        sub_dir = skill_dir / sub
        if sub_dir.is_dir():
            for f in sorted(sub_dir.rglob("*")):
                if f.is_file() and "__pycache__" not in f.parts and not f.name.startswith("."):
                    try:
                        searchable_texts[f"{sub}/{f.relative_to(sub_dir).as_posix()}"] = f.read_text(encoding="utf-8")
                    except UnicodeDecodeError:
                        pass

    for sub in ("scripts", "references", "assets"):
        sub_dir = skill_dir / sub
        if sub_dir.is_dir():
            for f in sorted(sub_dir.iterdir()):
                if f.is_file() and not f.name.startswith(".") and f.name != "__pycache__":
                    rel = f"{sub}/{f.name}"
                    stem = f.stem
                    mentioned = any(
                        (rel in txt or f.name in txt or (sub == "scripts" and f.suffix == ".py" and re.search(rf"\b(?:import|from)\s+{re.escape(stem)}\b", txt)))
                        for key, txt in searchable_texts.items()
                        if key != rel
                    )
                    if not mentioned:
                        g1.append(f"{rel} is never mentioned in SKILL.md or referenced by any bundled script/reference")

    # No secrets or private paths anywhere in skill_dir
    for f in sorted(skill_dir.rglob("*")):
        if not f.is_file() or "__pycache__" in f.parts:
            continue
        try:
            content = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pat, label in PRIVATE_PATTERNS:
            if re.search(pat, content):
                g1.append(f"{f.relative_to(skill_dir)}: contains {label}")

    return g1, p1, meta


def check_p2(skill_dir: Path) -> list[str]:
    md = skill_dir / "SKILL.md"
    if not md.is_file():
        return ["SKILL.md missing"]
    _, body = parse_frontmatter(md.read_text(encoding="utf-8"))
    issues = []
    for pat in AGENT_TERMS:
        m = re.search(pat, body)
        if m:
            issues.append(f"SKILL.md names agent-specific term '{m.group(0)}'")
    return issues


def check_p7(skill_dir: Path) -> list[str]:
    issues = []
    scripts_dir = skill_dir / "scripts"
    if not scripts_dir.is_dir():
        return []
    for f in sorted(scripts_dir.rglob("*")):
        if not f.is_file() or "__pycache__" in f.parts:
            continue
        try:
            content = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pat, label in PORTABILITY_BAD:
            if re.search(pat, content):
                issues.append(f"scripts/{f.name}: {label}")
    return issues


def run_cmd(cmd: list[str], cwd: Path, env: dict | None = None, timeout: int = 120) -> tuple[bool, str]:
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd),
            env=env or os.environ.copy(),
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        out = (proc.stdout + "\n" + proc.stderr).strip()
        tail = "\n".join(out.splitlines()[-8:])
        return proc.returncode == 0, tail
    except Exception as exc:
        return False, str(exc)


def deterministic_tests_for(skill_name: str, quick: bool) -> list[tuple[str, list[str], bool]]:
    """Return list of (label, command, needs_browser) for a skill."""
    tests: list[tuple[str, list[str], bool]] = []
    if skill_name == "receipts":
        p = REPO_ROOT / "tests" / "receipts" / "test_receipts.py"
        if p.is_file():
            tests.append(("unit:test_receipts.py", [sys.executable, str(p)], False))
    elif skill_name == "agent-legible":
        p = REPO_ROOT / "plugins" / "agent-legible" / "tests" / "run_static.py"
        if p.is_file():
            tests.append(("static:run_static.py", [sys.executable, str(p)], False))
    elif skill_name == "wayfind":
        p = REPO_ROOT / "plugins" / "wayfind" / "tests" / "eval.mjs"
        if p.is_file():
            tests.append(("unit:eval.mjs --unit", ["node", str(p), "--unit"], False))
            if not quick:
                tests.append(("browser:eval.mjs", ["node", str(p)], True))
    elif skill_name == "squeeze":
        p = REPO_ROOT / "plugins" / "squeeze" / "tests" / "eval.mjs"
        if p.is_file() and not quick:
            tests.append(("browser:eval.mjs", ["node", str(p)], True))
    elif skill_name == "handoff-set":
        p = REPO_ROOT / "plugins" / "handoff-set" / "tests" / "eval.mjs"
        if p.is_file() and not quick:
            tests.append(("browser:eval.mjs", ["node", str(p)], True))

    # Also run tools/gatecheck.py if tests/gate.json exists inside the skill or plugin
    for gpath in (
        REPO_ROOT / "plugins" / skill_name / "skills" / skill_name / "tests" / "gate.json",
        REPO_ROOT / "plugins" / skill_name / "tests" / "gate.json",
    ):
        if gpath.is_file():
            tests.append(("gate:gate.json", [sys.executable, str(REPO_ROOT / "tools" / "gatecheck.py"), str(gpath.parent.parent)], False))
            break
    return tests


def hash_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="Skip browser-dependent tests (for headless CI without Playwright)")
    parser.add_argument("--json", action="store_true", help="Print JSON summary")
    parser.add_argument("--skill", help="Run for a single skill name")
    args = parser.parse_args()

    # 1. Zip content check
    zip_ok, zip_out = run_cmd([sys.executable, str(REPO_ROOT / "scripts" / "build-zips.py"), "--check"], REPO_ROOT)

    skill_dirs = sorted((REPO_ROOT / "plugins").glob("*/skills/*"))
    if args.skill:
        skill_dirs = [d for d in skill_dirs if d.name == args.skill]
        if not skill_dirs:
            print(f"Skill not found: {args.skill}", file=sys.stderr)
            return 2

    results = []
    any_fail = not zip_ok

    for sdir in skill_dirs:
        sname = sdir.name
        g1, p1, meta = check_gate1_and_p1(sdir)
        p2 = check_p2(sdir)
        p7 = check_p7(sdir)

        det_results = []
        for label, cmd, _needs_browser in deterministic_tests_for(sname, args.quick):
            ok, out = run_cmd(cmd, REPO_ROOT)
            det_results.append({"name": label, "pass": ok, "tail": out})

        skill_ok = not g1 and not p1 and not p2 and not p7 and all(d["pass"] for d in det_results)
        if not skill_ok:
            any_fail = True

        results.append({
            "skill": sname,
            "meta": meta,
            "gate1": {"pass": not g1, "issues": g1},
            "p1": {"pass": not p1, "issues": p1},
            "p2": {"pass": not p2, "issues": p2},
            "p7": {"pass": not p7, "issues": p7},
            "tests": det_results,
            "pass": skill_ok,
        })

    payload = {
        "zips_check": {"pass": zip_ok, "output": zip_out},
        "skills": results,
        "all_pass": not any_fail,
    }

    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"build-zips --check: {'PASS' if zip_ok else 'FAIL'}")
        if not zip_ok:
            print(zip_out)
        print()
        print(f"{'Skill':<18} {'Ver':<7} {'G1':<5} {'P1':<5} {'P2':<5} {'P7':<5} {'Tests'}")
        print("-" * 76)
        for r in results:
            t_summary = "none" if not r["tests"] else ", ".join(
                f"{t['name']}={'PASS' if t['pass'] else 'FAIL'}" for t in r["tests"]
            )
            print(
                f"{r['skill']:<18} {r['meta'].get('version',''):<7} "
                f"{'PASS' if r['gate1']['pass'] else 'FAIL':<5} "
                f"{'PASS' if r['p1']['pass'] else 'FAIL':<5} "
                f"{'PASS' if r['p2']['pass'] else 'FAIL':<5} "
                f"{'PASS' if r['p7']['pass'] else 'FAIL':<5} "
                f"{t_summary}"
            )
            for k in ("gate1", "p1", "p2", "p7"):
                for iss in r[k]["issues"]:
                    print(f"    [{k.upper()}] {iss}")
            for t in r["tests"]:
                if not t["pass"]:
                    print(f"    [TEST {t['name']}] FAILED:")
                    for line in t["tail"].splitlines()[-4:]:
                        print(f"      {line}")

    return 0 if not any_fail else 1


if __name__ == "__main__":
    raise SystemExit(main())
