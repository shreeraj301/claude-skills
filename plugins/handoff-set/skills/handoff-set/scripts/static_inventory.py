"""Scoped source scan: name candidates, never claim browser behavior from code."""
import argparse
import json
import re
from pathlib import Path, PurePosixPath

APP = re.compile(r"(?:^|/)app/(.*?)(?:/)?page\.(?:js|jsx|ts|tsx)$")
PAGES = re.compile(r"(?:^|/)pages/(.+)\.(?:js|jsx|ts|tsx)$")
SVELTE = re.compile(r"(?:^|/)routes/(.*?)(?:/)?\+page\.(?:svelte|js|ts)$")
PATTERNS = {
    "mock-array": r"\[\s*\{[^{}]{0,1200}\}\s*,\s*\{[^{}]{0,1200}\}\s*,\s*\{",
    "mock-fixture": r"\b(?:import|require)\b[^\n]{0,180}[/\w-]\.json\b",
    "mock-generator": r"@faker-js/faker|\bfaker\b|\bMath\.random\s*\(",
    "mock-latency": r"\bsetTimeout\s*\(",
    "mock-storage": r"\blocalStorage\b",
    "mock-code": r"/(?:mock|fake|dummy|placeholder)[\w-]*|\b(?:mock|fake|dummy|placeholder)[A-Z]\w*|\bmsw\b",
    "source-call": r"\b(?:fetch|axios|useSWR|useQuery|useMutation|getServerSideProps|supabase|firebase)(?:\b|\s*\()|['\"]use server['\"]",
    "dead-empty": r"\bonClick\s*=\s*\{\s*(?:\([^)]*\)|\w+)?\s*=>\s*\{\s*\}",
    "dead-log": r"\bonClick\s*=\s*\{[^}\n]{0,120}console\.log\s*\(",
    "dead-link": r"""\bhref\s*=\s*['"](?:#|javascript:void\(0\))['"]""",
    "dead-todo": r"\b(?:onClick|onclick)\s*=\s*[^\n]{0,160}\bTODO\b",
    "state-branch": r"\b(?:isLoading|isFetching|isError|navigator\.onLine|isEmpty|hasPermission)\b",
    "motion-declaration": r"\b(?:transition(?:-duration)?|animation(?:-duration)?|gsap\.\w+|motion\.\w+)\s*[:(.]",
}
EXCLUDED = {".git", "node_modules", ".next", "dist", "build", "coverage", ".agents", ".codex", "handoff", "public"}
SOURCE = {".html", ".jsx", ".tsx", ".js", ".mjs", ".ts", ".svelte", ".css", ".vue"}


def routes(path, text):
    """Return (kind, url) pairs: 'file' for routes defined by the file system, 'link' for hrefs or path: values in code."""
    result = []
    for pattern in (APP, PAGES, SVELTE):
        m = pattern.search(path)
        if m:
            parts = [x for x in m[1].split("/") if x and not x.startswith(("(", "@"))]
            if parts and (parts[0] == "api" or parts[-1].startswith("_")):
                continue
            if parts and parts[-1] == "index":
                parts.pop()
            result.append(("file", "/" + "/".join(parts)))
    if path.endswith(".html"):
        result.append(("file", "/" if path == "index.html" else "/" + path))
    for m in re.finditer(r"""(?:\b(?:path|href|to)\s*[:=]\s*\{?\s*)['"`](/(?!/)[^'"`#?<>\s$]*)['"`]""", text):
        result.append(("link", m[1]))
    return sorted(set(result))


def _matches(link, route):
    """True when a link target fits a file route, treating [param] and :param segments as wildcards."""
    a = [x for x in link.rstrip("/").split("/") if x]
    b = [x for x in route.rstrip("/").split("/") if x]
    if b and b[-1].startswith("[..."):
        return len(a) >= len(b) - 1 and all(y.startswith(("[", ":")) or x == y for x, y in zip(a, b[:-1]))
    return len(a) == len(b) and all(y.startswith(("[", ":")) or x == y for x, y in zip(a, b))


def summarise(rows):
    screens = sorted({r["path"] for r in rows if r["kind"] == "file"})
    links = sorted({r["path"] for r in rows if r["kind"] == "link"})
    orphans = [s for s in screens if s != "/" and not any(_matches(l, s) for l in links)]
    unmatched = [l for l in links if screens and not any(_matches(l, s) for s in screens)]
    return {"screens": screens, "linkTargets": links, "orphanCandidates": orphans, "linksWithoutScreen": unmatched}


def scan(root):
    root=Path(root).resolve()
    files=[root] if root.is_file() else sorted(root.rglob("*"))
    found, route_rows = [], []
    for p in files:
        rel=p.name if root.is_file() else p.relative_to(root).as_posix()
        if any(part in EXCLUDED or part.startswith(".") for part in PurePosixPath(rel).parts): continue
        if p.is_symlink() or not p.is_file() or p.suffix not in SOURCE or p.stat().st_size>350_000: continue
        if not p.resolve().is_relative_to(root.parent if root.is_file() else root): continue
        text=p.read_text(encoding="utf8",errors="replace")
        route_rows.extend({"kind":kind,"path":url,"source":rel} for kind,url in routes(rel,text))
        for key,patt in PATTERNS.items():
            for hit in re.finditer(patt,text,re.MULTILINE):
                # Do not copy potentially sensitive samples or URLs into the report.
                found.append({"type":key,"file":rel,"line":text.count("\n",0,hit.start())+1})
    return {"mode":"static only",**summarise(route_rows),"routes":route_rows,"candidates":found,"notTested":["runtime links","browser actions","rendered states","computed tokens and motion","acceptance self-test"],"limitations":["Pattern matches are candidates, not verified classifications.","Orphan and unmatched-link lists come from source text only; links built at runtime are not seen.","Scope excludes dependency, build, hidden directories and files over 350 KB; dynamic routes need explicit review."]}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("--out",type=Path)
    args=parser.parse_args()
    if not args.source.exists(): parser.error("source path does not exist")
    data=json.dumps(scan(args.source),indent=2,ensure_ascii=False)+"\n"
    if args.out: args.out.write_text(data,encoding="utf8")
    else: print(data,end="")
