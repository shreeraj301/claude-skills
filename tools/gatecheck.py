#!/usr/bin/env python3
"""Quick-tier checks from docs/SKILL-TESTING.md that need no agent.

Usage: python tools/gatecheck.py <skill-folder> [--json]

Runs Gate 1 (package), P1 (spec validator, if installed), P2 (agent-neutral
wording), Gate 5 (known answers), Gate 9 (read-only) and Gate 11 (same answer
twice). Gates 5, 9 and 11 need <skill>/tests/gate.json:

  {"command": ["python", "scripts/check.py", "{target}"],
   "fixtures": [{"path": "tests/fixtures/a.txt", "kind": "planted",
                 "expect_hard": ["RULE_ID"]},
                {"path": "tests/fixtures/b.txt", "kind": "clean"},
                {"path": "tests/fixtures/c.txt", "kind": "lookalike"}]}

The command must print JSON: {"findings": [{"rule": "...", "severity":
"hard" | "review" | "advisory", "where": "..."}]}.
Exit code 0 when every gate passes, 1 otherwise. Standard library only.
"""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

MIN = {"planted": 10, "clean": 5, "lookalike": 5}
DESC_MAX, BODY_MAX_LINES = 200, 500
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SPEC_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
PRIVATE = [r"[A-Za-z]:\\Users\\", r"/Users/[A-Za-z]", r"/home/[a-z]", r"\bsk-[A-Za-z0-9]{20,}", r"ghp_[A-Za-z0-9]{20,}"]
AGENT_TERMS = [r"\bClaude Code\b", r"\bsubagents?\b", r"AskUserQuestion", r"\bSkill tool\b",
               r"\bCodex\b", r"\bCursor\b", r"\bGemini\b", r"\bChatGPT\b", r"/mnt/user-data"]


def frontmatter(text):
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        return None, text
    top, cur = {}, None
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


def gate1(skill):
    out = []
    md = skill / "SKILL.md"
    if not md.exists():
        return ["SKILL.md missing"]
    text = md.read_text(encoding="utf-8")
    fm, body = frontmatter(text)
    if fm is None:
        return ["no YAML frontmatter"]
    name, desc = fm.get("name", ""), fm.get("description", "")
    if name != skill.name:
        out.append(f"name '{name}' does not match folder '{skill.name}'")
    if not NAME_RE.match(name) or len(name) > 64:
        out.append("name must be lowercase letters, digits and single hyphens, 64 characters or fewer")
    if not desc:
        out.append("description is empty")
    if len(desc) > DESC_MAX:
        out.append(f"description is {len(desc)} characters; limit {DESC_MAX}")
    extra = set(fm) - SPEC_FIELDS
    if extra:
        out.append(f"frontmatter fields outside the spec: {sorted(extra)}")
    if len(text.splitlines()) > BODY_MAX_LINES:
        out.append(f"SKILL.md is over {BODY_MAX_LINES} lines")
    for f in ("LICENSE", "NOTICE", "CHANGELOG.md"):
        if not (skill / f).exists():
            out.append(f"{f} missing")
    version = (fm.get("metadata") or {}).get("version") if isinstance(fm.get("metadata"), dict) else None
    cl = skill / "CHANGELOG.md"
    if version and cl.exists() and version not in cl.read_text(encoding="utf-8"):
        out.append(f"version {version} not found in CHANGELOG.md")
    if not version:
        out.append("metadata.version missing")
    for ref in set(re.findall(r"\b((?:scripts|references|assets)/[\w./-]+\.\w+)", body)):
        if not (skill / ref).exists():
            out.append(f"SKILL.md mentions {ref}, which does not exist")
    for sub in ("scripts", "references", "assets"):
        for f in sorted((skill / sub).glob("*")) if (skill / sub).is_dir() else []:
            if f.is_file() and f"{sub}/{f.name}" not in body:
                out.append(f"{sub}/{f.name} is never mentioned in SKILL.md")
    for f in skill.rglob("*"):
        if f.is_file() and "tests" not in f.parts and "evals" not in f.parts and f.suffix in {".md", ".py", ".mjs", ".js", ".json", ".txt", ""}:
            t = f.read_text(encoding="utf-8", errors="ignore")
            for pat in PRIVATE:
                if re.search(pat, t):
                    out.append(f"{f.relative_to(skill)} looks like it holds a private path or secret ({pat})")
    return out


def p1(skill):
    exe = shutil.which("agentskills") or shutil.which("skills-ref")
    if not exe:
        return None
    r = subprocess.run([exe, "validate", str(skill)], capture_output=True, text=True)
    return [] if r.returncode == 0 else [(r.stdout + r.stderr).strip()[:400]]


