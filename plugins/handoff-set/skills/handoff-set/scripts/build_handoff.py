"""Build a scoped handoff and issue only when confirmable checks pass."""
import argparse
from hashlib import sha256
from collections import Counter
from datetime import date
import json
from pathlib import Path
from urllib.parse import urlsplit
from build_tokens import export

STATES = ["default","loading","refreshing","first-use empty","no results","full error","partial error","offline","no permission","missing data","missing images","long text","1 vs 1,000+ items","translated text","success with undo"]
STATUSES={"BUILT","DESIGNED ELSEWHERE","NOT NEEDED","MISSING"}


def cell(value):
    return str(value if value is not None else "-").replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace("|","&#124;").replace("\n"," ")


def table(head, rows):
    yield "| "+" | ".join(head)+" |"
    yield "| "+" | ".join("---" for _ in head)+" |"
    for row in rows: yield "| "+" | ".join(cell(x) for x in row)+" |"


def write(path, *lines):
    path.write_text("\n".join(lines)+"\n",encoding="utf8")


def main(out):
    load=lambda name: json.loads((out/name).read_text(encoding="utf8"))
    config,base=load("manifest.json"),load("baseline.json")
    selftest=load("self-test/match.json") if (out/"self-test/match.json").is_file() else None
    findings={h:[] for h in range(1,8)}
    blocking=Counter()
    def flag(h,code,note):
        findings[h].append(f"{code}: {note}")
        blocking[h]+=1
    if config.get("sourceCoverageConfirmed") is not True:
        flag(1,"NOT VERIFIED","Route inventory not confirmed against the scoped source.")
    if config.get("dataCoverageConfirmed") is not True:
        flag(2,"UNCLASSIFIED_DATA","Source inventory not confirmed.")
    screens=config["screens"]
    declared={s["path"] for s in screens}
    declared|={i.get("path",s["path"]) for s in screens for i in s["states"] if i["status"]=="BUILT"}
    built=Counter()
    for row in base["records"]:
        if not row["present"]:
            flag(1,"BROKEN_LINK",f"{row['screen']} / {row['state']} at {row['width']} px (HTTP {row['status']})")
        if row["present"]:built[(row["screen"],row["state"])]+=1
        for l in row["links"]:
            if l not in declared and urlsplit(l).path not in declared:flag(1,"MISSING_SCREEN",f"{row['screen']} links to {l}")
    screen_rows=[]
    not_built=list(config.get("notBuilt",[]))
    dispositions={(x.get("screen"),x.get("id")) for x in not_built if x.get("reason")}
    if config.get("auditControls") is not True:flag(3,"NOT TESTED","No sandboxed control audit requested.")
    actions={(i["screen"],i["id"]):i for i in base["interactions"] if i["outcome"] in {"CHANGED","NO CHANGE","BLOCKED"}}
    observed_controls={(r["screen"],c["id"] or "(unkeyed) "+c["name"]) for r in base["records"] for c in r["controls"]}
    for screen,id in sorted(observed_controls):
        if (screen,id) in dispositions:continue
        a=actions.get((screen,id))
        if not a:flag(3,"NOT TESTED",f"{screen} / {id} needs an allowlisted test or a written disposition.")
        elif a["outcome"]=="NO CHANGE":flag(3,"DEAD_CONTROL",f"{screen} / {id}")
        elif a["outcome"]=="BLOCKED":flag(3,"BLOCKED",f"{screen} / {id}; no request sent; record a disposition.")
    for s in screens:
        if not s.get("entry") or not s.get("purpose"):flag(1,"ORPHAN_ROUTE",s["path"])
        elif s["entry"]=="ORPHAN" and not s.get("orphanDisposition"):flag(1,"ORPHAN_ROUTE",s["path"])
        shots=[f"[{r['width']} px]({r['shot']})" for r in base["records"] if r["screen"]==s["id"] and r["state"]=="default" and r["shot"]]
        screen_rows.append((s["id"],s["path"],s.get("purpose"),s.get("entry"),", ".join(shots)))
    state_rows=[]
    for s in screens:
        values={x["name"]:x for x in s["states"]}
        if len(values)!=len(s["states"]):flag(4,"UNACCOUNTED_STATE",f"{s['id']}: duplicate named states")
        for name in STATES:
            state=values.get(name,{})
            status=state.get("status")
            evidence=state.get("evidence") or state.get("path")
            state_rows.append((s["id"],name,status or "UNACCOUNTED",evidence))
            if status not in STATUSES or not evidence or status=="BUILT" and built[(s["id"],name)]!=2:
                flag(4,"UNACCOUNTED_STATE",f"{s['id']} / {name}")
            if status=="MISSING" and (s["id"],"state:"+name) not in dispositions:
                flag(4,"UNACCOUNTED_STATE",f"{s['id']} / {name} missing from Not built; use state-sheet.")
    data=config.get("data",[])
    for d in data:
        if d.get("kind") not in {"REAL","MOCK","STUB"}:flag(2,"UNCLASSIFIED_DATA",d["id"])
        if d.get("kind") in {"MOCK","STUB"} and not (d.get("type") and "sample" in d and d.get("screens") and d.get("source")):
            flag(2,"NO_CONTRACT",d["id"])
    token_n,raw_n=export(base,out)
    if not config.get("tokenReviewConfirmed") or raw_n and not config.get("tokenOneOffReview"):
        flag(5,"UNTOKENISED_VALUE","Review candidate roles and visible one-off or unsupported values.")
    raw_motion={(r["screen"],x.get("target") or "(unkeyed)",x.get("property") or "(scripted)") for r in base["records"] for x in r["motion"]}
    for r in base["records"]:
        for key,data_ in r["keys"].items():
            if not data_["visible"]:continue
            css=data_["css"]
            if any(x.strip() not in {"0s","0ms"} for x in css["transitionDuration"].split(",")):
                raw_motion.add((r["screen"],key,css["transitionProperty"]))
            if css["animationName"]!="none":raw_motion.add((r["screen"],key,css["animationName"]))
    motion=config.get("motion",[])
    confirmed={(x["screen"],x["target"],x["property"]) for x in motion if all(k in x for k in ("trigger","from","to","durationMs","easing","delayMs","reducedMotion"))}
    for x in sorted(raw_motion-confirmed): flag(6,"UNDOCUMENTED_MOTION"," / ".join(x))
    if not config.get("motionReviewConfirmed"):flag(6,"NOT VERIFIED","Audit inactive or code-defined motion and reduced-motion behavior.")
    proof={k:sha256((out/f"{k}.json").read_bytes()).hexdigest() for k in ("manifest","baseline")}
    specproof=load("spec-proof.json") if (out/"spec-proof.json").is_file() else {}
    if not selftest or selftest.get("proof")!=proof or selftest["snags"] or not selftest["checks"] or any(specproof.get(k)!=v for k,v in proof.items()) or specproof.get("checks")!=selftest["checks"]:
        flag(7,"SPEC_SELF_TEST_FAILED","Generated Playwright spec and matching prototype comparison proof are missing, stale, or failed.")
    findings[3]+=[f"{x['outcome']}: {x['screen']} / {x['id']}"+(f" ({len(x['blocked'])} requests prevented)" if x.get("blocked") else "") for x in base["interactions"]]
    issued=not any(blocking.values()) and not config.get("synthetic")
    status=f"Issued for build, {date.today().isoformat()}" if issued else ("Synthetic evaluation only; not issued." if config.get("synthetic") else "Draft; not issued.")
    write(out/"SCREENS.md","# Screens","",*table(["Screen","URL","Purpose","Entry","Evidence"],screen_rows))
    write(out/"DATA.md","# Data","",*table(["Source","Classification","Contract","Sample","Screens","Endpoint or decision"],[(d["id"],d.get("kind"),d.get("type"),json.dumps(d.get("sample"),ensure_ascii=False),", ".join(d.get("screens",[])),d.get("source")) for d in data]))
    write(out/"STATES.md","# States","",*table(["Screen","State","Status","Trigger, source or decision"],state_rows))
    write(out/"INTERACTIONS.md","# Motion","",*table(["Screen","Target","Trigger","Property","From","To","Duration ms","Easing","Delay ms","Reduced motion"],[(x.get("screen"),x.get("target"),x.get("trigger"),x.get("property"),x.get("from"),x.get("to"),x.get("durationMs"),x.get("easing"),x.get("delayMs"),x.get("reducedMotion")) for x in motion]))
    write(out/"HANDOFF.md","# "+cell(config.get("name","Prototype handoff")),"",status,"","Development command: "+cell(config.get("devCommand","Not recorded.")),"","[Screens](SCREENS.md) · [Data](DATA.md) · [States](STATES.md) · [Tokens](TOKENS.md) · [Interactions](INTERACTIONS.md) · [Acceptance spec](handoff.spec.ts) · [Report](handoff-report.md)","","## Not built","",*[f"- {cell(x['screen'])} / {cell(x['id'])}: {cell(x['reason'])}" for x in not_built],"","## Open questions","",*[f"- {cell(q)}" for q in config.get("openQuestions",[])])
    n=Counter(d.get("kind","UNKNOWN") for d in data)
    write(out/"handoff-report.md","# Handoff-set report","",status,"",f"Screens: {len(screens)}. Data: {len(data)} (real {n['REAL']}, mock {n['MOCK']}, stub {n['STUB']}). Approved interactions observed: {len(base['interactions'])}. States inventoried: {len(state_rows)}. Token candidates: {token_n}. Self-comparison assertions: {selftest['checks'] if selftest else 'not run'}.","","| Rule | Result | Notes |","| --- | --- | --- |",*[f"| H{h} | {'Blocked / review' if blocking[h] else 'Pass in stated scope'} | {cell('; '.join(findings[h])) or 'No blockers'} |" for h in range(1,8)],"","Coverage is the reviewed manifest, measured key elements, declared variants and allowlisted interactions on Chromium, not every reachable state of the application. Unapproved interactions, external services, device Safari and unauthenticated filesystem coverage are not tested.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path)
    main(p.parse_args().out)
