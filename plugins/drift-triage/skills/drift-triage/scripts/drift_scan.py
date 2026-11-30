#!/usr/bin/env python3
"""Zero-dependency design system inventory and drift scanner for drift-triage."""

from __future__ import annotations

import argparse
import fnmatch
import json
import math
import pathlib
import re
import subprocess
import sys
from typing import Any

IGNORED_DIRS = {
    ".git",
    "node_modules",
    ".next",
    ".nuxt",
    "dist",
    "build",
    "coverage",
    ".turbo",
    ".cache",
    "storybook-static",
    "__pycache__",
    ".venv",
    "venv",
}

UI_EXTENSIONS = {
    ".tsx",
    ".jsx",
    ".ts",
    ".js",
    ".vue",
    ".svelte",
    ".astro",
    ".html",
    ".css",
    ".scss",
    ".sass",
    ".less",
}

STYLE_EXTENSIONS = {".css", ".scss", ".sass", ".less"}
MARKUP_EXTENSIONS = {".tsx", ".jsx", ".vue", ".svelte", ".astro", ".html", ".ts", ".js"}

COMPONENT_ROLE_KEYWORDS = {
    "button": ("button", "btn", "actionbutton", "iconbutton"),
    "badge": ("badge", "pill", "tag", "chip", "status"),
    "dialog": ("dialog", "modal", "alertdialog", "popup"),
    "drawer": ("drawer", "sheet", "slideover"),
    "card": ("card", "panel", "tile"),
    "alert": ("alert", "banner", "callout", "notice"),
    "input": ("input", "textfield", "textarea", "formfield", "field"),
    "select": ("select", "combobox", "dropdown"),
    "tabs": ("tabs", "tablist"),
    "table": ("table", "datatable"),
    "toast": ("toast", "snackbar"),
    "empty-state": ("emptystate", "empty"),
    "header": ("pageheader", "header"),
}

TAILWIND_PALETTE_FAMILIES = (
    "slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|"
    "teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose"
)

TW_DEFAULT_COLOR_RE = re.compile(
    rf"(?<![\w-])(?:bg|text|border|ring|outline|decoration|fill|stroke|from|via|to)-"
    rf"(?:{TAILWIND_PALETTE_FAMILIES})-(?:50|100|200|300|400|500|600|700|800|900|950)"
    rf"(?:/\d{{1,3}})?(?![\w-])"
)

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
_PALETTE_CACHE: dict[str, Any] | None = None


