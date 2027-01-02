#!/usr/bin/env python3
"""Unit tests for squeeze build_report.py and static_scan.py (test-before-fix)."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1] / "skills" / "squeeze"
SCRIPTS = SKILL_DIR / "scripts"


class SqueezeUnitTests(unittest.TestCase):
    def test_report_slider_and_nav_buttons_meet_target_size(self):
        """Regression test for D1-D4 defect: slider and nav buttons must be >= 24px (44px target)."""
        sample = {
            "url": "https://example.test",
            "widths": [1440, 768, 390],
            "ranges": [
                {
                    "code": "S1", "rule": "S1", "title": "Horizontal overflow",
                    "selector": ".hero",
                    "from": 390,
                    "to": 390,
                    "widths": [390],
                    "severity": "hard",
                    "evidence": "scrollWidth 420 > clientWidth 390",
                    "cause": "Fixed width on .hero",
                }
            ],
        }
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            inp = td_path / "before.json"
            out_dir = td_path / "out"
            inp.write_text(json.dumps(sample), encoding="utf-8")
            res = subprocess.run(
                [sys.executable, str(SCRIPTS / "build_report.py"), str(inp), "--out", str(out_dir)],
                capture_output=True,
                text=True,
                check=True,
            )
            html = (out_dir / "squeeze-strip.html").read_text(encoding="utf-8")
            # CSS must explicitly give nav input / range slider and nav button >= 44px min-height
            self.assertRegex(html, r"nav input[^}]*min-height\s*:\s*44px", "Slider must have min-height: 44px")
            self.assertRegex(html, r"nav button[^}]*min-height\s*:\s*44px", "Nav buttons must have min-height: 44px")

    def test_static_scan_clean_responsive_css_has_zero_false_positives(self):
        """Clean responsive CSS with minmax(0, 1fr) and small rem widths should not trigger findings."""
        clean_html = """
        <style>
          .grid { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 1rem; }
          .card { max-width: 100%; min-width: 12rem; }
        </style>
        <div class="grid"><div class="card">Hello</div></div>
        """
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "clean.html"
            p.write_text(clean_html, encoding="utf-8")
            res = subprocess.run(
                [sys.executable, str(SCRIPTS / "static_scan.py"), str(p)],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("No known static pattern surfaced", res.stdout)


if __name__ == "__main__":
    unittest.main()
