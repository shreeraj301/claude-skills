"""Export supported observed values in DTCG 2025.10 form."""
from collections import defaultdict
from pathlib import Path
import json
import re


def typed(prop, value):
    if prop in {"color", "backgroundColor", "borderTopColor"}:
        m=re.fullmatch(r"rgba?\(([^)]+)\)",value)
        if m:
            n=[float(x) for x in re.findall(r"[-\d.]+",m[1])]
            if len(n) in {3,4}:
                return "color", {"colorSpace":"srgb","components":[x/255 for x in n[:3]],"alpha":n[3] if len(n)==4 else 1}
    elif prop=="fontFamily":
        return "fontFamily", [x.strip(" '\"") for x in value.split(",")]
    elif prop in {"fontWeight", "zIndex"}:
        if value.isdigit(): return ("fontWeight" if prop=="fontWeight" else "number"),int(value)
    elif prop in {"fontSize","lineHeight","letterSpacing","paddingTop","paddingRight","paddingBottom","paddingLeft","marginTop","marginBottom","gap","borderRadius"}:
        if value=="0": value="0px"
        m=re.fullmatch(r"(-?\d+(?:\.\d+)?)(px|rem)",value)
        if m: return "dimension", {"value":float(m[1]),"unit":m[2]}
    return None


def table_value(value):
    return str(value).replace("|","&#124;").replace("\n"," ")


def export(baseline,out):
    candidates=defaultdict(list)
    skipped=defaultdict(list)
    defaults={None,"auto","normal","none","","0px","rgba(0, 0, 0, 0)"}
    motion={"transitionProperty","transitionDuration","transitionDelay","transitionTimingFunction","animationName","animationDuration","animationTimingFunction","animationDelay"}
    for row in baseline["records"]:
        for key,data in row["keys"].items():
            if not data["visible"]: continue
            location=f"{row['screen']}/{row['state']}/{key}@{row['width']}px"
            for prop,value in data["css"].items():
                if prop in motion or value in defaults: continue
                parsed=typed(prop,value)
                (candidates if parsed else skipped)[(prop,value)].append(location)
    tokens={}
    lines=["# Observed token candidates","","Confirm roles and any one-offs before implementation.","","| Token | Source value | Uses | Locations |","| --- | --- | --- | --- |"]
    counts=defaultdict(int)
    for (prop,value),places in sorted(candidates.items()):
        counts[prop]+=1; name=re.sub(r"([A-Z])",r"-\1",prop).lower()+"-"+str(counts[prop])
        t,v=typed(prop,value)
        tokens[name]={"$type":t,"$value":v,"$description":f"Observed {prop}: {value}"}
        lines.append(f"| {name} | {table_value(value)} | {len(places)} | {table_value(', '.join(places))} |")
    lines+=["","## Raw or unsupported values","","Review these manually: e.g. CSS compound shadows, multi-value radii or unsupported colour spaces.",""]
    lines += [f"- {prop}: {table_value(value)} ({len(places)} observations)" for (prop,value),places in sorted(skipped.items())]
    (out/"tokens.json").write_text(json.dumps(tokens,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
    (out/"TOKENS.md").write_text("\n".join(lines)+"\n",encoding="utf8")
    return len(tokens),len(skipped)


if __name__=="__main__":
    import argparse
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("out",type=Path)
    args=a.parse_args()
    print(export(json.loads((args.out/"baseline.json").read_text()),args.out))