def load_default_palette() -> dict[str, Any]:
    """Tailwind default palette hex values, read from next to this script (not the cwd)."""
    global _PALETTE_CACHE
    if _PALETTE_CACHE is None:
        try:
            _PALETTE_CACHE = json.loads((SCRIPT_DIR / "tailwind-default-palette.json").read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            _PALETTE_CACHE = {}
    return _PALETTE_CACHE


def resolve_palette_class(cls: str, tokens: list[dict[str, Any]], styling: list[str]) -> tuple[str, str] | None:
    """Return (hex, source) for a Tailwind palette class like bg-blue-600/50.

    A project token that redefines the palette step (for example --color-blue-600
    in @theme, or colors.blue.600 in tailwind.config) wins over Tailwind's default.
    """
    m = re.search(rf"-({TAILWIND_PALETTE_FAMILIES})-(\d+)", cls)
    if not m:
        return None
    fam, shade = m.group(1), m.group(2)
    suffix = f"{fam}-{shade}"
    for t in tokens:
        if t.get("category") != "color" or "hex" not in t:
            continue
        norm = re.sub(r"[._/]", "-", t["name"].lower())
        if norm.endswith(suffix) and not norm.endswith(f"-{suffix}0"):
            return t["hex"], f"project token {t['name']} ({t['source']})"
    palette = load_default_palette()
    version = "v4" if "tailwind-v4" in styling or "tailwind-v3" not in styling else "v3"
    hex_val = palette.get(version, {}).get(fam, {}).get(shade)
    if not hex_val:
        return None
    return hex_val, f"Tailwind {version} default palette"


TW_ARBITRARY_CLASS_RE = re.compile(
    r"(?<![\w-])(p|px|py|pt|pr|pb|pl|ps|pe|m|mx|my|mt|mr|mb|ml|ms|me|"
    r"gap|gap-x|gap-y|space-x|space-y|text|leading|tracking|rounded|"
    r"rounded-[trbl]{1,2}|shadow|bg|border|ring|fill|stroke)-\[([^\]]+)\]"
)

HEX_COLOR_RE = re.compile(r"(?<![&\w-])#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b")
FUNC_COLOR_RE = re.compile(r"\b(?:rgba?|hsla?|oklch|oklab)\([^)]+\)", re.IGNORECASE)

CSS_PROP_RE = re.compile(
    r"(?:^|(?<=[{;]))\s*(padding(?:-(?:top|right|bottom|left|inline|block))?|"
    r"margin(?:-(?:top|right|bottom|left|inline|block))?|"
    r"(?:row-|column-)?gap|font-size|font-family|line-height|letter-spacing|"
    r"border-radius|box-shadow|color|background(?:-color)?|"
    r"outline(?:-color)?|fill|stroke|"
    r"border(?:-(?:top|right|bottom|left))?(?:-color)?)\s*:\s*([^;{}]+?)\s*(;|(?=\}))",
    re.IGNORECASE,
)

JSX_STYLE_PROP_RE = re.compile(
    r"\b(padding(?:Top|Right|Bottom|Left|Inline|Block)?|"
    r"margin(?:Top|Right|Bottom|Left|Inline|Block)?|"
    r"gap|rowGap|columnGap|fontSize|fontFamily|lineHeight|letterSpacing|"
    r"borderRadius|boxShadow|color|background|backgroundColor|"
    r"border(?:Top|Right|Bottom|Left)?(?:Color)?|outline(?:Color)?|fill|stroke|textDecorationColor)\s*:\s*"
    r"(\d+(?:\.\d+)?|['\"][^'\"]+['\"])"
)

LENGTH_TOKEN_RE = re.compile(r"\b(\d+(?:\.\d+)?)(px|rem|em)\b", re.IGNORECASE)

SEMANTIC_COLOR_HINTS = (
    "primary",
    "secondary",
    "accent",
    "surface",
    "background",
    "bg",
    "foreground",
    "fg",
    "muted",
    "destructive",
    "danger",
    "success",
    "warning",
    "info",
    "brand",
    "border",
    "card",
    "popover",
    "ink",
    "paper",
)

LIBRARY_PACKAGES = {
    "@radix-ui/": "radix",
    "class-variance-authority": "cva",
    "@mui/material": "mui",
    "@chakra-ui/react": "chakra",
    "antd": "antd",
    "@mantine/core": "mantine",
    "@headlessui/react": "headlessui",
    "react-aria-components": "react-aria",
    "@ariakit/react": "ariakit",
    "styled-components": "styled-components",
    "@emotion/": "emotion",
    "@vanilla-extract/": "vanilla-extract",
    "@pandacss/": "panda-css",
    "@stitches/": "stitches",
    "tailwindcss": "tailwind",
    "sass": "scss",
    "less": "less",
}


# drift-guard-ignore is the pre-rename spelling; existing comments keep working.
IGNORE_MARKERS = ("drift-triage-ignore", "drift-guard-ignore")


def load_config(root: pathlib.Path) -> dict[str, Any]:
    """Load optional .drifttriage.json or drift-triage.config.json.

    The pre-rename names (.driftguard.json, drift-guard.config.json) are still read.
    """
    defaults: dict[str, Any] = {
        "tokenFiles": [],
        "componentDirs": [],
        "ignorePaths": [],
        "tailwindAllowDefaultColors": None,
        "tailwindAllowDefaultSpacing": True,
        "remBasePx": 16.0,
    }
    for name in (".drifttriage.json", "drift-triage.config.json", ".driftguard.json", "drift-guard.config.json"):
        cfg_path = root / name
        if cfg_path.is_file():
            try:
                loaded = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
                if isinstance(loaded, dict):
                    defaults.update(loaded)
                    defaults["_configPath"] = name
                    break
            except (OSError, json.JSONDecodeError):
                pass
    return defaults


def is_ignored_rel(rel_posix: str, ignore_globs: list[str]) -> bool:
    parts = rel_posix.split("/")
    if any(part in IGNORED_DIRS for part in parts):
        return True
    return any(fnmatch.fnmatch(rel_posix, pat) for pat in ignore_globs)


def walk_repo_files(root: pathlib.Path, ignore_globs: list[str]) -> list[pathlib.Path]:
    files: list[pathlib.Path] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if is_ignored_rel(rel, ignore_globs):
            continue
        files.append(p)
    return files


def read_text_safe(path: pathlib.Path) -> str:
    try:
        return path.read_bytes().decode("utf-8-sig", errors="replace").replace("\r\n", "\n")
    except OSError:
        return ""


def normalize_hex_color(value: str) -> tuple[str, tuple[int, int, int]] | None:
    s = value.strip().lower()
    if not s.startswith("#"):
        return None
    hex_part = s[1:]
    if len(hex_part) in (3, 4):
        hex_part = "".join(c * 2 for c in hex_part[:3])
    elif len(hex_part) in (6, 8):
        hex_part = hex_part[:6]
    else:
        return None
    try:
        r = int(hex_part[0:2], 16)
        g = int(hex_part[2:4], 16)
        b = int(hex_part[4:6], 16)
    except ValueError:
        return None
    return f"#{hex_part}", (r, g, b)


def hsl_to_rgb(h: float, s: float, l: float) -> tuple[int, int, int]:
    s /= 100.0
    l /= 100.0
    c = (1.0 - abs(2.0 * l - 1.0)) * s
    x = c * (1.0 - abs(((h / 60.0) % 2.0) - 1.0))
    m = l - c / 2.0
    if 0 <= h < 60:
        rp, gp, bp = c, x, 0.0
    elif 60 <= h < 120:
        rp, gp, bp = x, c, 0.0
    elif 120 <= h < 180:
        rp, gp, bp = 0.0, c, x
    elif 180 <= h < 240:
        rp, gp, bp = 0.0, x, c
    elif 240 <= h < 300:
        rp, gp, bp = x, 0.0, c
    else:
        rp, gp, bp = c, 0.0, x
    return (
        int(round((rp + m) * 255)),
        int(round((gp + m) * 255)),
        int(round((bp + m) * 255)),
    )


def parse_color_rgb(value: str) -> tuple[str, tuple[int, int, int]] | None:
    s = value.strip()
    hx = normalize_hex_color(s)
    if hx:
        return hx
    m_rgb = re.match(
        r"^rgba?\(\s*(\d{1,3})\s*[,\s]\s*(\d{1,3})\s*[,\s]\s*(\d{1,3})",
        s,
        re.IGNORECASE,
    )
    if m_rgb:
        r, g, b = (min(255, int(m_rgb.group(i))) for i in (1, 2, 3))
        return f"#{r:02x}{g:02x}{b:02x}", (r, g, b)
    m_hsl = re.match(
        r"^hsla?\(\s*(\d+(?:\.\d+)?)(?:deg)?\s*[,\s]\s*(\d+(?:\.\d+)?)%\s*[,\s]\s*(\d+(?:\.\d+)?)%",
        s,
        re.IGNORECASE,
    )
    if m_hsl:
        rgb = hsl_to_rgb(float(m_hsl.group(1)) % 360.0, float(m_hsl.group(2)), float(m_hsl.group(3)))
        return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}", rgb
    return None


def parse_length_px(value: str, rem_base: float = 16.0) -> float | None:
    m = re.match(r"^\s*(-?\d+(?:\.\d+)?)(px|rem|em)?\s*$", value, re.IGNORECASE)
    if not m:
        return None
    num = float(m.group(1))
    unit = (m.group(2) or "px").lower()
    if unit == "px":
        return num
    if unit in ("rem", "em"):
        return num * rem_base
    return None


def categorize_token(name: str, value: str) -> str:
    low_name = name.lower()
    low_val = value.lower().strip()
    if parse_color_rgb(low_val) or low_val.startswith("oklch("):
        return "color"
    if any(k in low_name for k in ("shadow", "elevation")):
        return "shadow"
    if any(k in low_name for k in ("radius", "rounded")):
        return "radius"
    if any(k in low_name for k in ("space", "spacing", "gap", "pad", "margin", "inset")):
        return "spacing"
    if any(k in low_name for k in ("font", "text-", "fs-", "leading", "line-height", "tracking")):
        return "typography"
    if any(k in low_name for k in ("color", "bg", "fg", "surface", "border", "accent", "primary", "muted", "ink", "paper")):
        return "color"
    if re.match(r"^\d+(?:\.\d+)?(px|rem)$", low_val):
        return "spacing"
    return "other"


