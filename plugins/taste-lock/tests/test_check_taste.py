#!/usr/bin/env python3
"""Unit and contract tests for taste-lock (test-before-fix)."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

PLUGIN_DIR = Path(__file__).resolve().parent.parent
SKILL_DIR = PLUGIN_DIR / "skills" / "taste-lock"
SCRIPT = SKILL_DIR / "scripts" / "check_taste.py"
SKILL_MD = SKILL_DIR / "SKILL.md"


def test_generic_tl_ids_and_disguised_patterns() -> None:
    """Projects using TL-001/TL-002 IDs must parse and validate cleanly without renaming."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        tl_dir = root / ".taste-lock"
        tl_dir.mkdir()
        (tl_dir / "journal.md").write_text(
            "# Taste Lock Journal\n\n"
            "## Killed decisions\n\n"
            "### TL-001 No pill badges on cards\n"
            "- **Category:** shape\n\n"
            "### TL-002 No purple SaaS gradients\n"
            "- **Category:** color\n\n"
            "## Exceptions\n\n"
            "### TL-004 Compact sticky header on docs\n"
            "- **Scope:** docs/**\n",
            encoding="utf-8",
        )
        (tl_dir / "rules.json").write_text(
            json.dumps({
                "version": 1,
                "killed_rules": [
                    {
                        "id": "TL-001",
                        "title": "No pill badges on cards",
                        "replacement": "Use rounded-sm",
                        "patterns": [r"\brounded-full\b"],
                        "disguised_patterns": [r"borderRadius\s*:\s*['\"]?999(?:9)?px['\"]?"],
                    },
                    {
                        "id": "TL-002",
                        "title": "No purple SaaS gradients",
                        "replacement": "Use flat cream surface",
                        "patterns": [r"from-purple-\d+"],
                    },
                ],
                "exceptions": {"TL-004": {"paths": ["docs/**"], "rule_ids": ["TL-001"]}},
            }),
            encoding="utf-8",
        )
        src = root / "src"
        src.mkdir()
        (src / "PricingCard.tsx").write_text(
            "export function PricingCard() {\n"
            "  return <div className='bg-gradient-to-r from-purple-600'>"
            "<span style={{borderRadius: '999px'}}>Pro</span></div>;\n"
            "}\n",
            encoding="utf-8",
        )
        (src / "CleanCard.tsx").write_text(
            "export function CleanCard() {\n"
            "  return <div className='bg-[#F5F3EE] border border-[#121826] rounded-sm'>Clean</div>;\n"
            "}\n",
            encoding="utf-8",
        )
        docs = root / "docs"
        docs.mkdir()
        (docs / "Header.tsx").write_text(
            "export const Header = () => <header className='rounded-full'>Docs</header>; /* taste-lock-allow: TL-004 */\n",
            encoding="utf-8",
        )

        val = subprocess.run(
            [sys.executable, str(SCRIPT), "--project", str(root), "--validate", "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        assert val.returncode == 0, f"validate failed for TL-001 IDs: {val.stdout} {val.stderr}"

        res = subprocess.run(
            [sys.executable, str(SCRIPT), "--project", str(root), "--all", "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        assert res.returncode != 0, f"Expected findings exit code != 0, got 0: {res.stdout}"
        data = json.loads(res.stdout)
        findings = data.get("findings", [])
        ids = {f["rule_id"] for f in findings}
        files = {f["file"] for f in findings}
        assert "TL-001" in ids, f"Missing TL-001 in {findings}"
        assert "TL-002" in ids, f"Missing TL-002 in {findings}"
        assert not any("CleanCard" in fl for fl in files), f"False positive on CleanCard: {findings}"
        assert not any("Header.tsx" in fl for fl in files), f"Allow marker TL-004 not respected: {findings}"


def test_skill_contract() -> None:
    text = SKILL_MD.read_text(encoding="utf-8")
    assert "\u2014" not in text, "SKILL.md must not contain em dashes"
    assert "preserve" in text.lower() and "rule id" in text.lower(), (
        "SKILL.md must explicitly instruct preserving existing project rule IDs"
    )


if __name__ == "__main__":
    failures = []
    for fn in (test_generic_tl_ids_and_disguised_patterns, test_skill_contract):
        try:
            fn()
            print(f"PASS: {fn.__name__}")
        except AssertionError as exc:
            print(f"FAIL: {fn.__name__}: {exc}")
            failures.append(fn.__name__)
    sys.exit(1 if failures else 0)
