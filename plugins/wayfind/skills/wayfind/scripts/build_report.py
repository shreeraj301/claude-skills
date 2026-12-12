#!/usr/bin/env python3
"""Build the audit report and a self-contained comparison from measured evidence."""
import argparse
import base64
from collections import Counter, defaultdict
from html import escape
import json
from pathlib import Path


def md(value):
    return str(value).replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ").replace("<", "&lt;").replace(">", "&gt;")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def verdict(states):
    states = set(states)
    for status in ("Fail", "Needs human check", "Not tested"):
        if status in states:
            return status
    return "Pass" if "Pass" in states else "N/A"


def copy_decision(review, after=False):
    lines = review.get("lines", [])
    if after and not review.get("afterComplete"):
        return "Needs human check"
    if not after and not review.get("complete"):
        return "Needs human check"
    remaining = lines if not after else [r for r in lines if r.get("status") != "deleted"]
    return "Fail" if remaining else "Pass"


def groups(run, screen, judgments, after=False):
    rules = screen["rules"]
    outgoing = next((t for t in run["transitions"] if t["from"] == screen["id"]), None)
    incoming = next((t for t in run["transitions"] if t["to"] == screen["id"]), None)
    merged = dict(rules)
    if outgoing:
        merged["W3.2"] = outgoing["rules"]["W3.2"]
    if incoming:
        for k in ("W3.1", "W3.4"):
            merged[k] = incoming["rules"][k]
    merged["W4"] = {"status": copy_decision(judgments.get(screen["id"], {}), after)}
    # A run that stopped early (for example a control hidden behind a menu at one
    # viewport) can leave rules unmeasured. Report them as Not tested instead of crashing.
    for k in ("W1.1", "W1.2", "W1.3", "W2.1", "W3.3"):
        merged.setdefault(k, {"status": "Not tested"})
    required = [merged[k]["status"] for k in ("W1.1", "W1.2", "W1.3", "W2.1", "W3.3", "W4")]
    required.extend(v["status"] for k, v in merged.items() if k in ("W3.1", "W3.2", "W3.4"))
    where = " / ".join(k + " " + merged[k]["status"] for k in ("W1.1", "W1.2", "W1.3"))
    back = " / ".join(k + " " + merged[k]["status"] for k in ("W3.1","W3.2","W3.3","W3.4") if k in merged)
    state = verdict(required)
    if run.get("error") and state != "Fail":
        state = "Not tested"
    return [where, merged["W2.1"]["status"], back, merged["W4"]["status"], state]


def key(run):
    return (run["viewport"]["width"], run["viewport"]["height"], run["mode"])


def matching_runs(evidence):
    return {key(r):r for r in evidence.get("runs", [])}


def screenshot(root, filename):
    try:
        if not filename:
            return ""
        root = root.resolve()
        image = (root / filename).resolve()
        if root not in image.parents or image.suffix.lower() != ".png" or image.stat().st_size > 10_000_000:
            return ""
        data = image.read_bytes()
        return base64.b64encode(data).decode() if data.startswith(b"\x89PNG\r\n\x1a\n") else ""
    except OSError:
        return ""


def summary(evidence, judgment, after=False):
    by_screen = defaultdict(list)
    for run in evidence.get("runs", []):
        for s in run["screens"]:
            by_screen[s["id"]].append(groups(run, s, judgment, after)[-1])
    expected_runs = len(evidence.get("runs", []))
    passes = sum(len(v) == expected_runs and all(s == "Pass" for s in v) for v in by_screen.values())
    return f"{passes} of {len(by_screen)}"