def extract_brace_blocks(text: str, header_re: re.Pattern[str]) -> list[tuple[int, str]]:
    """Extract matched {...} blocks starting after header_re matches."""
    blocks: list[tuple[int, str]] = []
    for m in header_re.finditer(text):
        start = m.end() - 1
        if start < 0 or start >= len(text) or text[start] != "{":
            continue
        depth = 0
        pos = start
        while pos < len(text):
            ch = text[pos]
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    line_no = text[:m.start()].count("\n") + 1
                    blocks.append((line_no, text[start + 1 : pos]))
                    break
            pos += 1
    return blocks


def strip_css_comments(text: str) -> str:
    return re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.DOTALL)


def extract_css_tokens(root: pathlib.Path, files: list[pathlib.Path]) -> tuple[list[dict[str, Any]], set[str], bool]:
    tokens: list[dict[str, Any]] = []
    token_files: set[str] = set()
    has_tw_v4_theme = False
    block_header = re.compile(r"(?::root|:host|\.dark|\[data-theme[^\]]*\]|@theme(?:\s+inline)?)\s*\{")

    for p in files:
        if p.suffix.lower() not in {".css", ".scss"}:
            continue
        rel = p.relative_to(root).as_posix()
        text = read_text_safe(p)
        if "@theme" in text:
            has_tw_v4_theme = True
        blocks = extract_brace_blocks(text, block_header)
        if not blocks:
            continue
        token_files.add(rel)
        for block_line, body in blocks:
            clean_body = strip_css_comments(body)
            for m in re.finditer(r"(?:^|(?<=[;{]))\s*(--[a-zA-Z0-9_-]+)\s*:\s*([^;{}]+?)\s*(?:;|$)", clean_body, re.MULTILINE):
                idx = clean_body[: m.start(1)].count("\n")
                name, raw = m.group(1).strip(), m.group(2).strip()
                tokens.append(
                    {
                        "name": name,
                        "raw": raw,
                        "resolved": raw,
                        "source": f"{rel}:{block_line + idx}",
                        "category": categorize_token(name, raw),
                    }
                )
    return tokens, token_files, has_tw_v4_theme


def extract_scss_tokens(root: pathlib.Path, files: list[pathlib.Path]) -> tuple[list[dict[str, Any]], set[str]]:
    tokens: list[dict[str, Any]] = []
    token_files: set[str] = set()
    for p in files:
        if p.suffix.lower() not in {".scss", ".sass", ".less"}:
            continue
        rel = p.relative_to(root).as_posix()
        text = read_text_safe(p)
        lines = text.splitlines()
        found_here = False
        for i, line in enumerate(lines, start=1):
            stripped = line.strip()
            if stripped.startswith("//") or stripped.startswith("/*"):
                continue
            m = re.match(r"^([$@][a-zA-Z0-9_-]+)\s*:\s*([^;]+?)(?:\s*!default)?\s*;", stripped)
            if not m:
                continue
            found_here = True
            name, raw = m.group(1), m.group(2).strip()
            tokens.append(
                {
                    "name": name,
                    "raw": raw,
                    "resolved": raw,
                    "source": f"{rel}:{i}",
                    "category": categorize_token(name, raw),
                }
            )
        if found_here and any(k in p.stem.lower() for k in ("token", "var", "theme", "color", "space")):
            token_files.add(rel)
    return tokens, token_files


def walk_json_token_tree(
    node: Any,
    prefix: list[str],
    source: str,
    inherited_type: str | None,
    out: list[dict[str, Any]],
) -> None:
    if not isinstance(node, dict):
        return
    node_type = node.get("$type") or node.get("type") or inherited_type
    if "$value" in node or "value" in node:
        val = node.get("$value") if "$value" in node else node.get("value")
        if isinstance(val, (str, int, float)):
            name = ".".join(prefix)
            raw = str(val)
            cat = str(node_type).lower() if node_type else categorize_token(name, raw)
            if cat in ("dimension", "spacing", "size"):
                cat = "spacing" if "radius" not in name.lower() else "radius"
            elif cat in ("fontsize", "fontweight", "lineheight", "fontfamily"):
                cat = "typography"
            elif cat not in ("color", "spacing", "typography", "radius", "shadow"):
                cat = categorize_token(name, raw)
            out.append({"name": name, "raw": raw, "resolved": raw, "source": source, "category": cat})
        return
    for key, child in node.items():
        if key.startswith("$") or key in ("type", "description"):
            continue
        walk_json_token_tree(child, prefix + [key], source, node_type, out)


def extract_json_tokens(
    root: pathlib.Path,
    files: list[pathlib.Path],
    explicit_token_files: list[str],
) -> tuple[list[dict[str, Any]], set[str]]:
    tokens: list[dict[str, Any]] = []
    token_files: set[str] = set()
    explicit_set = {pathlib.PurePosixPath(x).as_posix() for x in explicit_token_files}

    for p in files:
        if p.suffix.lower() != ".json":
            continue
        rel = p.relative_to(root).as_posix()
        is_candidate = (
            rel in explicit_set
            or p.name == "tokens.json"
            or p.name.endswith(".tokens.json")
            or "tokens/" in rel
            or "design-tokens/" in rel
        )
        if not is_candidate:
            continue
        try:
            data = json.loads(read_text_safe(p))
        except json.JSONDecodeError:
            continue
        before = len(tokens)
        walk_json_token_tree(data, [], rel, None, tokens)
        if len(tokens) > before:
            token_files.add(rel)
    return tokens, token_files


