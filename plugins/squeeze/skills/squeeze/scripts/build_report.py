#!/usr/bin/env python3
"""Write a measured responsive layout report and portable visual proof strip."""
import argparse
import base64
from collections import Counter
from datetime import date
from html import escape
import json
from pathlib import Path
import re
import struct

CSS = """*{box-sizing:border-box}body{background:#f5f3ee;color:#121826;
font:16px/1.5 system-ui,sans-serif;max-width:1200px;margin:auto;padding:clamp(1rem,5vw,3rem)}
h1,h2{line-height:1.15}a{color:#1f4fd8}code,.mono{font-family:ui-monospace,monospace}
nav{display:flex;align-items:center;gap:1rem;flex-wrap:wrap}
nav button{border:1px solid #121826;background:transparent;padding:.5rem .8rem;min-height:44px;min-width:44px;color:#121826}
nav input{flex:1 1 10rem;min-height:44px;padding:10px 0;accent-color:#1f4fd8}.card{margin-top:1.5rem;border:1px solid #8a93a6;padding:1rem}
.images{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,235px),1fr));gap:1rem}
figure{margin:0;min-width:0}img{display:block;max-width:100%;height:auto;margin:.5rem 0;border:1px solid #8a93a6}
svg{display:block;width:100%}[hidden]{display:none}"""
LIMITS = ["Real devices, pinch zoom and other browser engines.",
          "Landscape heights below 500 px unless explicitly configured.",
          "Content inside canvas, WebGL and cross-origin iframes."]
PNG = b"\x89PNG\r\n\x1a\n"


def read_report(path):
    run = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(run, dict) or not isinstance(run.get("ranges"), list):
        raise ValueError(f"Not a sweep report: {path}")
    return run


def evidence_path(report_path, name):
    """Accept only a genuine PNG local to the report; never follow escaping paths."""
    if not isinstance(name, str) or not name or Path(name).is_absolute():
        return None
    root = report_path.resolve().parent
    candidate = (root / name).resolve()
    if not candidate.is_relative_to(root) or not candidate.is_file() or candidate.suffix.lower() != ".png":
        return None
    with candidate.open("rb") as image:
        header = image.read(24)
    if len(header) != 24 or header[:8] != PNG or header[12:16] != b"IHDR":
        return None
    return candidate


def png_dimensions(path):
    with path.open("rb") as file:
        return struct.unpack(">II", file.read(24)[16:24])


def data_png(path):
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def md(value):
    # Render page-provided strings as literal Markdown text, not injected markup.
    value = " ".join(str(value if value is not None else "").split()).replace("\u2014", "-")
    return re.sub(r"([\\\x60*_{}\[\]()!|#])", r"\\\1", escape(value))


def clean_widths(values):
    return sorted({n for n in values if isinstance(n, int) and not isinstance(n, bool)}, reverse=True)


def measured_widths(run):
    return clean_widths(run.get("widths", []))


def sampled_widths(run):
    grid = run.get("sampledWidths")
    return clean_widths(grid) if isinstance(grid, list) else measured_widths(run)


def width_label(r):
    if r.get("rule") == "S6" and r.get("widths"):
        return ", ".join(map(str, sorted(set(r["widths"])))) + " px (checkpoints)"
    lo, hi = int(r["from"]), int(r["to"])
    if lo == hi:
        return f"{lo} px"
    label = f"{lo} to {hi} px"
    if r.get("fullyMeasured") is False:
        label += " (sampled interior)"
    return label


def hard(r):
    return r.get("severity", "hard") == "hard"


def measured(value):
    if isinstance(value, dict):
        return "; ".join(f"{k}: {v}" for k, v in value.items())
    if isinstance(value, (int, float)):
        return f"{value} px"
    return value or "No numeric measurement recorded"


def detail(value, fallback):
    if isinstance(value, dict):
        return "; ".join(f"{k}: {v}" for k, v in value.items() if v not in (None, "")) or fallback
    return value or fallback

