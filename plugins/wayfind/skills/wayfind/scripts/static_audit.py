#!/usr/bin/env python3
"""Best-effort HTML-only wayfind audit. This script does not render or run pages."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urljoin, urlparse


class Markup(HTMLParser):
    voids = {"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}

    def __init__(self):
        super().__init__()
        self.stack = []
        self.headings, self.navs, self.primaries, self.candidates = [], [], [], []
        self.title = ""

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        hide = "hidden" in a or a.get("aria-hidden")=="true" or bool(re.search(r"display:\s*none|visibility:\s*hidden",a.get("style",""),re.I))
        hidden = hide or tag in {"script","style","template"} or any(f["hidden"] for f in self.stack)
        nav = tag=="nav" or a.get("role")=="navigation"
        f = {"tag":tag,"a":a,"text":[],"hidden":hidden,"nav":[] if nav else None}
        if nav and not hidden:
            self.navs.append(f["nav"])
        parent_nav = next((parent["nav"] for parent in reversed(self.stack) if parent["nav"] is not None),None)
        if not hidden and parent_nav is not None and ((tag=="a" and "href" in a) or "aria-current" in a):
            parent_nav.append((a.get("href"),a.get("aria-current","")))
        if not hidden and not any(f["nav"] is not None or f["tag"]=="header" or f["a"].get("role")=="banner" for f in self.stack):
            default_submit = tag=="button" and "type" not in a and any(f["tag"]=="form" for f in self.stack)
            if "data-primary" in a or a.get("type")=="submit" or default_submit:
                self.primaries.append((tag,a.get("aria-label") or a.get("name") or a.get("value") or ""))
        if tag not in self.voids:
            self.stack.append(f)

    def handle_data(self,data):
        for f in self.stack:
            if not f["hidden"] and not any(p["hidden"] for p in self.stack):
                f["text"].append(data)

    def handle_endtag(self,tag):
        if not any(f["tag"]==tag for f in self.stack):
            return
        while self.stack:
            f=self.stack.pop()
            n=" ".join(" ".join(f["text"]).split())
            a=f["a"]
            if not f["hidden"]:
                if f["tag"]=="title":
                    self.title=n
                if (f["tag"]=="h1" or (a.get("role")=="heading" and a.get("aria-level")=="1")) and n:
                    self.headings.append(n)
                protected = {"table","nav","label","button","a"}
                if f["tag"] in {"p","small","span","aside","footer"} and n and not any(p["tag"] in protected or p["a"].get("aria-live") or p["a"].get("role") in {"alert","status","navigation"} for p in self.stack+[f]):
                    self.candidates.append(n)
            if f["tag"]==tag:
                break


def audit(source, url=None):
    m=Markup()
    m.feed(source)
    while m.stack:
        m.handle_endtag(m.stack[-1]["tag"])
    one = "Fail" if not m.headings else "Needs human check"
    nav = "N/A" if not m.navs else "Needs human check"
    if url and m.navs:
        current = urlparse(url)
        route = current.path.rstrip("/") or "/"

        def matches(href):
            if not href:
                return False
            link = urlparse(urljoin(url, href))
            target = link.path.rstrip("/") or "/"
            return (link.scheme, link.netloc) == (current.scheme, current.netloc) and (target == route or target != "/" and route.startswith(target + "/"))

        relevant = [landmark for landmark in m.navs if any(matches(href) for href, _ in landmark)]
        if relevant:
            markers = [[href for href, value in region if value in {"page","location","step"}] for region in relevant]
            nav = "Fail" if any(len(items) != 1 or not matches(items[0]) for items in markers) else "Needs human check"
        else:
            nav = "N/A"

    normal = lambda s: re.sub(r"[\W_]+"," ",s.lower()).strip()
    t,h = normal(m.title),normal(m.headings[0] if m.headings else "")
    title = "Needs human check" if m.title and h and (h in t or normal(re.split(r"\s[|:-]\s",m.title)[0]) in h) else "Fail" if m.title else "Not tested"
    clean=lambda s:str(s).replace("|","\\|").replace("<","&lt;").replace(">","&gt;").replace("\n"," ")
    return "\n".join([
      "# wayfind report: HTML-only", "", "No live browser: viewport and computed style are not verified.", "",
      "| Screen | Q1 Where | Q2 Forward | Q3 Back | Text | Result |",
      "|---|---|---|---|---|---|",
      f"| {clean(m.title or 'Pasted HTML')} | W1.1 {one}; W1.2 {nav}; W1.3 {title} | W2.1 Needs human check | W3: Not tested, needs a browser | W4 Needs human check | {'Fail' if 'Fail' in [one,nav,title] else 'Incomplete'} |",
      "", "## Static evidence", f"- Level-one headings: {clean(m.headings)}", f"- Navigation markers (href, aria-current): {clean(m.navs)}",
      f"- Explicit submit or primary candidates: {clean(m.primaries)}", "", "## Copy candidates for rubric review",
      *["- "+clean(line) for line in dict.fromkeys(m.candidates)], "", "## Not tested",
      "Browser history, runtime state, computed visibility and W5 rerun. Screenshot-only input also cannot establish aria-current or document title.",
      "", "For a live check: npm i -D playwright@1.65.2 && npx playwright install chromium",
      "Then: node <skill>/scripts/probe_flow.mjs flow.json evidence/", ""
    ])


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("html",type=Path)
    parser.add_argument("--out",type=Path)
    parser.add_argument("--url",help="Original URL, to resolve nav links")
    args=parser.parse_args()
    report=audit(args.html.read_text(encoding="utf-8"),args.url)
    if args.out:
        args.out.write_text(report,encoding="utf-8")
    else:
        print(report)