def p2(skill):
    text = (skill / "SKILL.md").read_text(encoding="utf-8") if (skill / "SKILL.md").exists() else ""
    _, body = frontmatter(text)
    return [f"SKILL.md names an agent-specific term: {m.group(0)}" for pat in AGENT_TERMS for m in [re.search(pat, body)] if m]


def tree_hash(root):
    h = hashlib.sha256()
    for f in sorted(Path(root).rglob("*")):
        if f.is_file() and "__pycache__" not in f.parts:
            h.update(str(f.relative_to(root)).encode())
            h.update(f.read_bytes())
    return h.hexdigest()


def run(skill, cmd, target):
    argv = [sys.executable if a in ("python", "python3") else a.replace("{target}", str(target)) for a in cmd]
    r = subprocess.run(argv, cwd=skill, capture_output=True, text=True, timeout=120)
    try:
        return r.stdout, json.loads(r.stdout).get("findings", []), None
    except Exception:
        return r.stdout, [], f"no JSON on stdout (exit {r.returncode}): {(r.stderr or r.stdout)[:200]}"


def known_answers(skill, cfg):
    g5, g9, g11 = [], [], []
    counts = {k: 0 for k in MIN}
    planted_total = planted_found = 0
    with tempfile.TemporaryDirectory() as tmp:
        for fx in cfg["fixtures"]:
            src = (skill / fx["path"]).resolve()
            work = Path(tmp) / fx["kind"] / src.name
            work.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, work)
            before_t, before_s = tree_hash(work.parent), tree_hash(skill)
            outs, findings, err = [], [], None
            for i in range(3):
                stdout, f, e = run(skill, cfg["command"], work)
                outs.append(stdout)
                if i == 0:  # Gate 5 judges the first run, before any damage a bad skill does
                    findings, err = f, e
            if err:
                g5.append(f"{fx['path']}: {err}")
                continue
            if tree_hash(work.parent) != before_t:
                g9.append(f"{fx['path']}: the target was changed by the run")
            if tree_hash(skill) != before_s:
                g9.append(f"{fx['path']}: the run wrote inside the skill folder")
            if len(set(outs)) != 1:
                g11.append(f"{fx['path']}: three runs gave different output")
            hard = sorted({f["rule"] for f in findings if f.get("severity") == "hard"})
            counts[fx["kind"]] = counts.get(fx["kind"], 0) + (len(fx.get("expect_hard", [])) if fx["kind"] == "planted" else 1)
            if fx["kind"] == "planted":
                for rule in fx.get("expect_hard", []):
                    planted_total += 1
                    planted_found += rule in hard
                    if rule not in hard:
                        g5.append(f"{fx['path']}: planted {rule} was missed")
            elif hard:
                g5.append(f"{fx['path']}: {fx['kind']} target got hard finding(s) {hard}")
    for kind, need in MIN.items():
        if counts.get(kind, 0) < need:
            g5.append(f"only {counts.get(kind, 0)} {kind} case(s); the standard needs {need}")
    if planted_total and planted_found * 10 < planted_total * 9:
        g5.append(f"found {planted_found} of {planted_total} planted defects; need 9 in 10")
    return g5, g9, g11, f"planted {planted_found} of {planted_total}"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    skill = Path(args[0]).resolve()
    res = {"Gate 1 package": gate1(skill), "P2 agent-neutral wording": p2(skill)}
    v = p1(skill)
    res["P1 spec validator"] = v if v is not None else "skipped: skills-ref not installed"
    cfg_path = skill / "tests" / "gate.json"
    note = ""
    if cfg_path.exists():
        g5, g9, g11, note = known_answers(skill, json.loads(cfg_path.read_text(encoding="utf-8")))
        res["Gate 5 known answers"], res["Gate 9 read-only"], res["Gate 11 same answer twice"] = g5, g9, g11
    else:
        for g in ("Gate 5 known answers", "Gate 9 read-only", "Gate 11 same answer twice"):
            res[g] = ["tests/gate.json missing, so this gate has no evidence"]
    failed = [g for g, v in res.items() if isinstance(v, list) and v]
    if "--json" in sys.argv:
        print(json.dumps({"skill": skill.name, "results": res, "failed": failed, "note": note}, indent=2))
    else:
        print(f"{skill.name}  ({note})")
        for g, v in res.items():
            status = "SKIP" if isinstance(v, str) else ("FAIL" if v else "pass")
            print(f"  {status}  {g}")
            for line in ([v] if isinstance(v, str) else v[:6]):
                print(f"        {line}")
            if isinstance(v, list) and len(v) > 6:
                print(f"        ... and {len(v) - 6} more")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