SYMPTOMS = {
    "SIDEWAYS": "Element extends beyond the viewport and the document scrolls sideways",
    "HIDDEN_OVERFLOW": "Root clipping hides overflow",
    "EDGE_OUTSIDE": "Element extends beyond the viewport edge",
    "OVERLAP": "Element boxes intersect",
    "SPILL": "Text spans outside its container",
    "CLIPPED": "Text is clipped",
    "LABEL_TRUNCATED": "Control label may lose content",
    "SMALL_TARGET": "Target fails the 24 px spacing check",
    "COVERED": "Control center is covered",
    "COVERED_AT_TOP": "Control center is covered at top alignment",
    "LOST_CONTROL": "Desktop control is hidden at the mobile checkpoint",
    "REACHABILITY_UNVERIFIED": "Mobile reachability is unverified",
    "LINE_TOO_LONG": "Body line exceeds the design threshold",
    "LINE_TOO_SHORT": "Body line is below the design threshold",
    "SPACING_BREAKS": "A new failure appears under text-spacing overrides",
}


def proposed_fix(r):
    if r.get("fix"):
        return detail(r["fix"], "Not proposed")
    # Each suggestion is conditional, not a claim about the winning CSS declaration.
    code, cause = r.get("code"), detail(r.get("cause"), "").lower().replace("-", " ")
    if code in ("SIDEWAYS", "HIDDEN_OVERFLOW", "SPILL", "CLIPPED", "SPACING_BREAKS"):
        if "max width is none" in cause:
            return "If the media is the culprit, cap it at max-inline-size: 100% and keep height auto."
        if "nowrap" in cause:
            return "If nowrap is unnecessary, allow wrapping and let the container grow."
        if "flex" in cause:
            return "Test min-inline-size: 0 on the constrained flex item and allow its text to wrap."
        if "grid" in cause:
            return "Test minmax(0, 1fr) on the constrained track and inspect long content."
        if "viewport unit" in cause or "100vw" in cause:
            return "If full viewport width plus padding causes overflow, size against the containing block instead."
        if code == "HIDDEN_OVERFLOW":
            return "Resolve the overflowing content at its source instead of masking it at the root."
        if code in ("CLIPPED", "SPACING_BREAKS"):
            return "Let the text container wrap and grow; rerun at the same widths with the same spacing."
    return {
        "OVERLAP": "Review wrapping, positioning and fixed heights; let intersecting elements flow or reflow the row.",
        "LABEL_TRUNCATED": "Keep the full label visible or expose the full accessible name.",
        "SMALL_TARGET": "Increase the hit area or add enough separation from neighboring targets.",
        "COVERED": "Move or resize the obstruction; verify the enabled target remains operable.",
        "COVERED_AT_TOP": "Check sticky alignment; consider scroll-margin or scroll-padding where applicable.",
        "LOST_CONTROL": "Restore the control or verify an equivalent, operable mobile path.",
        "LINE_TOO_LONG": "Constrain paragraph measure rather than setting a fixed font size.",
        "LINE_TOO_SHORT": "Give running text more inline space; consider collapsing narrow columns.",
    }.get(code, "Inspect the measured finding before proposing an edit.")


def symptom(r):
    label = r.get("message") or SYMPTOMS.get(r.get("code"))
    px = r.get("px")
    return f"{label} ({measured(px)})" if label and px is not None else label or measured(px)


def rendered_evidence(r, report, path, width):
    key = ("spacing-" if r.get("rule") == "S6" else "") + str(width)
    name = (report.get("evidence") or {}).get(key)
    if width == r.get("worst") and r.get("screenshot"):
        name = r["screenshot"]
    return evidence_path(path, name)


def range_key(r):
    return tuple(str(r.get(s, "")) for s in ("rule", "code", "selector", "other")) + (r.get("severity", "hard"),)


def range_sizes(r):
    return set(r.get("widths") or range(int(r["from"]), int(r["to"]) + 1))


def same_sweep(before, after):
    base, repeat = measured_widths(before), measured_widths(after)
    if before.get("format") == after.get("format") == 2:
        return bool(base) and set(base) <= set(repeat) and all(
            before.get(key) == after.get(key) for key in
            ("requestedUrl", "url", "browser", "scanner", "height", "step", "exhaustive", "runConfig")
        )
    grid, followup = sampled_widths(before), sampled_widths(after)
    return bool(grid) and grid == followup and all(
        before.get(key) == after.get(key) for key in ("url", "height", "step", "exhaustive", "runConfig")
    )