def compare(before, after, root1, root2, judgments):
    out, cards = [], []
    if not after:
        return ["W5: Not tested. No after run was supplied."], []
    before_runs, after_runs = matching_runs(before), matching_runs(after)
    if before.get("source") != after.get("source") or set(before_runs) != set(after_runs):
        out.append("W5.1: Not tested. The source or run matrix changed.")
    for run_id, a in before_runs.items():
        b = after_runs.get(run_id)
        label = f"{run_id[0]} × {run_id[1]}, cache {run_id[2]}"
        if not b:
            continue
        later = {s["id"]:s for s in b["screens"]}
        same_flow = [(s["id"],s["path"],s["heading"]) for s in a["screens"]] == [(s["id"],s["path"],s["heading"]) for s in b["screens"]]
        same_flow = same_flow and [(t["from"],t["to"]) for t in a["transitions"]] == [(t["from"],t["to"]) for t in b["transitions"]]
        if same_flow and not (a.get("error") or b.get("error")):
            status = verdict(groups(b, s, judgments, True)[-1] for s in b["screens"])
        else:
            status = "Not tested"
        out.append(f"- {label}, W5.1: {status}. " + ("Same screen identities and transitions." if same_flow else "The flow changed; review the rerun."))
        for s in a["screens"]:
            t = later.get(s["id"])
            if not t:
                out.append(f"- {label}, {md(s['heading'])}: W5.2 and W5.3 Not tested; after screen missing.")
                continue
            dropped = Counter(tuple(c) for c in s["controls"]) - Counter(tuple(c) for c in t["controls"])
            matched = s["viewport"] == t["viewport"] and abs(s["scrollY"] - t["scrollY"]) <= 1
            deleted = [r["line"] for r in judgments.get(s["id"], {}).get("lines", []) if r.get("status") == "deleted"]
            status = "Fail" if dropped else "Pass"
            note = "; missing " + md(list(dropped.elements())) if dropped else ""
            out.append(f"- {label}, {md(s['heading'])}: W5.2 inventory {status}{note}.")
            one, two = screenshot(root1, s.get("shot")), screenshot(root2, t.get("shot"))
            if one and two and matched:
                out.append(f"- {label}, {md(s['heading'])}: W5.3 Pass, matched screenshots.")
                items = "".join("<li><del>" + escape(line) + "</del></li>" for line in deleted)
                cards.append(f'<section><h2>{escape(s["heading"])} · {label}</h2><div class="pair"><figure><figcaption>Before</figcaption><img alt="Before screen" src="data:image/png;base64,{one}"><ul>{items}</ul></figure><figure><figcaption>After</figcaption><img alt="After screen" src="data:image/png;base64,{two}"></figure></div></section>')
            else:
                out.append(f"- {label}, {md(s['heading'])}: W5.3 Not tested; missing screenshots or viewport/scroll mismatch.")
    return out, cards