def parse_nested_js_object_tokens(body: str, start_line: int, rel: str, section: str, category: str) -> list[dict[str, Any]]:
    """Extract flat and nested string/number key-value pairs from a JS/TS object literal."""
    tokens: list[dict[str, Any]] = []
    prefix_stack: list[str] = []
    prefix = "text" if section == "fontSize" else ("rounded" if section == "borderRadius" else ("shadow" if section == "boxShadow" else ("p" if section == "spacing" else "color")))
    for idx, line in enumerate(body.splitlines()):
        stripped = line.strip()
        if not stripped or stripped.startswith(("//", "/*", "*")):
            continue
        m_open = re.match(r"^['\"]?([a-zA-Z0-9_.-]+)['\"]?\s*:\s*\{", stripped)
        if m_open:
            prefix_stack.append(m_open.group(1))
            continue
        if stripped.startswith("}"):
            if prefix_stack:
                prefix_stack.pop()
            continue
        m_val = re.match(r"^['\"]?([a-zA-Z0-9_.-]+)['\"]?\s*:\s*['\"]([^'\"]+)['\"]", stripped)
        if not m_val:
            continue
        key_parts = prefix_stack + [m_val.group(1)]
        t_key = ".".join(key_parts)
        t_val = m_val.group(2)
        tw_name = f"tw:{section}.{t_key}" if section in ("colors", "spacing") else f"{prefix}-{t_key}"
        tokens.append(
            {
                "name": tw_name,
                "raw": t_val,
                "resolved": t_val,
                "source": f"{rel}:{start_line + idx}",
                "category": category,
            }
        )
    return tokens


def extract_tailwind_v3_tokens(
    root: pathlib.Path,
    files: list[pathlib.Path],
) -> tuple[list[dict[str, Any]], set[str], list[str]]:
    tokens: list[dict[str, Any]] = []
    token_files: set[str] = set()
    partials: list[str] = []
    section_map = {
        "colors": "color",
        "spacing": "spacing",
        "fontSize": "typography",
        "borderRadius": "radius",
        "boxShadow": "shadow",
    }

    for p in files:
        if not p.name.startswith("tailwind.config."):
            continue
        rel = p.relative_to(root).as_posix()
        token_files.add(rel)
        text = read_text_safe(p)
        if re.search(r"\brequire\(|from\s+['\"][^'\"]+['\"]|\.\.\.", text):
            partials.append(f"{rel}: uses JS imports or spreads; verify computed theme keys manually")
        for key, category in section_map.items():
            blocks = extract_brace_blocks(text, re.compile(rf"\b{key}\s*:\s*\{{"))
            for block_line, body in blocks:
                tokens.extend(parse_nested_js_object_tokens(body, block_line, rel, key, category))
    return tokens, token_files, partials


def resolve_token_aliases(tokens: list[dict[str, Any]], rem_base: float) -> None:
    by_name = {t["name"]: t["raw"] for t in tokens}
    for t in tokens:
        cur = t["raw"]
        seen: set[str] = set()
        for _ in range(5):
            m = re.match(r"^var\(\s*(--[a-zA-Z0-9_-]+)", cur)
            if not m:
                break
            target = m.group(1)
            if target in seen or target not in by_name:
                break
            seen.add(target)
            cur = by_name[target]
        t["resolved"] = cur
        if t["category"] in ("other", "typography") and parse_color_rgb(cur):
            t["category"] = "color"
        rgb_info = parse_color_rgb(cur)
        if rgb_info:
            t["hex"] = rgb_info[0]
            t["rgb"] = list(rgb_info[1])
        px = parse_length_px(cur, rem_base)
        if px is not None:
            t["px"] = round(px, 2)


def detect_stack(root: pathlib.Path, files: list[pathlib.Path], has_tw_v4: bool) -> dict[str, Any]:
    styling: set[str] = set()
    libraries: set[str] = set()
    partials: list[str] = []
    shadcn_cfg: dict[str, Any] | None = None

    pkg_path = root / "package.json"
    if pkg_path.is_file():
        try:
            pkg = json.loads(read_text_safe(pkg_path))
            deps = {}
            for k in ("dependencies", "devDependencies", "peerDependencies"):
                if isinstance(pkg.get(k), dict):
                    deps.update(pkg[k])
            for dep_name in deps:
                for prefix, label in LIBRARY_PACKAGES.items():
                    if dep_name == prefix or dep_name.startswith(prefix):
                        if label in ("tailwind", "scss", "less", "styled-components", "emotion", "vanilla-extract", "panda-css", "stitches"):
                            styling.add(label)
                        else:
                            libraries.add(label)
                if dep_name.startswith("@") and (dep_name.endswith("/ui") or dep_name.endswith("/design-system")):
                    libraries.add(dep_name)
        except json.JSONDecodeError:
            partials.append("package.json: invalid JSON")

    comp_json = root / "components.json"
    if comp_json.is_file():
        libraries.add("shadcn/ui")
        try:
            shadcn_cfg = json.loads(read_text_safe(comp_json))
        except json.JSONDecodeError:
            pass

    if has_tw_v4:
        styling.add("tailwind-v4")
    if any(p.name.startswith("tailwind.config.") for p in files):
        styling.add("tailwind-v3")
    if any(p.name.endswith(".module.css") or p.name.endswith(".module.scss") for p in files):
        styling.add("css-modules")
    if any(p.suffix.lower() == ".css" for p in files):
        styling.add("css")
    if any(p.suffix.lower() in (".scss", ".sass") for p in files):
        styling.add("scss")

    for theme_candidate in files:
        if theme_candidate.name in ("theme.ts", "theme.js", "panda.config.ts", "stitches.config.ts") or theme_candidate.name.endswith(".css.ts"):
            partials.append(f"{theme_candidate.relative_to(root).as_posix()}: JS/TS theme file requires direct inspection")

    return {
        "styling": sorted(styling),
        "libraries": sorted(libraries),
        "shadcnConfig": shadcn_cfg,
        "partials": partials,
    }


def infer_component_role(name: str) -> str | None:
    low = name.lower()
    for role, kws in COMPONENT_ROLE_KEYWORDS.items():
        if any(kw in low for kw in kws):
            return role
    return None