def diff_inventory(before, after):
    original, followup = before.get("inventory", {}), after.get("inventory", {})
    if not isinstance(original, dict) or not isinstance(followup, dict):
        return [], [], []
    removed, checked, missing = [], [], []
    for width in sorted(original, key=str):
        if not isinstance(original[width], list) or not isinstance(followup.get(width), list):
            missing.append(width)
            continue
        checked.append(width)

        def identities(items):
            return Counter((x["kind"], x["key"]) for x in items if x.get("reachable") is True and x.get("kind") and x.get("key"))

        delta = identities(original[width]) - identities(followup[width])
        names = {(x.get("kind"), x.get("key")): x.get("name") for x in original[width]}
        for (kind, key), count in sorted(delta.items()):
            removed.append((width, kind, names.get((kind, key)) or key, count))
    return removed, checked, missing


def describe_run(run):
    widths = measured_widths(run)
    if not widths:
        return "0 (no browser measurements recorded)"
    line = f"{len(widths)} unique ({min(widths)} to {max(widths)} px)"
    count = run.get("sampledWidths")
    if isinstance(count, list):
        line += f"; {len(sampled_widths(run))} initial samples"
    elif isinstance(count, int):
        line += f"; {count} initial samples"
    if isinstance(run.get("step"), int):
        line += f"; {run['step']} px initial step"
    return line


def proof_lines(before, after, rows):
    if after is None:
        return ["## Proof (S7)", "Not tested: supply a second sweep after an approved fix.", ""]
    comparable = same_sweep(before, after)
    remaining = [r for r in after["ranges"] if hard(r)]
    removed, checked, missing = diff_inventory(before, after)
    lines = [
        "## Proof (S7)",
        f"- Follow-up widths tested: {describe_run(after)}.",
        f"- Hard break ranges: {sum(map(hard, before['ranges']))} before; {len(remaining)} after.",
        "- Same sweep settings: " + ("yes." if comparable else "not verified; comparisons are provisional."),
        "- Target URL: " + ("unchanged." if before.get("url")==after.get("url") else "changed; verify this is the intended version of the same page."),
    ]
    if remaining:
        lines.append("- After findings:")
        lines.extend(f"  - {md(r['rule'])} {md(r['code'])}: {md(r.get('selector'))}, {width_label(r)}." for r in remaining)
    if checked:
        lines.append("- Inventory compared at " + ", ".join(map(str, checked)) + " px.")
    else:
        lines.append("- Inventory preservation not tested: no matching checkpoint inventories.")
    if missing:
        lines.append("- Missing follow-up inventories at " + ", ".join(map(str, missing)) + " px.")
    for width, kind, name, count in removed:
        lines.append(f"- **S7 REMOVED** at {md(width)} px: {md(kind)} {md(name)} (count: {count}).")
    if checked and not removed:
        lines.append("- No reachable inventory items disappeared at the compared checkpoints.")
    changed = [row for row in rows if row["changed"] and hard(row["range"])]
    no_proof = [str(row["number"]) for row in changed if not (row["before"] and row["after"])]
    lines.append("- Matched proof images: " + (
        f"{len(changed) - len(no_proof)} of {len(changed)} changed hard ranges."
        if changed else "no changed hard ranges to compare."
    ))
    if no_proof:
        lines.append("- Missing before/after evidence for rows " + ", ".join(no_proof) + ".")
    return lines + [""]


