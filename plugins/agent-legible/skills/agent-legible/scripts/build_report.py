#!/usr/bin/env python3
"""Build a standalone side-by-side HTML report from Participant Mode captures.

Embeds step screenshots next to the exact accessibility tree snapshot for
Before and After runs so designers can inspect what people see vs what AI
agents read at every step.
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import pathlib
import re
from typing import Any


def load_run(run_dir: pathlib.Path) -> dict[str, Any]:
    trace_path = run_dir / "trace.json"
    if not trace_path.is_file():
        raise FileNotFoundError(f"Missing trace.json in {run_dir}")
    trace = json.loads(trace_path.read_text(encoding="utf-8-sig"))
    steps = []
    for step in trace.get("steps", []):
        item = dict(step)
        png_rel = step.get("screenshot")
        if png_rel and (run_dir / png_rel).is_file():
            raw = (run_dir / png_rel).read_bytes()
            item["screenshot_data_uri"] = "data:image/png;base64," + base64.b64encode(raw).decode("ascii")
        else:
            item["screenshot_data_uri"] = ""

        aria_rel = step.get("aria_file")
        if aria_rel and (run_dir / aria_rel).is_file():
            item["aria_text"] = (run_dir / aria_rel).read_text(encoding="utf-8-sig")
        else:
            item["aria_text"] = ""

        ax_rel = step.get("ax_file")
        if ax_rel and (run_dir / ax_rel).is_file():
            item["ax_data"] = json.loads((run_dir / ax_rel).read_text(encoding="utf-8-sig"))
        else:
            item["ax_data"] = {}
        steps.append(item)
    trace["steps"] = steps
    return trace


def highlight_aria_tree(tree_text: str) -> str:
    """Wrap suspicious/broken vs clean semantic lines in accessible spans."""
    has_ai_refs = "[ref=" in tree_text
    out_lines: list[str] = []
    for raw_line in tree_text.splitlines():
        esc = html.escape(raw_line)
        is_nameless = bool(re.search(r'^\s*-\s+(button|link|textbox)\s*(?:""|"[\d\s×xX+•·.,-]+")?(?:\s*\[|$)', raw_line))
        is_div_soup = "generic" in raw_line and ("[cursor=pointer]" in raw_line or "clickable-div" in raw_line)
        is_unreffed_btn = has_ai_refs and bool(re.search(r"^\s*-\s+(button|link)\b", raw_line)) and "[ref=" not in raw_line
        is_bad = is_nameless or is_div_soup or is_unreffed_btn or "hover-gated" in raw_line
        if is_bad:
            out_lines.append(f'<span class="ax-bad">{esc}</span>')
        elif re.search(r"^\s*-\s+(?:')?(button|link|textbox|combobox|dialog|alert|status)\b", raw_line):
            out_lines.append(f'<span class="ax-good">{esc}</span>')
        else:
            out_lines.append(esc)
    return "\n".join(out_lines)


def summarize_counts(run: dict[str, Any]) -> dict[str, int]:
    tasks = run.get("tasks", [])
    steps = run.get("steps", [])
    passed_tasks = sum(1 for t in tasks if t.get("status") == "PASS")
    stuck_steps = sum(1 for s in steps if s.get("status") in {"STUCK", "WRONG_TARGET", "LOOP"})
    last_diag = steps[-1].get("diagnostics_summary", {}) if steps else {}
    return {
        "tasks_passed": passed_tasks,
        "tasks_total": len(tasks),
        "stuck_steps": stuck_steps,
        "steps_total": len(steps),
        "nameless_controls": int(last_diag.get("nameless_controls", 0)),
        "div_soup_controls": int(last_diag.get("div_soup_controls", 0)),
        "unlabeled_inputs": int(last_diag.get("unlabeled_inputs", 0)),
    }


def render_step_cards(run: dict[str, Any], phase_label: str) -> str:
    cards: list[str] = []
    for step in run.get("steps", []):
        status = step.get("status", "INFO")
        is_fail = status in {"STUCK", "WRONG_TARGET", "LOOP", "ERROR"}
        badge_cls = "badge-stuck" if is_fail else "badge-pass"
        goal = html.escape(str(step.get("goal", f"Step {step.get('step', '')}")))
        detail_raw = str(step.get("detail", ""))
        if step.get("after_stuck"):
            detail_raw += " (after an earlier STUCK step in this task; may be caused by it)"
        detail = html.escape(detail_raw)
        tree_html = highlight_aria_tree(step.get("aria_text", ""))
        diag = step.get("diagnostics_summary", {})
        diag_line = (
            f"Nameless controls: {diag.get('nameless_controls', 0)} · "
            f"Div-soup: {diag.get('div_soup_controls', 0)} · "
            f"Unlabeled inputs: {diag.get('unlabeled_inputs', 0)} · "
            f"Hover-gated: {diag.get('hover_only_controls', 0)}"
        )
        img_block = (
            f'<img src="{step["screenshot_data_uri"]}" alt="{html.escape(phase_label)} step {step.get("step", "")} screenshot" />'
            if step.get("screenshot_data_uri")
            else '<div class="empty-shot">No screenshot captured</div>'
        )
        cards.append(
            f"""
            <article class="step-card {'is-stuck' if is_fail else ''}">
              <header class="step-head">
                <div class="step-title">
                  <span class="step-num">Step {step.get('step', '')}</span>
                  <h3>{goal}</h3>
                </div>
                <span class="badge {badge_cls}">{html.escape(status)}</span>
              </header>
              {f'<p class="step-detail">{detail}</p>' if detail else ''}
              <div class="split">
                <section class="pane pane-human">
                  <div class="pane-label">What a person sees (Screenshot)</div>
                  <div class="shot-wrap">{img_block}</div>
                </section>
                <section class="pane pane-agent">
                  <div class="pane-label">What the agent sees (Accessibility Tree)</div>
                  <pre class="ax-tree"><code>{tree_html}</code></pre>
                  <div class="diag-bar">{html.escape(diag_line)}</div>
                </section>
              </div>
            </article>
            """
        )
    return "\n".join(cards)


def build_html(title: str, before: dict[str, Any] | None, after: dict[str, Any] | None) -> str:
    primary = before or after or {}
    url = html.escape(str(primary.get("url", "")))
    b_counts = summarize_counts(before) if before else None
    a_counts = summarize_counts(after) if after else None

    if b_counts and a_counts:
        summary_html = f"""
        <div class="stats">
          <div class="stat"><span>Tasks passed</span><strong>{b_counts['tasks_passed']}/{b_counts['tasks_total']} → {a_counts['tasks_passed']}/{a_counts['tasks_total']}</strong></div>
          <div class="stat"><span>Stuck steps</span><strong>{b_counts['stuck_steps']} → {a_counts['stuck_steps']}</strong></div>
          <div class="stat"><span>Nameless controls</span><strong>{b_counts['nameless_controls']} → {a_counts['nameless_controls']}</strong></div>
          <div class="stat"><span>Unlabeled inputs</span><strong>{b_counts['unlabeled_inputs']} → {a_counts['unlabeled_inputs']}</strong></div>
        </div>
        """
    elif b_counts:
        summary_html = f"""
        <div class="stats">
          <div class="stat"><span>Tasks passed</span><strong>{b_counts['tasks_passed']}/{b_counts['tasks_total']}</strong></div>
          <div class="stat"><span>Stuck steps</span><strong>{b_counts['stuck_steps']}</strong></div>
          <div class="stat"><span>Nameless controls</span><strong>{b_counts['nameless_controls']}</strong></div>
          <div class="stat"><span>Unlabeled inputs</span><strong>{b_counts['unlabeled_inputs']}</strong></div>
        </div>
        """
    else:
        summary_html = ""

    tabs_html = ""
    if before and after:
        tabs_html = """
        <div class="tabs" role="tablist" aria-label="Run phase">
          <button type="button" class="tab is-active" role="tab" aria-selected="true" data-tab="before">Before fixes (Fail)</button>
          <button type="button" class="tab" role="tab" aria-selected="false" data-tab="after">After fixes (Pass)</button>
        </div>
        """

    before_panel = (
        f'<section id="panel-before" class="tab-panel is-active">{render_step_cards(before, "Before")}</section>'
        if before
        else ""
    )
    after_panel_cls = "tab-panel" if before else "tab-panel is-active"
    after_panel = (
        f'<section id="panel-after" class="{after_panel_cls}">{render_step_cards(after, "After")}</section>'
        if after
        else ""
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(title)}</title>
  <style>
    :root {{
      --paper: #fbf8ef;
      --paper-2: #f2efe7;
      --ink: #231e16;
      --muted: #6f6758;
      --line: #d8d0be;
      --blue: #41538f;
      --red: #b42318;
      --red-bg: #fdeceb;
      --green: #1f6f43;
      --green-bg: #e8f5ee;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--paper);
      color: var(--ink);
      font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      line-height: 1.5;
    }}
    .wrap {{ max-width: 1360px; margin: 0 auto; padding: 32px 24px 64px; }}
    h1 {{ margin: 0 0 6px; font-size: 28px; letter-spacing: -0.02em; }}
    .meta {{ color: var(--muted); font-size: 14px; margin-bottom: 20px; }}
    .stats {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 12px;
      margin: 20px 0 24px;
    }}
    .stat {{
      background: var(--paper-2);
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 12px 14px;
    }}
    .stat span {{ display: block; font-size: 12px; color: var(--muted); }}
    .stat strong {{ font-size: 20px; font-weight: 600; }}
    .tabs {{ display: flex; gap: 8px; margin-bottom: 20px; }}
    .tab {{
      appearance: none;
      border: 1px solid var(--line);
      background: var(--paper-2);
      color: var(--ink);
      padding: 8px 16px;
      border-radius: 8px;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
    }}
    .tab.is-active {{ background: var(--ink); color: var(--paper); border-color: var(--ink); }}
    .tab-panel {{ display: none; }}
    .tab-panel.is-active {{ display: block; }}
    .step-card {{
      background: #fffdf8;
      border: 1px solid var(--line);
      border-radius: 12px;
      padding: 18px;
      margin-bottom: 22px;
    }}
    .step-card.is-stuck {{ border-color: #e2a29d; }}
    .step-head {{ display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 8px; }}
    .step-title {{ display: flex; align-items: center; gap: 10px; }}
    .step-num {{
      font-size: 12px; font-weight: 700; text-transform: uppercase;
      color: var(--blue); background: #eef1fa; padding: 3px 8px; border-radius: 999px;
    }}
    h3 {{ margin: 0; font-size: 17px; }}
    .badge {{ font-size: 12px; font-weight: 700; padding: 4px 10px; border-radius: 999px; }}
    .badge-pass {{ background: var(--green-bg); color: var(--green); }}
    .badge-stuck {{ background: var(--red-bg); color: var(--red); }}
    .step-detail {{ margin: 6px 0 14px; color: var(--muted); font-size: 14px; }}
    .split {{ display: grid; grid-template-columns: 1.05fr 0.95fr; gap: 16px; align-items: start; }}
    @media (max-width: 960px) {{ .split {{ grid-template-columns: 1fr; }} }}
    .pane {{ border: 1px solid var(--line); border-radius: 8px; overflow: hidden; background: var(--paper); }}
    .pane-label {{
      font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.04em;
      color: var(--muted); background: var(--paper-2); padding: 8px 12px; border-bottom: 1px solid var(--line);
    }}
    .shot-wrap img {{ display: block; width: 100%; height: auto; }}
    .empty-shot {{ padding: 40px; text-align: center; color: var(--muted); font-size: 14px; }}
    .ax-tree {{
      margin: 0; padding: 12px; font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
      font-size: 12px; line-height: 1.5; max-height: 460px; overflow: auto; white-space: pre;
    }}
    .ax-bad {{ display: inline-block; width: 100%; background: var(--red-bg); color: var(--red); font-weight: 600; }}
    .ax-good {{ display: inline-block; width: 100%; background: var(--green-bg); color: var(--green); }}
    .diag-bar {{
      font-size: 12px; color: var(--muted); background: var(--paper-2);
      padding: 8px 12px; border-top: 1px solid var(--line);
    }}
  </style>
</head>
<body>
  <main class="wrap">
    <h1>{html.escape(title)}</h1>
    <div class="meta">Target: <code>{url}</code> · Generated by <code>agent-legible</code></div>
    {summary_html}
    {tabs_html}
    {before_panel}
    {after_panel}
  </main>
  <script>
    for (const btn of document.querySelectorAll('.tab')) {{
      btn.addEventListener('click', () => {{
        const target = btn.dataset.tab;
        for (const b of document.querySelectorAll('.tab')) {{
          const active = b.dataset.tab === target;
          b.classList.toggle('is-active', active);
          b.setAttribute('aria-selected', String(active));
        }}
        for (const p of document.querySelectorAll('.tab-panel')) {{
          p.classList.toggle('is-active', p.id === 'panel-' + target);
        }}
      }});
    }}
  </script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", help="Directory from before-fix Participant Mode run")
    parser.add_argument("--after", help="Directory from after-fix Participant Mode run")
    parser.add_argument("--run", help="Single-pass run directory (alias for --before)")
    parser.add_argument("--title", default="Agent-Legible Usability & Accessibility-Tree Report")
    parser.add_argument("--out", default="agent-legible-report.html")
    args = parser.parse_args()

    before_dir = args.before or args.run
    if not before_dir and not args.after:
        parser.error("Provide --before/--run and/or --after")

    before = load_run(pathlib.Path(before_dir)) if before_dir else None
    after = load_run(pathlib.Path(args.after)) if args.after else None

    out_path = pathlib.Path(args.out)
    out_path.write_text(build_html(args.title, before, after), encoding="utf-8")
    print(f"Wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
