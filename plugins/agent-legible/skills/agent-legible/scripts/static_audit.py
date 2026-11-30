#!/usr/bin/env python3
"""Static HTML/JSX agent-legibility auditor (zero external dependencies).

Parses pasted HTML or JSX-like markup, builds a simulated accessibility tree
marked as static approximation, and flags common agent-blindness traps:
  - NAMELESS_CONTROL (icon-only buttons or links without accessible names)
  - DIV_SOUP_CONTROL (clickable div/span or custom dropdown lacking semantics)
  - HOVER_GATED_CONTROL (actions gated behind :hover / group-hover classes)
  - UNLABELED_INPUT (inputs relying on placeholder or lacking <label>/aria-label)
  - FAKE_NAVIGATION (<a> without href or non-link nav handlers)
  - UNCONTAINED_DIALOG (custom modal wrappers lacking dialog/aria-modal)
  - NAMELESS_DIALOG (dialog with no aria-labelledby or aria-label)
  - MISSING_LIVE_REGION (error/status/toast boxes without role=alert|status)
  - DISCONNECTED_FIELD_ERROR (error text not linked via aria-describedby)
  - DISABLED_WITHOUT_REASON (disabled button with no linked explanation)
  - MISSING_MAIN_LANDMARK (full page snippet missing <main>)
"""

from __future__ import annotations

import argparse
import html
import json
import pathlib
import re
import sys
from dataclasses import dataclass, field
from html.parser import HTMLParser
from typing import Any

VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}
SKIP_CONTENT_TAGS = {"script", "style", "noscript", "template"}
HEADING_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
INTERACTIVE_NATIVE_ROLES = {
    "button": "button",
    "select": "combobox",
    "textarea": "textbox",
    "summary": "button",
}
LANDMARK_ROLES = {
    "main": "main",
    "nav": "navigation",
    "header": "banner",
    "footer": "contentinfo",
    "aside": "complementary",
    "dialog": "dialog",
    "form": "form",
}


@dataclass
class Node:
    tag: str
    attrs: dict[str, str]
    line: int
    children: list[Node | str] = field(default_factory=list)
    parent: Node | None = None

    def attr(self, *names: str) -> str | None:
        for name in names:
            if name in self.attrs:
                return self.attrs[name]
            low = name.lower()
            if low in self.attrs:
                return self.attrs[low]
        return None

    def has_attr(self, *names: str) -> bool:
        return any(n in self.attrs or n.lower() in self.attrs for n in names)

    def classes(self) -> list[str]:
        raw = self.attr("class", "className") or ""
        return [c for c in raw.split() if c]


def normalize_jsx_markup(raw: str) -> str:
    """Lightly normalize JSX attributes/self-closing components for HTMLParser."""
    # Convert JSX expression props like onClick={() => ...} or disabled={!ok}
    # into placeholder attributes without clobbering string literals inside tags.
    out: list[str] = []
    i = 0
    n = len(raw)
    in_tag = False
    quote: str | None = None

    while i < n:
        ch = raw[i]
        if not in_tag:
            if ch == "<" and i + 1 < n and (raw[i + 1].isalpha() or raw[i + 1] in "/!"):
                in_tag = True
            out.append(ch)
            i += 1
            continue

        if quote:
            out.append(ch)
            if ch == quote and (i == 0 or raw[i - 1] != "\\"):
                quote = None
            i += 1
            continue

        if ch in ('"', "'"):
            quote = ch
            out.append(ch)
            i += 1
            continue

        if ch == "{":
            depth = 1
            j = i + 1
            q2: str | None = None
            while j < n and depth > 0:
                cj = raw[j]
                if q2:
                    if cj == q2 and raw[j - 1] != "\\":
                        q2 = None
                else:
                    if cj in ('"', "'", "`"):
                        q2 = cj
                    elif cj == "{":
                        depth += 1
                    elif cj == "}":
                        depth -= 1
                j += 1
            expr = raw[i + 1:max(i + 1, j - 1)].strip().replace('"', "'")
            out.append(f'"{expr[:120]}"')
            i = j
            continue

        if ch == ">":
            in_tag = False
        out.append(ch)
        i += 1

    text = "".join(out)
    # Expand self-closing non-void tags (<TrashIcon /> -> <TrashIcon></TrashIcon>)
    text = re.sub(
        r"<([A-Za-z][A-Za-z0-9:_-]*)(\s[^<>]*?)?\s*/>",
        lambda m: (
            m.group(0)
            if m.group(1).lower() in VOID_TAGS
            else f"<{m.group(1)}{m.group(2) or ''}></{m.group(1)}>"
        ),
        text,
    )
    return text