def report_text(before, after, rows):
    ranges = before["ranges"]
    widths = measured_widths(before)
    scope = (
        "Every integer width in the stated range was measured." if widths and len(widths) == max(widths) - min(widths) + 1
        else "The fast sweep sampled widths and refined known boundaries. It can miss failures between samples."
        if widths else "No scope was measured."
    )
    title = f"# squeeze report: {md(before.get('url', 'page'))}, {md(before.get('date') or date.today().isoformat())}"
    lines = [
        title, "",
        f"Pages: 1 | Widths tested: {describe_run(before)} | Height: {md(before.get('height', 'not recorded'))} px",
        f"Break ranges: {len(ranges)} | Hard fails: {sum(map(hard, ranges))} | "
        f"Needs human check: {sum(r.get('severity') in ('review', 'human') for r in ranges)} | "
        f"Advisories: {sum(r.get('severity') == 'advisory' for r in ranges)}", "",
        scope, "",
    ]
    browser = before.get("browser", {})
    if browser.get("engine"):
        lines.extend([f"Browser: {md(browser['engine'])} {md(browser.get('version', 'not recorded'))}.", ""])
    probes = before.get("breakpoints", {})
    if probes.get("widths"):
        lines.extend([f"Breakpoint boundary probes: {len(probes['widths'])} unique widths (including any already on the grid).", ""])
    if isinstance(before.get("seconds"), (int, float)):
        lines.extend([f"Elapsed: {before['seconds']:.2f} s.", ""])
    if ranges:
        lines += [
            "| # | Rule | What broke | Element | Widths | Cause | Fix |",
            "|---|---|---|---|---|---|---|",
        ]
        for n, r in enumerate(ranges, 1):
            fields = [
                n, f"{r['rule']} {r['code']}", symptom(r),
                r.get("selector"), width_label(r), detail(r.get("cause"), "Not established"),
                proposed_fix(r),
            ]
            lines.append("| " + " | ".join(map(md, fields)) + " |")
    else:
        lines.append("No break ranges recorded." if widths else "No measurements to report.")
    lines += ["", "## Break strip", "[squeeze-strip.html](squeeze-strip.html) contains the available captured frames.", ""]
    if ranges:
        lines += ["## Each finding", ""]
    for row in rows:
        r = row["range"]
        lines.extend([
            f"### {row['number']}. {md(r['rule'])} {md(r['code'])}", "",
            f"- Severity: {md(r.get('severity', 'hard'))}.",
            f"- Selector: {md(r.get('selector', 'not recorded'))}."
            + (f" Accessible name: {md(r['name'])}." if r.get("name") else ""),
            *([f"- Other element: {md(r['other'])}."] if r.get("other") else []),
            f"- Widths: {width_label(r)}; representative width: {md(r.get('worst', 'not recorded'))} px.",
            f"- Measured: {md(measured(r.get('px')))}.",
            f"- CSS cause: {md(detail(r.get('cause'), 'Not established'))}.",
            f"- Proposed fix: {md(proposed_fix(r))}.",
            "- Evidence: " + (
                "[before](squeeze-strip.html#finding-" + str(row["number"]) + ")" if row["before"] else "before screenshot unavailable"
            ) + (" and matched after frame." if row["after"] else "."),
            "",
        ])
    lines += proof_lines(before, after, rows)
    if before.get("notes"):
        lines += ["## Run notes", *(f"- {md(note)}" for note in before["notes"]), ""]
    limits = list(dict.fromkeys(LIMITS + (before.get("notTested") or [])))
    return "\n".join(lines + ["## Not tested", *(f"- {md(note)}" for note in limits), ""])