def index_components(root: pathlib.Path, files: list[pathlib.Path], explicit_dirs: list[str]) -> list[dict[str, Any]]:
    components: list[dict[str, Any]] = []
    explicit_prefixes = [pathlib.PurePosixPath(d).as_posix().rstrip("/") + "/" for d in explicit_dirs]

    for p in files:
        if p.suffix.lower() not in {".tsx", ".jsx", ".vue", ".svelte"}:
            continue
        rel = p.relative_to(root).as_posix()
        in_component_dir = (
            any(rel.startswith(pref) for pref in explicit_prefixes)
            or "/components/" in f"/{rel}"
            or "/primitives/" in f"/{rel}"
            or "/design-system/" in f"/{rel}"
            or re.search(r"(^|/)ui/", rel) is not None
        )
        if not in_component_dir:
            continue

        text = read_text_safe(p)
        exports: list[str] = []
        for m in re.finditer(r"export\s+(?:default\s+)?(?:function|const|class)\s+([A-Z][A-Za-z0-9_]*)", text):
            if m.group(1) not in exports:
                exports.append(m.group(1))
        for m in re.finditer(r"export\s*\{([^}]+)\}", text):
            for sym in m.group(1).split(","):
                clean = sym.strip().split(" as ")[-1].strip()
                if clean and clean[0].isupper() and clean not in exports:
                    exports.append(clean)
        if not exports and p.suffix.lower() in {".vue", ".svelte"} and p.stem[0:1].isupper():
            exports.append(p.stem)
        if not exports:
            continue

        variants: dict[str, list[str]] = {}
        for v_block in extract_brace_blocks(text, re.compile(r"variants\s*:\s*\{")):
            for m_grp in re.finditer(r"([a-zA-Z0-9_]+)\s*:\s*\{([^}]+)\}", v_block[1]):
                grp_name = m_grp.group(1)
                stripped_vals = re.sub(r'"[^"]*"|\'[^\']*\'', '""', m_grp.group(2))
                keys = re.findall(r"(?:^|[{,\s])([a-zA-Z0-9_-]+)\s*:", stripped_vals)
                if keys:
                    variants[grp_name] = keys

        roles = sorted({r for sym in exports if (r := infer_component_role(sym))})
        components.append(
            {
                "path": rel,
                "exports": exports,
                "roles": roles,
                "variants": variants,
            }
        )
    return components


def find_peer_screens(root: pathlib.Path, files: list[pathlib.Path]) -> list[str]:
    peers: list[str] = []
    for p in files:
        if p.suffix.lower() not in {".tsx", ".jsx", ".vue", ".svelte", ".astro", ".html"}:
            continue
        rel = p.relative_to(root).as_posix()
        if (
            rel.endswith("/page.tsx")
            or rel.endswith("/page.jsx")
            or "/pages/" in f"/{rel}"
            or "/screens/" in f"/{rel}"
            or "/views/" in f"/{rel}"
            or "/routes/" in f"/{rel}"
        ):
            peers.append(rel)
    return peers


def has_semantic_color_tokens(tokens: list[dict[str, Any]]) -> bool:
    for t in tokens:
        if t.get("category") != "color":
            continue
        low = t["name"].lower()
        if any(hint in low for hint in SEMANTIC_COLOR_HINTS):
            return True
    return False


def build_inventory(root: pathlib.Path, cfg: dict[str, Any]) -> dict[str, Any]:
    files = walk_repo_files(root, cfg["ignorePaths"])
    css_tokens, css_files, has_tw_v4 = extract_css_tokens(root, files)
    scss_tokens, scss_files = extract_scss_tokens(root, files)
    json_tokens, json_files = extract_json_tokens(root, files, cfg["tokenFiles"])
    tw_tokens, tw_files, tw_partials = extract_tailwind_v3_tokens(root, files)

    all_tokens = css_tokens + scss_tokens + json_tokens + tw_tokens
    resolve_token_aliases(all_tokens, float(cfg.get("remBasePx", 16.0)))

    stack = detect_stack(root, files, has_tw_v4)
    partials = stack["partials"] + tw_partials
    token_files = sorted(css_files | scss_files | json_files | tw_files | set(cfg["tokenFiles"]))
    components = index_components(root, files, cfg["componentDirs"])
    peer_screens = find_peer_screens(root, files)

    allow_default_tw_colors = cfg["tailwindAllowDefaultColors"]
    if allow_default_tw_colors is None:
        allow_default_tw_colors = not has_semantic_color_tokens(all_tokens)

    return {
        "root": root.as_posix(),
        "configPath": cfg.get("_configPath"),
        "stack": {
            "styling": stack["styling"],
            "libraries": stack["libraries"],
            "shadcnConfig": stack["shadcnConfig"],
        },
        "policy": {
            "tailwindAllowDefaultColors": bool(allow_default_tw_colors),
            "tailwindAllowDefaultSpacing": bool(cfg.get("tailwindAllowDefaultSpacing", True)),
            "remBasePx": float(cfg.get("remBasePx", 16.0)),
        },
        "tokenFiles": token_files,
        "tokens": all_tokens,
        "components": components,
        "peerScreens": peer_screens,
        "partials": partials,
    }


def token_priority(tok: dict[str, Any]) -> int:
    """Prefer semantic/alias tokens over raw palette primitives on exact/distance ties."""
    low = tok["name"].lower()
    if tok["raw"].startswith("var(") or any(h in low for h in SEMANTIC_COLOR_HINTS):
        return 0
    return 1


def nearest_color_match(raw_color: str, tokens: list[dict[str, Any]]) -> dict[str, Any] | None:
    parsed = parse_color_rgb(raw_color)
    if not parsed:
        return None
    norm_hex, (r, g, b) = parsed
    best: tuple[float, int, dict[str, Any]] | None = None
    for t in tokens:
        if t.get("category") != "color" or "rgb" not in t:
            continue
        tr, tg, tb = t["rgb"]
        dist = math.sqrt((r - tr) ** 2 + (g - tg) ** 2 + (b - tb) ** 2)
        cand = (round(dist, 4), token_priority(t), t)
        if best is None or (cand[0], cand[1]) < (best[0], best[1]):
            best = cand
    if best is None:
        return None
    dist, _, tok = best
    if dist == 0:
        return {"token": tok["name"], "value": tok.get("hex", tok["resolved"]), "match": "exact", "source": tok["source"]}
    # RGB distance: <=30 is visually the same colour (safe drop-in); 30-75 is only
    # the closest token and needs a human call before swapping.
    if dist <= 30:
        return {"token": tok["name"], "value": tok.get("hex", tok["resolved"]), "match": f"near (delta={dist:.0f})", "source": tok["source"]}
    if dist <= 75:
        return {"token": tok["name"], "value": tok.get("hex", tok["resolved"]), "match": f"closest only (delta={dist:.0f}, not a drop-in)", "source": tok["source"]}
    return None