class TreeBuilder(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node(tag="document", attrs={}, line=1)
        self.stack: list[Node] = [self.root]
        self.style_blocks: list[tuple[int, str]] = []
        self._in_style_line: int | None = None
        self._style_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        line, _ = self.getpos()
        attr_map: dict[str, str] = {}
        for k, v in attrs:
            attr_map[k] = "" if v is None else v
        node = Node(tag=tag.lower(), attrs=attr_map, line=line, parent=self.stack[-1])
        self.stack[-1].children.append(node)
        if node.tag == "style":
            self._in_style_line = line
            self._style_buf = []
        if node.tag not in VOID_TAGS:
            self.stack.append(node)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        line, _ = self.getpos()
        attr_map = {k: ("" if v is None else v) for k, v in attrs}
        node = Node(tag=tag.lower(), attrs=attr_map, line=line, parent=self.stack[-1])
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "style" and self._in_style_line is not None:
            self.style_blocks.append((self._in_style_line, "".join(self._style_buf)))
            self._in_style_line = None
            self._style_buf = []
        for idx in range(len(self.stack) - 1, 0, -1):
            if self.stack[idx].tag == t:
                del self.stack[idx:]
                break

    def handle_data(self, data: str) -> None:
        if self._in_style_line is not None:
            self._style_buf.append(data)
            return
        if data.strip():
            self.stack[-1].children.append(" ".join(data.split()))


def iter_nodes(node: Node):
    yield node
    for ch in node.children:
        if isinstance(ch, Node):
            yield from iter_nodes(ch)


def collect_id_map(root: Node) -> dict[str, Node]:
    mapping: dict[str, Node] = {}
    for node in iter_nodes(root):
        el_id = node.attr("id")
        if el_id:
            mapping[el_id] = node
    return mapping


def collect_labels(root: Node) -> dict[str, Node]:
    labels: dict[str, Node] = {}
    for node in iter_nodes(root):
        if node.tag == "label":
            target = node.attr("for", "htmlFor")
            if target:
                labels[target] = node
    return labels


def inner_accessible_text(node: Node, include_hidden: bool = False) -> str:
    if not include_hidden and (
        node.attr("aria-hidden") == "true"
        or node.has_attr("hidden")
        or node.tag in SKIP_CONTENT_TAGS
        or node.tag == "svg"
    ):
        return ""
    if node.tag == "img":
        alt = node.attr("alt")
        return alt.strip() if alt else ""
    parts: list[str] = []
    for ch in node.children:
        if isinstance(ch, str):
            parts.append(ch)
        else:
            txt = inner_accessible_text(ch, include_hidden=include_hidden)
            if txt:
                parts.append(txt)
    return " ".join(" ".join(parts).split())


def accessible_name(node: Node, id_map: dict[str, Node], labels: dict[str, Node]) -> str:
    labelledby = node.attr("aria-labelledby")
    if labelledby:
        parts = []
        for ref_id in labelledby.split():
            target = id_map.get(ref_id)
            if target:
                t = inner_accessible_text(target, include_hidden=True)
                if t:
                    parts.append(t)
        if parts:
            return " ".join(parts)

    aria_label = node.attr("aria-label")
    if aria_label and aria_label.strip():
        return aria_label.strip()

    if node.tag in {"input", "select", "textarea"}:
        el_id = node.attr("id")
        if el_id and el_id in labels:
            t = inner_accessible_text(labels[el_id])
            if t:
                return t
        cur = node.parent
        while cur is not None:
            if cur.tag == "label":
                t = inner_accessible_text(cur)
                if t:
                    return t
                break
            cur = cur.parent
        if node.tag == "input":
            itype = (node.attr("type") or "text").lower()
            if itype in {"submit", "button", "reset"}:
                val = node.attr("value")
                if val and val.strip():
                    return val.strip()
                if itype == "submit":
                    return "Submit"
                if itype == "reset":
                    return "Reset"
        title = node.attr("title")
        if title and title.strip():
            return title.strip()
        return ""

    if node.tag in {"header", "footer", "nav", "main", "aside", "form", "dialog", "article", "section"} or (
        node.attr("role") in {"banner", "contentinfo", "navigation", "main", "complementary", "form", "dialog", "alertdialog", "list"}
    ):
        title = node.attr("title")
        return title.strip() if title else ""

    text = inner_accessible_text(node)
    if text:
        return text
    title = node.attr("title")
    return title.strip() if title else ""


def is_nameless_or_symbol_only(name: str) -> bool:
    if not name:
        return True
    return bool(re.fullmatch(r"[\d\s×xX+•·.,:;!?/\\|-]+", name))


def has_dialog_ancestor(node: Node) -> bool:
    cur = node.parent
    while cur is not None:
        if cur.tag == "dialog" or cur.attr("role") in {"dialog", "alertdialog"}:
            return True
        cur = cur.parent
    return False


def element_role(node: Node) -> str | None:
    explicit = node.attr("role")
    if explicit:
        return explicit.split()[0]
    if node.tag == "a":
        return "link" if node.has_attr("href") else "generic"
    if node.tag == "input":
        itype = (node.attr("type") or "text").lower()
        if itype == "hidden":
            return None
        if itype in {"submit", "button", "reset"}:
            return "button"
        if itype == "checkbox":
            return "checkbox"
        if itype == "radio":
            return "radio"
        return "textbox"
    if node.tag in INTERACTIVE_NATIVE_ROLES:
        return INTERACTIVE_NATIVE_ROLES[node.tag]
    if node.tag in HEADING_TAGS:
        return "heading"
    if node.tag in LANDMARK_ROLES:
        return LANDMARK_ROLES[node.tag]
    if node.tag == "img":
        alt = node.attr("alt")
        if alt == "":
            return None
        return "img"
    if node.tag in {"ul", "ol"}:
        return "list"
    if node.tag == "li":
        return "listitem"
    if node.tag in {"div", "span"}:
        return "generic"
    return None


def is_hidden_static(node: Node) -> bool:
    if node.attr("aria-hidden") == "true" or node.has_attr("hidden"):
        return True
    style = (node.attr("style") or "").lower().replace(" ", "")
    if "display:none" in style or "visibility:hidden" in style:
        return True
    classes = set(node.classes())
    if "hidden" in classes and not any(c.startswith(("hover:", "group-hover:", "focus:", "md:", "lg:")) for c in classes):
        return True
    return False


def format_snippet(node: Node) -> str:
    parts = [node.tag]
    for key in ("id", "type", "role", "class", "className", "aria-label", "placeholder"):
        val = node.attrs.get(key)
        if val is not None:
            short = val if len(val) <= 45 else val[:42] + "..."
            parts.append(f'{key}="{short}"')
    return "<" + " ".join(parts) + ">"


def build_simulated_tree(
    node: Node,
    id_map: dict[str, Node],
    labels: dict[str, Node],
    depth: int = 0,
    lines: list[str] | None = None,
) -> list[str]:
    if lines is None:
        lines = []
    if node.tag == "document":
        for ch in node.children:
            if isinstance(ch, Node):
                build_simulated_tree(ch, id_map, labels, depth=0, lines=lines)
        return lines

    if node.tag in SKIP_CONTENT_TAGS or is_hidden_static(node):
        return lines

    role = element_role(node)
    name = accessible_name(node, id_map, labels)
    classes = node.classes()
    hover_gated = any(
        c.startswith(("group-hover:", "hover:")) and any(k in c for k in ("opacity", "block", "flex", "visible", "inline"))
        for c in classes
    ) or node.has_attr("onmouseenter", "onMouseEnter", "onmouseover", "onMouseOver")
    clickable_div = node.tag in {"div", "span", "li", "p"} and node.has_attr("onclick", "onClick")

    states: list[str] = []
    if node.tag in HEADING_TAGS:
        states.append(f"level={node.tag[1]}")
    if node.has_attr("disabled"):
        states.append("disabled")
    if node.attr("aria-expanded") is not None:
        states.append(f"expanded={node.attr('aria-expanded')}")
    if node.attr("aria-invalid") == "true":
        states.append("invalid")
    if node.tag in {"input", "textarea"} and not name and node.attr("placeholder"):
        states.append(f'placeholder="{node.attr("placeholder")}"')
    if hover_gated:
        states.append("hover-gated")
    if clickable_div and role == "generic":
        states.append("clickable-div")

    should_emit = False
    if role and role != "generic":
        should_emit = True
    elif role == "generic" and (clickable_div or hover_gated):
        should_emit = True

    indent = "  " * depth
    next_depth = depth

    if should_emit and role:
        label_str = f' "{name}"' if name else ' ""'
        if role in {"main", "navigation", "banner", "contentinfo", "complementary", "list", "form"} and not name:
            label_str = ""
        state_str = f" [{', '.join(states)}]" if states else ""
        lines.append(f"{indent}- {role}{label_str}{state_str}")
        next_depth = depth + 1

    # Leaf interactive roles don't need redundant child text emitted when name already captures it
    if role in {"button", "link", "heading", "textbox", "checkbox", "radio", "img"}:
        return lines

    for ch in node.children:
        if isinstance(ch, Node):
            build_simulated_tree(ch, id_map, labels, depth=next_depth, lines=lines)
        elif isinstance(ch, str) and ch.strip() and role == "listitem":
            lines.append(f"{'  ' * next_depth}- text \"{ch.strip()}\"")

    return lines


def analyze(raw_markup: str) -> dict[str, Any]:
    normalized = normalize_jsx_markup(raw_markup)
    builder = TreeBuilder()
    builder.feed(normalized)
    builder.close()

    root = builder.root
    id_map = collect_id_map(root)
    labels = collect_labels(root)

    findings: list[dict[str, Any]] = []
    has_main = False
    described_ids: set[str] = set()
    for _n in iter_nodes(root):
        for _ref in (_n.attr("aria-describedby", "aria-errormessage") or "").split():
            described_ids.add(_ref)

    for node in iter_nodes(root):
        if node.tag in SKIP_CONTENT_TAGS or node.tag == "document":
            continue
        if node.tag == "main" or node.attr("role") == "main":
            has_main = True

        classes = node.classes()
        class_str = " ".join(classes).lower()
        name = accessible_name(node, id_map, labels)
        role = element_role(node)

        # 1. Nameless icon button or link (including numeric-only badge icons like button "0")
        if node.tag == "button" or (node.tag == "a" and node.has_attr("href")) or role == "button":
            if is_nameless_or_symbol_only(name) and not is_hidden_static(node):
                reason = (
                    f'exposes only "{name}" rather than an action name'
                    if name
                    else "has an empty accessible name in the accessibility tree"
                )
                findings.append({
                    "id": f"F{len(findings) + 1:02d}",
                    "line": node.line,
                    "severity": "HIGH",
                    "category": "NAMELESS_CONTROL",
                    "element": format_snippet(node),
                    "summary": f"<{node.tag}> {reason}.",
                    "fix": f"Add a concise aria-label or .sr-only text to <{node.tag}> and aria-hidden=\"true\" on decorative SVGs.",
                })

        # 2. Div-soup clickable controls & fake dropdowns
        if node.tag in {"div", "span", "li", "p"}:
            has_click = node.has_attr("onclick", "onClick")
            looks_dropdown = any(k in class_str for k in ("dropdown", "select-box", "custom-select", "combobox", "menu-trigger"))
            has_native_sem = node.attr("role") in {"button", "menuitem", "option", "tab", "combobox", "checkbox", "switch", "link"}
            if has_click and not has_native_sem:
                findings.append({
                    "id": f"F{len(findings) + 1:02d}",
                    "line": node.line,
                    "severity": "HIGH",
                    "category": "DIV_SOUP_CONTROL",
                    "element": format_snippet(node),
                    "summary": f"Clickable <{node.tag}> exposes role 'generic' instead of an interactive control.",
                    "fix": "Replace with native <button type=\"button\">, <a href>, or <select> preserving existing classes.",
                })
            elif has_click and has_native_sem and not node.has_attr("tabindex", "tabIndex"):
                findings.append({
                    "id": f"F{len(findings) + 1:02d}",
                    "line": node.line,
                    "severity": "MEDIUM",
                    "category": "DIV_SOUP_CONTROL",
                    "element": format_snippet(node),
                    "summary": f"<{node.tag} role=\"{node.attr('role')}\"> handles click without tabIndex keyboard focus.",
                    "fix": "Prefer native <button>/<select>, or add tabIndex=0 and Enter/Space key handlers.",
                })
            elif looks_dropdown and not has_native_sem and not any(
                isinstance(ch, Node) and ch.tag in {"select", "button"} for ch in node.children
            ):
                findings.append({
                    "id": f"F{len(findings) + 1:02d}",
                    "line": node.line,
                    "severity": "HIGH",
                    "category": "DIV_SOUP_CONTROL",
                    "element": format_snippet(node),
                    "summary": "Custom dropdown container lacks native <select> or ARIA combobox/listbox semantics.",
                    "fix": "Use <select> + <option> (or <button aria-haspopup=\"listbox\" aria-expanded> + role=\"listbox\"/\"option\").",
                })

        # 3. Hover-gated actions
        hover_reveal_classes = [
            c for c in classes
            if c.startswith(("group-hover:", "hover:")) and any(k in c for k in ("opacity-100", "block", "flex", "inline", "visible"))
        ]
        if hover_reveal_classes or node.has_attr("onmouseenter", "onMouseEnter"):
            has_focus_reveal = any(c.startswith(("focus:", "focus-within:", "group-focus-within:")) for c in classes)
            if not has_focus_reveal:
                findings.append({
                    "id": f"F{len(findings) + 1:02d}",
                    "line": node.line,
                    "severity": "HIGH",
                    "category": "HOVER_GATED_CONTROL",
                    "element": format_snippet(node),
                    "summary": "Action or menu visibility relies on pointer hover without focus/click parity.",
                    "fix": "Keep action visible or reveal with focus-within / click-toggled <button aria-expanded>.",
                })

        # 4. Unlabeled or placeholder-only form controls
        if node.tag in {"input", "select", "textarea"}:
            itype = (node.attr("type") or "text").lower()
            if itype not in {"hidden", "submit", "button", "reset", "image"} and not name:
                ph = node.attr("placeholder")
                detail = f' (relies only on placeholder="{ph}")' if ph else ""
                findings.append({
                    "id": f"F{len(findings) + 1:02d}",
                    "line": node.line,
                    "severity": "HIGH",
                    "category": "UNLABELED_INPUT",
                    "element": format_snippet(node),
                    "summary": f"<{node.tag}> has no programmatic label{detail}.",
                    "fix": "Add a matching <label for=\"...\"> (or aria-label if space is constrained) plus id.",
                })

        # 5. Fake <a> without href
        if node.tag == "a" and not node.has_attr("href") and node.has_attr("onclick", "onClick"):
            findings.append({
                "id": f"F{len(findings) + 1:02d}",
                "line": node.line,
                "severity": "MEDIUM",
                "category": "FAKE_NAVIGATION",
                "element": format_snippet(node),
                "summary": "<a> element lacks href and uses click handler instead of real navigation.",
                "fix": "Add href=\"...\" for routes or convert to <button type=\"button\"> for actions.",
            })

        # 6. Uncontained dialog / modal
        if node.attr("role") == "dialog" and node.attr("aria-modal") != "true":
            findings.append({
                "id": f"F{len(findings) + 1:02d}",
                "line": node.line,
                "severity": "MEDIUM",
                "category": "UNCONTAINED_DIALOG",
                "element": format_snippet(node),
                "summary": "Dialog overlay lacks aria-modal=\"true\" so background elements remain active to agents.",
                "fix": "Use native <dialog>.showModal() or set aria-modal=\"true\" and inert on background.",
            })
        elif (
            node.tag == "div"
            and any(c in {"modal", "drawer", "modal-dialog", "dialog-backdrop"} for c in classes)
            and node.attr("role") not in {"dialog", "alertdialog"}
            and not has_dialog_ancestor(node)
        ):
            findings.append({
                "id": f"F{len(findings) + 1:02d}",
                "line": node.line,
                "severity": "MEDIUM",
                "category": "UNCONTAINED_DIALOG",
                "element": format_snippet(node),
                "summary": "Modal/drawer container uses plain <div> without dialog semantics.",
                "fix": "Convert to native <dialog> or add role=\"dialog\" aria-modal=\"true\" aria-labelledby.",
            })

        # 6b. Dialog with no accessible name: the agent sees `dialog ""` and cannot tell
        # which modal opened (cart, confirm delete, sign in), so it cannot plan the next step.
        if (node.tag == "dialog" or node.attr("role") in {"dialog", "alertdialog"}) and not accessible_name(
            node, id_map, labels
        ):
            findings.append({
                "id": f"F{len(findings) + 1:02d}",
                "line": node.line,
                "severity": "MEDIUM",
                "category": "NAMELESS_DIALOG",
                "element": format_snippet(node),
                "summary": "Dialog has no accessible name, so the agent cannot tell which modal opened.",
                "fix": "Point aria-labelledby at the dialog's visible heading, or add a short aria-label.",
            })

        # 7. Silent error/toast regions
        if node.tag in {"div", "p", "span"} and any(k in class_str for k in ("error-banner", "toast", "alert-banner")):
            if node.attr("role") not in {"alert", "status"} and not node.has_attr("aria-live"):
                findings.append({
                    "id": f"F{len(findings) + 1:02d}",
                    "line": node.line,
                    "severity": "MEDIUM",
                    "category": "MISSING_LIVE_REGION",
                    "element": format_snippet(node),
                    "summary": "Error/toast container lacks role=\"alert\" or role=\"status\" live announcement.",
                    "fix": "Add role=\"alert\" (urgent errors) or role=\"status\" (updates), and link field errors via aria-describedby.",
                })

        # 8. Field error text not linked to its input
        if (
            node.tag in {"p", "span", "div", "small"}
            and re.search(r"(^|\s)(text-(red|rose|danger)-?\d*|error|field-error|invalid-feedback|form-error)(\s|$)", class_str)
            and not any(k in class_str for k in ("error-banner", "toast", "alert-banner"))
            and node.attr("role") not in {"alert", "status"}
            and not node.has_attr("aria-live")
            and (node.attr("id") or "") not in described_ids
            and inner_accessible_text(node).strip()
        ):
            findings.append({
                "id": f"F{len(findings) + 1:02d}",
                "line": node.line,
                "severity": "MEDIUM",
                "category": "DISCONNECTED_FIELD_ERROR",
                "element": format_snippet(node),
                "summary": "Error text is only visual: it is not linked to its field or announced.",
                "fix": "Give the error an id, add aria-describedby=\"<id>\" and aria-invalid=\"true\" on the input, or role=\"alert\" for a summary.",
            })

        # 9. Disabled submit with no stated reason
        if (
            node.tag == "button"
            and node.has_attr("disabled")
            and (node.attr("disabled") or "").strip().lower() not in {"false", "'false'"}
            and not node.has_attr("aria-describedby")
        ):
            findings.append({
                "id": f"F{len(findings) + 1:02d}",
                "line": node.line,
                "severity": "LOW",
                "category": "DISABLED_WITHOUT_REASON",
                "element": format_snippet(node),
                "summary": "Button is disabled with no programmatic reason; an agent cannot tell what is missing.",
                "fix": "Keep the button enabled and validate on submit, or link the reason with aria-describedby.",
            })

    # Inspect embedded <style> blocks for :hover visibility rules
    for style_line, css in builder.style_blocks:
        if re.search(r":hover[^{]*\{[^}]*(display\s*:\s*(block|flex|grid)|opacity\s*:\s*1|visibility\s*:\s*visible)", css, re.I):
            findings.append({
                "id": f"F{len(findings) + 1:02d}",
                "line": style_line,
                "severity": "HIGH",
                "category": "HOVER_GATED_CONTROL",
                "element": "<style> :hover rule",
                "summary": "CSS rule reveals elements exclusively on :hover without :focus-within / click state.",
                "fix": "Pair :hover selectors with :focus-within or use click-triggered disclosure state.",
            })

    if ("<body" in raw_markup.lower() or "<html" in raw_markup.lower()) and not has_main:
        findings.append({
            "id": f"F{len(findings) + 1:02d}",
            "line": 1,
            "severity": "LOW",
            "category": "MISSING_MAIN_LANDMARK",
            "element": "<body>",
            "summary": "Full document snippet is missing a <main> landmark.",
            "fix": "Wrap primary page content in <main>.",
        })

    tree_lines = build_simulated_tree(root, id_map, labels)
    tree_text = "\n".join(tree_lines) if tree_lines else "(empty simulated accessibility tree)"

    return {
        "mode": "static_html_simulation",
        "note": "Simulated A11y Tree — static parse without runtime CSS/JS",
        "finding_count": len(findings),
        "tree_lines": tree_lines,
        "tree_text": tree_text,
        "findings": findings,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "## [Simulated A11y Tree — static parse without runtime CSS/JS]",
        "",
        "```yaml",
        report["tree_text"],
        "```",
        "",
        f"## Findings ({report['finding_count']})",
        "",
    ]
    if not report["findings"]:
        lines.append("No static agent-legibility blockers detected.")
        return "\n".join(lines)

    lines.extend([
        "| ID | Line | Severity | Category | Summary | Recommended Fix |",
        "|---|---|---|---|---|---|",
    ])
    for f in report["findings"]:
        summary = f["summary"].replace("|", "\\|")
        fix = f["fix"].replace("|", "\\|")
        lines.append(f"| {f['id']} | {f['line']} | {f['severity']} | `{f['category']}` | {summary} | {fix} |")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Path to HTML/JSX file, or '-' for stdin")
    parser.add_argument("--format", choices=["markdown", "json", "both"], default="markdown")
    parser.add_argument("--out-json", help="Optional path to write JSON report")
    parser.add_argument("--out-tree", help="Optional path to write simulated tree YAML")
    args = parser.parse_args()

    if args.input == "-":
        raw = sys.stdin.read()
    else:
        raw = pathlib.Path(args.input).read_text(encoding="utf-8-sig")

    report = analyze(raw)

    if args.out_json:
        pathlib.Path(args.out_json).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if args.out_tree:
        pathlib.Path(args.out_tree).write_text(report["tree_text"] + "\n", encoding="utf-8")

    if args.format == "json":
        print(json.dumps(report, indent=2))
    elif args.format == "markdown":
        print(render_markdown(report))
    else:
        print(render_markdown(report))
        print("\n---\n")
        print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