def ruler(widths, rows):
    if not widths:
        return "<p>No width ruler: no measured widths.</p>"
    hi, lo = max(widths), min(widths)
    tick_set = sorted({hi, lo, *range((lo // 200 + 1) * 200, hi, 200)}, reverse=True)
    x = lambda n: 35 + 930 * (hi - n) / max(1, hi - lo)
    height = 52 + 20 * len(rows)
    pieces = [f'<svg viewBox="0 0 1000 {height}" role="img" aria-label="Break ranges across tested width range">']
    if lo != hi:
        pieces.append('<path d="M35 32H965" fill="none" stroke="#8a93a6"/>')
    for tick in tick_set:
        px = x(tick)
        pieces.append(f'<path d="M{px:g} 24v15" stroke="#8a93a6"/><text x="{px:g}" y="19" text-anchor="middle" fill="#121826" font-size="13">{tick}</text>')
    for y, row in enumerate(rows, 1):
        r = row["range"]
        yy = 33 + y * 20
        targets = ([(n, n) for n in r.get("widths", [])] if r.get("rule") == "S6" else [])
        targets = targets or [(int(r["from"]), int(r["to"]))]
        title = escape(f"{row['number']}. {r['rule']} {r['code']}: {width_label(r)}")
        pieces.append(f'<a href="#finding-{row["number"]}"><title>{title}</title>')
        for a, b in targets:
            pieces.append(f'<path d="M{x(b):g} {yy}H{x(a):g}" stroke="#1f4fd8" stroke-width="9" stroke-linecap="round"/>')
        pieces.append("</a>")
    pieces.append("</svg>")
    return "".join(pieces)


def figure(path, caption):
    image = f'<img src="{data_png(path)}" alt="{escape(caption)}" loading="lazy">' if path else "<p>No captured frame available.</p>"
    return f"<figure><figcaption>{escape(caption)}</figcaption>{image}</figure>"


def html_strip(before, after, rows):
    parts = [
        '<!doctype html><html lang="en"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
        '<title>squeeze break strip</title><style>', CSS, "</style><main><h1>squeeze break strip</h1>",
        f'<p class="mono">{escape(str(before.get("url", "page")))}</p>', ruler(measured_widths(before), rows),
    ]
    if rows:
        parts += [
            '<nav aria-label="Evidence viewer" hidden><button type="button" id="previous">Previous</button>',
            f'<label for="finding">Finding</label><input type="range" id="finding" min="1" max="{len(rows)}" value="1">',
            f'<output id="counter" for="finding">1 / {len(rows)}</output><button type="button" id="next">Next</button></nav>',
        ]
    else:
        parts.append("<p>No break ranges recorded.</p>" if measured_widths(before) else "<p>No measurements recorded.</p>")
    for row in rows:
        n, r = row["number"], row["range"]
        caption = f'{r["rule"]} {r["code"]}, {width_label(r)}'
        stress = ", text spacing override" if r.get("rule") == "S6" else ""
        parts += [
            f'<article class="card" id="finding-{n}"><h2>{n}. {escape(caption)}</h2>',
            f'<p><code>{escape(str(r.get("selector", "")))}</code></p><div class="images">',
            figure(row["before"], f"Before, {r.get('worst', '?')} px{stress}"),
        ]
        if after is not None:
            parts.append(figure(row["after"], f"After at the same width, {r.get('worst', '?')} px{stress}"))
        parts.append("</div></article>")
    if rows:
        parts.append("""<script>
const cards=[...document.querySelectorAll('.card')];
const nav=document.querySelector('nav'), slider=document.querySelector('#finding'), counter=document.querySelector('#counter');
const previous=document.querySelector('#previous'),next=document.querySelector('#next');
function show(n){n=Math.max(1,Math.min(cards.length,n));slider.value=n;counter.value=n+' / '+cards.length;
cards.forEach((card,i)=>card.hidden=i!==n-1);previous.disabled=n===1;next.disabled=n===cards.length;}
function linked(){const m=/^#finding-(\\d+)$/.exec(location.hash);if(m)show(+m[1]);}
slider.addEventListener('input',()=>show(+slider.value));previous.onclick=()=>show(+slider.value-1);
next.onclick=()=>show(+slider.value+1);addEventListener('hashchange',linked);
nav.hidden=false;show(1);linked();
</script>""")
    return "\n".join(parts + ["</main></html>"])


def compare_rows(before, before_path, after, after_path):
    later = {}
    if after is not None:
        for r in after["ranges"]:
            later.setdefault(range_key(r), []).append(r)
    rows = []
    for n, r in enumerate(before["ranges"], 1):
        width = r.get("worst")
        prior = rendered_evidence(r, before, before_path, width)
        follow = None
        changed = False
        if after is not None:
            matches = later.get(range_key(r), [])
            matching = set().union(*(range_sizes(x) for x in matches))
            changed = not range_sizes(r) <= matching
            follow = rendered_evidence({"rule": r.get("rule")}, after, after_path, width)
            if not follow:
                follow = next((img for x in matches if (img := rendered_evidence(x, after, after_path, width))), None)
        rows.append({"number": n, "range": r, "before": prior, "after": follow, "changed": changed})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("--after", type=Path)
    parser.add_argument("--out", type=Path, default=Path("."))
    args = parser.parse_args()
    try:
        before = read_report(args.before)
        after = read_report(args.after) if args.after else None
        rows = compare_rows(before, args.before, after, args.after)
        report, strip = report_text(before, after, rows), html_strip(before, after, rows)
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / "squeeze-report.md").write_text(report, encoding="utf-8")
        (args.out / "squeeze-strip.html").write_text(strip, encoding="utf-8")
    except (OSError, ValueError, KeyError, TypeError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