def nearest_length_match(raw_len: str, category: str, tokens: list[dict[str, Any]], rem_base: float) -> dict[str, Any] | None:
    px = parse_length_px(raw_len, rem_base)
    if px is None:
        return None
    cats = (category,) if category != "other" else ("spacing", "typography", "radius")
    best: tuple[float, int, dict[str, Any]] | None = None
    for t in tokens:
        if t.get("category") not in cats or "px" not in t:
            continue
        diff = abs(px - t["px"])
        cand = (round(diff, 4), token_priority(t), t)
        if best is None or (cand[0], cand[1]) < (best[0], best[1]):
            best = cand
    if best is None:
        return None
    diff, _, tok = best
    if diff == 0:
        return {"token": tok["name"], "value": tok["resolved"], "match": "exact", "source": tok["source"]}
    # "near" = within 2px: safe to snap as a drop-in. 2-8px = "closest" only: the
    # value may be intentional, so it needs a human call, not an automatic swap.
    if diff <= 2:
        return {"token": tok["name"], "value": tok["resolved"], "match": f"near (delta={diff:.1f}px)", "source": tok["source"]}
    if diff <= 8:
        return {"token": tok["name"], "value": tok["resolved"], "match": f"closest only (delta={diff:.1f}px, not a drop-in)", "source": tok["source"]}
    return None


class DriftScanError(Exception):
    """User-facing error: printed without a traceback."""


def get_diff_lines(root: pathlib.Path, diff_spec: str) -> dict[str, list[tuple[int, str]]]:
    try:
        probe = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--is-inside-work-tree"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
    except FileNotFoundError:
        raise DriftScanError("git is not installed or not on PATH. Use --paths <files...> instead of --diff.")
    if probe.returncode != 0 or probe.stdout.strip() != "true":
        raise DriftScanError(
            f"{root} is not inside a git repository, so --diff cannot be used. "
            "Run from the repo root (or pass --root <repo>), or use --paths <files...>."
        )
    cmd = ["git", "-C", str(root), "diff", "--unified=0", diff_spec]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        first = (proc.stderr.strip().splitlines() or [f"git diff failed for {diff_spec}"])[0]
        raise DriftScanError(f"git diff {diff_spec} failed: {first}")
    result: dict[str, list[tuple[int, str]]] = {}
    cur_file: str | None = None
    cur_line = 0
    for raw_line in proc.stdout.splitlines():
        if raw_line.startswith("+++ b/"):
            cur_file = raw_line[6:]
            result.setdefault(cur_file, [])
        elif raw_line.startswith("+++ /dev/null"):
            cur_file = None
        elif raw_line.startswith("@@ "):
            m = re.search(r"\+(\d+)(?:,\d+)?", raw_line)
            if m:
                cur_line = int(m.group(1))
        elif cur_file and raw_line.startswith("+") and not raw_line.startswith("+++"):
            result[cur_file].append((cur_line, raw_line[1:]))
            cur_line += 1
    return result


def get_path_lines(root: pathlib.Path, paths: list[str], ignore_globs: list[str]) -> dict[str, list[tuple[int, str]]]:
    result: dict[str, list[tuple[int, str]]] = {}
    for raw_p in paths:
        target = pathlib.Path(raw_p)
        if not target.is_absolute():
            target = root / target
        if target.is_file():
            candidates = [target]
        elif target.is_dir():
            candidates = sorted(p for p in target.rglob("*") if p.is_file())
        else:
            raise DriftScanError(f"Path not found: {raw_p} (resolved against --root {root}). Paths are relative to --root, not to this script.")
        for p in candidates:
            if p.suffix.lower() not in UI_EXTENSIONS:
                continue
            rel = p.relative_to(root).as_posix()
            if is_ignored_rel(rel, ignore_globs):
                continue
            lines = read_text_safe(p).splitlines()
            result[rel] = list(enumerate(lines, start=1))
    return result


def tw_prefix_category(prefix: str) -> str:
    if prefix in ("bg", "border", "ring", "fill", "stroke"):
        return "color"
    if prefix.startswith("rounded"):
        return "radius"
    if prefix == "shadow":
        return "shadow"
    if prefix in ("text", "leading", "tracking"):
        return "typography"
    return "spacing"


def css_prop_category(prop: str) -> str:
    low = prop.lower()
    if any(k in low for k in ("color", "background", "outline")) or low in ("fill", "stroke"):
        return "color"
    if "radius" in low:
        return "radius"
    if "shadow" in low:
        return "shadow"
    if any(k in low for k in ("font", "line-height", "letter-spacing")):
        return "typography"
    if low.startswith("border"):
        return "border"
    return "spacing"


def should_skip_line(line: str, in_svg: bool) -> tuple[bool, bool]:
    low = line.lower()
    if "<svg" in low:
        in_svg = True
    skip = (
        in_svg
        or any(marker in low for marker in IGNORE_MARKERS)
        or line.strip().startswith(("//", "/*", "*", "import ", "export type "))
    )
    if "</svg" in low:
        in_svg = False
    return skip, in_svg