def run_report(args):
    before = load(args.before)
    after = load(args.after) if args.after else None
    judgment = load(args.judgments) if args.judgments else {}
    for review in judgment.values():
        for row in review.get("lines", []):
            if row.get("rule") not in {"W4.1","W4.2","W4.3","W4.4"} or row.get("status") not in {"proposed","deleted"} or any(not str(row.get(k,"")).strip() for k in ("line","why","type")):
                raise SystemExit("Copy findings need an exact line, valid W4 rule, type, reason, and proposed/deleted status.")
    out = [f"# wayfind report: {md(before['name'])}, {md(before.get('date',''))}", "",
           f"Flow: {md(before.get('flow') or before['name'])}",
           "Screens passing: "+summary(before,judgment)+(f" before, {summary(after,judgment,True)} after" if after else " (baseline)")]
    rules = []
    advisories = []
    fixes = {
        "W1.1": "Keep one visible level-one heading.",
        "W1.2": "Mark the current page or section semantically in the relevant navigation.",
        "W1.3": "Give the screen a distinct, descriptive title.",
        "W2.1": "Make one action visually primary or confirm that none is intentional.",
        "W3.1": "Check push versus replace and any redirect that runs on return.",
        "W3.2": "Preserve safe draft or filter state, scroll position, and any focus target named in the test.",
        "W3.3": "Keep one clearly named Back control in a consistent place.",
        "W3.4": "Compare the stable destination and restored state against browser Back, or label an intentional parent link.",
    }
    for name, evidence, is_after in [("Baseline", before, False), ("Rerun", after, True)]:
        if evidence is None:
            continue
        for run in evidence["runs"]:
            w,h,mode=key(run)
            out += ["",f"## {name}: {w} × {h}, {md(run.get('engine', 'chromium'))}, cache policy {mode}", ""]
            if run.get("error"):
                out += ["Run incomplete: "+md(run["error"]), ""]
            out += ["| Screen (URL) | Q1 Where | Q2 Forward | Q3 Back | Text | Result |","|---|---|---|---|---|---|"]
            for s in run["screens"]:
                out.append("| "+" | ".join(map(md,[f"{s['heading']} ({s['path']})",*groups(run,s,judgment,is_after)]))+" |")
                for k,r in s["rules"].items():
                    if k.endswith('.A') and r['status']=='Needs human check':
                        advisories.append(f'{k} on {s["heading"]}: {r["evidence"]}')
                    if r["status"]=="Fail":
                        rules.append((w,mode,s["id"],k,r,s.get("shot")))
            if run["transitions"]:
                out += ["", "| Transition | Browser Back | Observed lifecycle | In-app Back | Focus |", "|---|---|---|---|---|"]
            diagnostics=[]
            for t in run["transitions"]:
                rows=t["rules"]
                history=rows["W3.1"].get("evidence")
                cache=history.get("cache", {}) if isinstance(history,dict) else {}
                state=rows["W3.2"].get("evidence")
                focus=state.get("focus", {}).get("matched") if isinstance(state,dict) else None
                out.append("| "+" | ".join(map(md,[t["from"]+" → "+t["to"], rows["W3.1"]["status"], cache.get("observed", "not observed"), rows["W3.4"]["status"], {True:"Restored",False:"Lost",None:"Not tested"}[focus]]))+" |")
                if cache.get("reasons"):
                    diagnostics.append("- Browser cache diagnostics: "+md(", ".join(cache["reasons"])))
                for k,r in rows.items():
                    if r["status"]=="Fail":
                        rules.append((w,mode,t["from"]+" → "+t["to"],k,r, str(w)+"-"+mode+"/return-"+t["to"]+".png" if k=="W3.2" else r.get("evidence",{}).get("screenshot") if isinstance(r.get("evidence"), dict) else None))
            if diagnostics:
                out += ["", *diagnostics]
    out += ["","## Failures",""]
    for w,mode,screen,rule,r,shot in rules:
        out.append(f"- {rule} {r.get('code','')} on {md(screen)} ({w}px, cache {mode}). {md(json.dumps(r['evidence'],ensure_ascii=False))}" + (f" Evidence: {md(shot)}." if shot else "") + (f" Suggested next check: {fixes[rule]}" if rule in fixes else ""))
    if not rules:
        out.append("No measured failures in the executed checks.")
    if advisories:
        out += ['','## Advisories (not counted)','',*['- '+md(a) for a in dict.fromkeys(advisories)]]
    all_lines=[(screen,r) for screen,data in judgment.items() for r in data.get("lines",[])]
    out += ["","## Copy findings","",f"Lines proposed: {sum(r.get('status')=='proposed' for _,r in all_lines)}. Lines deleted: {sum(r.get('status')=='deleted' for _,r in all_lines) if after else 0}.","",
            "| Screen | Exact line | Type | Rule | Why | Status |","|---|---|---|---|---|---|"]
    for screen,row in all_lines:
        out.append("| "+" | ".join(map(md,[screen,row["line"],row["type"],row["rule"],row["why"],row["status"] if after else "proposed"]))+" |")
    proof,cards=compare(before,after,args.before.parent,args.after.parent if after else None,judgment)
    out += ["","## Proof","",*proof,"","## Not tested","",
            "Native mobile edge-swipe Back and real screen readers. A cache policy of available does not prove a restore. See each transition for untested behavior and the separate native cache fixture if supplied.",""]
    html = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>wayfind before and after</title><style>body{font:16px system-ui;margin:2rem;background:#f5f3ee;color:#121826}.pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}figure{margin:0}img{width:100%;display:block;border:1px solid}figcaption{margin-bottom:.5rem;font-weight:bold}section{margin:2rem 0}del{text-decoration-thickness:2px}</style><h1>wayfind before and after</h1>"""
    args.out.mkdir(parents=True,exist_ok=True)
    (args.out/"wayfind-report.md").write_text("\n".join(out),encoding="utf-8")
    (args.out/"wayfind-before-after.html").write_text(html+("".join(cards) or "<p>No matched before and after screenshots supplied.</p>"),encoding="utf-8")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("before",type=Path)
    cli.add_argument("--after",type=Path)
    cli.add_argument("--judgments",type=Path)
    cli.add_argument("--out",type=Path,required=True)
    run_report(cli.parse_args())
