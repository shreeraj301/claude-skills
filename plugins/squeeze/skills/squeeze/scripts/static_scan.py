#!/usr/bin/env python3
"""Flag unmeasured CSS candidates in pasted HTML, CSS, or Tailwind classes."""
import argparse
from collections import defaultdict
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re
import sys


CSS_RULES = [
    (r"(?<![-\w])(?:min-)?(?:width|inline-size)\s*:\s*(\d+(?:\.\d+)?)px\b",
     "Fixed width or minimum", "Check whether the container can shrink below that value.", lambda m: float(m[1]) > 320),
    (r"\b100(?:d|s|l)?vw\b", "Viewport width unit", "Check scrollbar gutters, horizontal padding and borders.", None),
    (r"(?<![-\w])white-space\s*:\s*nowrap\b", "Non-wrapping label", "Allow wrapping or verify the full label at narrow widths.", None),
    (r"grid-template-columns\s*:[^;}]*\b1fr\b", "Grid automatic minimum",
     "Check min-content constraints. A track may need minmax(0, 1fr).", lambda m: bool(re.search(r"\b1fr\b", re.sub(r"minmax\(\s*0(?:px)?\s*,\s*1fr\s*\)", "", m[0], flags=re.I), re.I))),
    (r"overflow-x\s*:\s*(?:hidden|clip)\b",
     "Clipped horizontal overflow", "Check whether this hides real content, especially on html or body.", None),
    (r"(?<![-\w])(?:margin|margin-left|margin-right|margin-inline(?:-start|-end)?)\s*:\s*[^;}{]*-\d",
     "Negative margin", "Check for intentional decoration versus displaced content.", None),
    (r"position\s*:\s*absolute\b",
     "Absolute positioning", "Test whether fixed offsets cover text or controls at a nearby breakpoint.", None),
    (r"(?<![-\w])font-size\s*:\s*\d+(?:\.\d+)?px\b",
     "Fixed font declaration", "Test zoom and wrapping before attributing a break to typography.", None),
]
CLASS_RULES = [
    (r"(?:\bmin-)?w-\[(\d+(?:\.\d+)?)px\]", "Fixed utility width", "Check whether the container can shrink below that value.", lambda m: float(m[1]) > 320),
    (r"\b(?:min-)?w-screen\b", "Viewport width utility", "Check whether full viewport width plus padding creates page overflow.", None),
    (r"\bwhitespace-nowrap\b", "Non-wrapping utility", "Check that the full label remains visible in the smallest container.", None),
    (r"\boverflow-x-(?:hidden|clip)\b", "Clipping utility", "Check the underlying layout before hiding page overflow.", None),
]


class Markup(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = []
        self.styles = []
        self.classes = []
        self.media = []
        self.tokens = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        line = self.getpos()[0]
        if tag in ("script", "style", "template"):
            self.skip.append(tag)
        if self.skip:
            return
        style, classes = attrs.get("style") or "", attrs.get("class") or ""
        if style:
            self.styles.append((line, style))
        if classes:
            self.classes.append((line, classes))
        if tag in ("img", "video") and not re.search(r"(?:max-(?:width|inline-size)\s*:|max-w-(?!none\b)|\bw-full\b)", style + " " + classes):
            self.media.append((line, tag))

    def handle_endtag(self, tag):
        if self.skip and self.skip[-1] == tag:
            self.skip.pop()

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_data(self, data):
        line = self.getpos()[0]
        if self.skip and self.skip[-1] == "style":
            self.styles.append((line, data))
        elif not self.skip:
            self.tokens.extend((line + data.count("\n", 0, m.start()), m[0]) for m in re.finditer(r"\S{44,}", data))


def scan(source, kind):
    has_markup = kind == "html" or kind == "auto" and bool(re.search(r"<(?:!DOCTYPE|[a-z][a-z0-9-]*(?:\s|/?>))", source, re.I))
    if has_markup:
        parsed = Markup()
        parsed.feed(source)
        css, classes, media, tokens = parsed.styles, parsed.classes, parsed.media, parsed.tokens
    else:
        css = [(1, source)] if kind != "tailwind" else []
        classes = [(1, source)] if kind != "css" else []
        media, tokens = [], []

    found = defaultdict(list)

    def record(line, label, example, tip):
        found[(label, tip)].append((line, example))

    for spans, checks in ((css, CSS_RULES), (classes, CLASS_RULES)):
        for start, value in spans:
            if checks is CSS_RULES:
                value = re.sub(r"/\*.*?\*/", lambda m: "".join("\n" if c == "\n" else " " for c in m[0]), value, flags=re.S)
            for pattern, name, tip, condition in checks:
                for match in re.finditer(pattern, value, re.I):
                    if condition is None or condition(match):
                        record(start + value.count("\n", 0, match.start()), name, match[0], tip)
    for line, tag in media:
        record(line, "Media without a visible cap in markup", f"<{tag}>",
               "Check applicable CSS for max-inline-size: 100% and an aspect-ratio-preserving height.")
    for line, token in tokens:
        record(line, "Long unbroken text", token[:65], "Check its wrapping and the minimum size of its container.")
    joined_css, joined_class = " ".join(s for _, s in css), " ".join(s for _, s in classes)
    flex = re.search(r"display\s*:\s*(?:inline-)?flex\b", joined_css, re.I) or re.search(r"(?:^|\s|:)flex(?=\s|$)", joined_class)
    reset = re.search(r"min-(?:width|inline-size)\s*:\s*0\b", joined_css, re.I) or "min-w-0" in joined_class
    if flex and not reset:
        record(None, "Potential flex automatic minimum", "flex layout",
               "Where long content cannot shrink, inspect the direct flex item for min-inline-size: 0 and wrap the text.")
    return found


def literal(value):
    return escape(" ".join(str(value).split())).replace("\x60", "&#96;").replace("—", "-")


def report(found):
    lines = ["# squeeze static review (Mode C)", "",
             "**Nothing was measured.** This reads the supplied text but does not render it or resolve the CSS cascade.", ""]
    if found:
        for (label, tip), samples in sorted(found.items()):
            first, example = samples[0]
            occurrences = ", ".join(map(str, sorted({n for n, _ in samples if n is not None})))
            position = f" Lines: {occurrences}." if first is not None else ""
            lines.append(f"- **Likely cause, not measured:** {label}. Example: <code>{literal(example)}</code>.{position} {tip}")
    else:
        lines.append("No known static pattern surfaced in this input. That is not a clean sweep.")
    lines += ["", "**S1 to S7: Not tested, needs a browser.**", "", "Run later with the unpacked skill:",
              "", "~~~sh", "cd /path/to/squeeze", "npm i -D playwright && npx playwright install chromium",
              "node scripts/sweep.mjs http://localhost:3000 --out squeeze-output", "~~~", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", default="-", help="CSS or HTML path, or - for stdin")
    parser.add_argument("--kind", choices=("auto", "css", "html", "tailwind"), default="auto")
    parser.add_argument("--out", type=Path, help="Write the Markdown report to a file")
    args = parser.parse_args()
    try:
        content = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8-sig")
        text = report(scan(content, args.kind))
        if args.out:
            args.out.write_text(text, encoding="utf-8")
        else:
            print(text, end="")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