def scan_lines(
    target_lines: dict[str, list[tuple[int, str]]],
    inventory: dict[str, Any],
) -> dict[str, Any]:
    tokens = inventory["tokens"]
    components = inventory["components"]
    token_files = set(inventory["tokenFiles"])
    rem_base = float(inventory["policy"]["remBasePx"])
    allow_tw_colors = bool(inventory["policy"]["tailwindAllowDefaultColors"])
    styling = list(inventory.get("stack", {}).get("styling", []))

    comp_by_role: dict[str, list[dict[str, Any]]] = {}
    for c in components:
        for role in c["roles"]:
            comp_by_role.setdefault(role, []).append(c)

    token_findings: list[dict[str, Any]] = []
    duplication_hints: list[dict[str, Any]] = []
    suppressed: list[dict[str, Any]] = []

    for rel, numbered_lines in sorted(target_lines.items()):
        if pathlib.Path(rel).suffix.lower() not in UI_EXTENSIONS:
            continue
        if rel in token_files:
            suppressed.append({"file": rel, "reason": "token definition file"})
            continue

        in_svg = False
        is_style_file = pathlib.Path(rel).suffix.lower() in STYLE_EXTENSIONS
        is_component_def_file = "/components/" in f"/{rel}" or "/ui/" in f"/{rel}"

        for line_no, line in numbered_lines:
            marker = next((m for m in IGNORE_MARKERS if m in line.lower()), None)
            if marker:
                suppressed.append({"file": f"{rel}:{line_no}", "reason": marker})
                continue
            skip, in_svg = should_skip_line(line, in_svg)
            if skip:
                if in_svg or "<svg" in line.lower():
                    suppressed.append({"file": f"{rel}:{line_no}", "reason": "svg element"})
                continue

            # 1. Tailwind arbitrary classes
            for m in TW_ARBITRARY_CLASS_RE.finditer(line):
                prefix, bracket_val = m.group(1), m.group(2).strip()
                if "var(--" in bracket_val:
                    suppressed.append({"file": f"{rel}:{line_no}", "reason": f"token-backed arbitrary value [{bracket_val}]"})
                    continue
                if bracket_val in ("0", "0px", "1px", "100%", "50%", "9999px"):
                    continue
                cat = tw_prefix_category(prefix)
                if prefix == "text" and parse_color_rgb(bracket_val):
                    cat = "color"
                match = nearest_color_match(bracket_val, tokens) if cat == "color" else nearest_length_match(bracket_val, cat, tokens, rem_base)
                token_findings.append(
                    {
                        "file": rel,
                        "line": line_no,
                        "kind": "tailwind-arbitrary",
                        "category": cat,
                        "raw": m.group(0),
                        "nearestToken": match,
                    }
                )

            # 2. Off-system Tailwind default color classes
            if not allow_tw_colors:
                for m in TW_DEFAULT_COLOR_RE.finditer(line):
                    resolved = resolve_palette_class(m.group(0), tokens, styling)
                    match = None
                    if resolved:
                        match = nearest_color_match(resolved[0], tokens)
                        if match:
                            match = {**match, "paletteValue": resolved[0], "paletteSource": resolved[1]}
                    token_findings.append(
                        {
                            "file": rel,
                            "line": line_no,
                            "kind": "tailwind-default-palette",
                            "category": "color",
                            "raw": m.group(0),
                            "resolvedValue": resolved[0] if resolved else None,
                            "resolvedFrom": resolved[1] if resolved else None,
                            "nearestToken": match,
                        }
                    )

            # 3. CSS / SCSS / CSS-in-JS template properties
            for m_css in CSS_PROP_RE.finditer(line):
                # Outside style files, only `prop: value;` counts; `{ color: "#fff" }` objects are JSX styles (step 4).
                if m_css.group(3) != ";" and not is_style_file:
                    continue
                prop, val = m_css.group(1), m_css.group(2).strip()
                if "var(--" not in val and not val.startswith("$"):
                    cat = css_prop_category(prop)
                    if cat in ("color", "border"):
                        for c_raw in HEX_COLOR_RE.findall(val) + FUNC_COLOR_RE.findall(val):
                            token_findings.append(
                                {
                                    "file": rel,
                                    "line": line_no,
                                    "kind": "css-hardcoded-color",
                                    "category": "color",
                                    "raw": f"{prop}: {c_raw}",
                                    "nearestToken": nearest_color_match(c_raw, tokens),
                                }
                            )
                    elif cat in ("spacing", "typography", "radius"):
                        for num, unit in LENGTH_TOKEN_RE.findall(val):
                            raw_len = f"{num}{unit}"
                            if raw_len in ("0px", "0rem", "0em", "1px", "9999px"):
                                continue
                            token_findings.append(
                                {
                                    "file": rel,
                                    "line": line_no,
                                    "kind": "css-hardcoded-length",
                                    "category": cat,
                                    "raw": f"{prop}: {raw_len}",
                                    "nearestToken": nearest_length_match(raw_len, cat, tokens, rem_base),
                                }
                            )
                    elif cat == "shadow" and is_style_file and val not in ("none", "inherit", "initial"):
                        token_findings.append(
                            {
                                "file": rel,
                                "line": line_no,
                                "kind": "css-hardcoded-shadow",
                                "category": "shadow",
                                "raw": f"{prop}: {val}",
                                "nearestToken": None,
                            }
                        )

            # 4. Inline JSX style={{...}} or sx={{...}}
            if not is_style_file:
                for m_js in JSX_STYLE_PROP_RE.finditer(line):
                    prop, val = m_js.group(1), m_js.group(2).strip().strip("'\"")
                    if "var(--" in val:
                        continue
                    cat = css_prop_category(prop)
                    if cat in ("color", "border", "shadow"):
                        # Whole value is a colour ("#fff", "red"), or a shorthand that contains one
                        # ("1px solid #ccc", "0 2px 8px rgba(0,0,0,.2)", "url(a.png) #f6f2ea").
                        colors = [val] if parse_color_rgb(val) else HEX_COLOR_RE.findall(val) + FUNC_COLOR_RE.findall(val)
                        for c_raw in colors:
                            token_findings.append(
                                {
                                    "file": rel,
                                    "line": line_no,
                                    "kind": "inline-style-color",
                                    "category": "color",
                                    "raw": f"{prop}: {c_raw}",
                                    "nearestToken": nearest_color_match(c_raw, tokens),
                                }
                            )
                    elif cat in ("spacing", "typography", "radius"):
                        norm_len = f"{val}px" if re.match(r"^\d+(?:\.\d+)?$", val) else val
                        if norm_len in ("0px", "1px"):
                            continue
                        if parse_length_px(norm_len, rem_base) is not None:
                            token_findings.append(
                                {
                                    "file": rel,
                                    "line": line_no,
                                    "kind": "inline-style-length",
                                    "category": cat,
                                    "raw": f"{prop}: {val}",
                                    "nearestToken": nearest_length_match(norm_len, cat, tokens, rem_base),
                                }
                            )

            # 5. Component duplication structural hints (for agent verification)
            if not is_style_file:
                m_comp = re.search(r"(?:export\s+)?(?:function|const)\s+([A-Z][A-Za-z0-9_]*)\b", line)
                if m_comp:
                    cname = m_comp.group(1)
                    role = infer_component_role(cname)
                    if role and role in comp_by_role:
                        existing = [c for c in comp_by_role[role] if c["path"] != rel and cname not in c["exports"]]
                        if existing:
                            duplication_hints.append(
                                {
                                    "file": rel,
                                    "line": line_no,
                                    "signal": f"new symbol '{cname}' matches role '{role}'",
                                    "existingMatches": [
                                        {"path": c["path"], "exports": c["exports"], "variants": c["variants"]}
                                        for c in existing[:3]
                                    ],
                                }
                            )
                if not is_component_def_file:
                    if re.search(r"<button\b[^>]*\bclass(?:Name)?=", line) and "button" in comp_by_role:
                        duplication_hints.append(
                            {
                                "file": rel,
                                "line": line_no,
                                "signal": "styled native <button> element",
                                "existingMatches": [
                                    {"path": c["path"], "exports": c["exports"], "variants": c["variants"]}
                                    for c in comp_by_role["button"][:3]
                                ],
                            }
                        )
                    if re.search(r"fixed\s+inset-0", line) and "dialog" in comp_by_role:
                        duplication_hints.append(
                            {
                                "file": rel,
                                "line": line_no,
                                "signal": "hand-rolled fixed inset-0 overlay/backdrop",
                                "existingMatches": [
                                    {"path": c["path"], "exports": c["exports"], "variants": c["variants"]}
                                    for c in comp_by_role["dialog"][:3]
                                ],
                            }
                        )

    return {
        "checkedFiles": sorted(target_lines.keys()),
        "tokenFindings": token_findings,
        "duplicationHints": duplication_hints,
        "suppressed": suppressed,
    }


def format_inventory_md(inv: dict[str, Any]) -> str:
    lines = [
        "# System Inventory",
        f"- Styling: {', '.join(inv['stack']['styling']) or 'none detected'}",
        f"- Libraries: {', '.join(inv['stack']['libraries']) or 'none detected'}",
        f"- Tailwind allow default colors: {inv['policy']['tailwindAllowDefaultColors']}",
        f"- Token files ({len(inv['tokenFiles'])}): {', '.join(inv['tokenFiles']) or 'none'}",
        f"- Tokens extracted: {len(inv['tokens'])}",
        f"- Indexed UI components ({len(inv['components'])}):",
    ]
    for c in inv["components"]:
        lines.append(f"  - `{c['path']}` -> {', '.join(c['exports'])} (roles: {', '.join(c['roles']) or 'custom'})")
    lines.append(f"- Peer screens ({len(inv['peerScreens'])}): {', '.join(inv['peerScreens']) or 'none'}")
    if inv["partials"]:
        lines.append(f"- Partial / manual inspection needed: {'; '.join(inv['partials'])}")
    return "\n".join(lines)


def format_check_md(report: dict[str, Any]) -> str:
    inv = report["inventory"]
    scan = report["scan"]
    lines = [
        format_inventory_md(inv),
        "",
        f"# Drift Candidates ({len(scan['tokenFindings'])} token, {len(scan['duplicationHints'])} component hints)",
    ]
    for f in scan["tokenFindings"]:
        via = f" = {f['resolvedValue']} ({f['resolvedFrom']})" if f.get("resolvedValue") else ""
        match_txt = (
            f"{via} -> match: `{f['nearestToken']['token']}` ({f['nearestToken']['value']}, {f['nearestToken']['match']})"
            if f["nearestToken"]
            else f"{via} -> no close token match"
        )
        lines.append(f"- `{f['file']}:{f['line']}` [{f['kind']} / {f['category']}] `{f['raw']}`{match_txt}")
    for h in scan["duplicationHints"]:
        targets = ", ".join(f"{m['path']} ({'/'.join(m['exports'])})" for m in h["existingMatches"])
        lines.append(f"- `{h['file']}:{h['line']}` [duplication hint] {h['signal']} -> existing: {targets}")
    if scan["suppressed"]:
        lines.append(f"- Suppressed items: {len(scan['suppressed'])}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--inventory", action="store_true", help="Extract design system inventory")
    mode.add_argument("--check", action="store_true", help="Scan diff or paths against inventory")
    parser.add_argument("--root", default=".", help="Repository root path")
    parser.add_argument("--diff", help="Git diff target (e.g. main...HEAD or HEAD)")
    parser.add_argument("--paths", nargs="+", help="Explicit file or directory paths to scan")
    parser.add_argument("--format", choices=("json", "md"), default="json", help="Output format")
    args = parser.parse_args()
    try:
        return run(args, parser)
    except DriftScanError as exc:
        print(f"drift_scan: error: {exc}", file=sys.stderr)
        return 2


def run(args: argparse.Namespace, parser: argparse.ArgumentParser) -> int:
    root = pathlib.Path(args.root).resolve()
    if not root.is_dir():
        raise DriftScanError(f"--root {args.root} is not a directory.")
    if (root / "SKILL.md").is_file() and (root / "scripts" / "drift_scan.py").is_file():
        raise DriftScanError(
            f"--root points at the drift-triage skill folder ({root}), not a project. "
            "Run from the project root: python \"<skill-dir>/scripts/drift_scan.py\" --root . ..."
        )
    cfg = load_config(root)
    inventory = build_inventory(root, cfg)

    if args.inventory:
        inventory["peerScreens"] = inventory["peerScreens"][:20]
        print(json.dumps(inventory, indent=2) if args.format == "json" else format_inventory_md(inventory))
        return 0

    if not args.diff and not args.paths:
        parser.error("--check requires either --diff or --paths")

    if args.diff:
        target_lines = get_diff_lines(root, args.diff)
    else:
        target_lines = get_path_lines(root, args.paths, cfg["ignorePaths"])

    # A changed file must not be offered as its own precedent.
    targets = set(target_lines)
    inventory["peerScreens"] = [p for p in inventory["peerScreens"] if p not in targets][:20]
    scan = scan_lines(target_lines, inventory)
    scan["targetFiles"] = sorted(targets)
    payload = {"inventory": inventory, "scan": scan}
    print(json.dumps(payload, indent=2) if args.format == "json" else format_check_md(payload))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
