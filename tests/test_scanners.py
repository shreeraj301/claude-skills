"""Fixture tests for the bundled scanners. Standard library only.

Run from the repo root:  python -m unittest discover -s tests -v

Each test names a real kind of AI-built drift and asserts the scanner catches
it (or, for clean code, stays quiet). When you fix a scanner bug, add the
fixture line that would have caught it first.
"""

from __future__ import annotations

import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures"
DRIFT = ROOT / "plugins/drift-triage/skills/drift-triage/scripts/drift_scan.py"
TASTE = ROOT / "plugins/taste-lock/skills/taste-lock/scripts/check_taste.py"
AUDIT = ROOT / "plugins/agent-legible/skills/agent-legible/scripts/static_audit.py"


def run(*args: str, cwd: pathlib.Path | None = None, stdin: str | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, *args], cwd=cwd, input=stdin, capture_output=True, text=True, timeout=60
    )


def git(cwd: pathlib.Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.email=test@example.com", "-c", "user.name=test", *args],
        cwd=cwd, check=True, capture_output=True,
    )


class DriftTriageTests(unittest.TestCase):
    """drift_scan.py against a small product: compact tokens, a Badge primitive, one peer screen."""

    def setUp(self) -> None:
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.repo = self.tmp / "app"
        shutil.copytree(FIX / "drift-triage/system", self.repo)
        git(self.repo, "init", "-q", "-b", "main")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def scan(self, *extra: str) -> dict:
        res = run(str(DRIFT), "--root", ".", "--check", *extra, "--format", "json", cwd=self.repo)
        self.assertEqual(res.returncode, 0, res.stderr)
        return json.loads(res.stdout)

    def add(self, name: str, dest: str) -> None:
        target = self.repo / dest
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(FIX / "drift-triage" / name, target)

    def findings(self, data: dict) -> dict[str, dict]:
        return {f["raw"]: f for f in data["scan"]["tokenFindings"]}

    def test_reads_every_token_on_a_compact_line(self) -> None:
        data = self.scan("--paths", "src/pages/Orders.tsx")
        names = {t["name"] for t in data["inventory"]["tokens"]}
        self.assertEqual(names, {"--color-primary", "--color-ink", "--space-4", "--radius-md"})

    def test_inline_shorthands_carry_colours(self) -> None:
        self.add("new-screen.tsx", "src/pages/New.tsx")
        f = self.findings(self.scan("--paths", "src/pages/New.tsx"))
        self.assertEqual(f["background: #2564eb"]["nearestToken"]["token"], "--color-primary")
        self.assertEqual(f["borderTop: #1f2938"]["nearestToken"]["token"], "--color-ink")
        self.assertIn("boxShadow: rgba(37,99,235,.5)", f)
        self.assertEqual(f["padding: 17px"]["nearestToken"]["token"], "--space-4")

    def test_tailwind_palette_and_arbitrary_values(self) -> None:
        self.add("new-screen.tsx", "src/pages/New.tsx")
        f = self.findings(self.scan("--paths", "src/pages/New.tsx"))
        self.assertEqual(f["bg-blue-600"]["nearestToken"]["token"], "--color-primary")
        self.assertEqual(f["p-[17px]"]["nearestToken"]["token"], "--space-4")
        self.assertIn("text-gray-600", f)

    def test_tokens_and_ignore_comments_stay_quiet(self) -> None:
        self.add("new-screen.tsx", "src/pages/New.tsx")
        raws = set(self.findings(self.scan("--paths", "src/pages/New.tsx")))
        self.assertFalse(any("var(--" in r for r in raws), raws)
        self.assertNotIn("color: #ff0000", raws)  # drift-triage-ignore
        self.assertNotIn("color: #00ff00", raws)  # drift-guard-ignore, the pre-rename spelling

    def test_one_line_css_rules(self) -> None:
        self.add("one-line.css", "src/promo.css")
        raws = set(self.findings(self.scan("--paths", "src/promo.css")))
        self.assertIn("color: #ff0000", raws)
        self.assertIn("padding: 17px", raws)
        self.assertEqual(len(raws), 2, raws)

    def test_duplicate_of_existing_primitive(self) -> None:
        self.add("new-screen.tsx", "src/pages/New.tsx")
        hints = self.scan("--paths", "src/pages/New.tsx")["scan"]["duplicationHints"]
        pill = [h for h in hints if "StatusPill" in h["signal"]]
        self.assertTrue(pill, hints)
        self.assertEqual(pill[0]["existingMatches"][0]["path"], "src/components/ui/Badge.tsx")

    def test_diff_mode_checks_only_changes_and_never_cites_itself(self) -> None:
        git(self.repo, "checkout", "-qb", "feature")
        self.add("new-screen.tsx", "src/pages/New.tsx")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "new screen")
        data = self.scan("--diff", "main...HEAD")
        self.assertEqual(data["scan"]["checkedFiles"], ["src/pages/New.tsx"])
        self.assertNotIn("src/pages/New.tsx", data["inventory"]["peerScreens"])
        self.assertIn("src/pages/Orders.tsx", data["inventory"]["peerScreens"])

    def test_clear_error_outside_a_git_repo(self) -> None:
        plain = self.tmp / "plain"
        plain.mkdir()
        res = run(str(DRIFT), "--root", ".", "--check", "--diff", "main...HEAD", cwd=plain)
        self.assertEqual(res.returncode, 2)
        self.assertIn("drift_scan: error:", res.stderr)


class TasteLockTests(unittest.TestCase):
    """check_taste.py with the documented example rule: gradients and glows are killed."""

    def setUp(self) -> None:
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.project = self.tmp / "project"
        shutil.copytree(FIX / "taste-lock/project", self.project)

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def scan(self) -> tuple[int, list[dict]]:
        res = run(str(TASTE), "--project", str(self.project), "--files", "src", "--json")
        return res.returncode, json.loads(res.stdout)["findings"]

    def test_example_rules_validate(self) -> None:
        res = run(str(TASTE), "--project", str(self.project), "--validate")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)

    def test_direct_and_disguised_forms(self) -> None:
        code, found = self.scan()
        self.assertEqual(code, 2)
        by_line: dict[int, set[str]] = {}
        for f in found:
            by_line.setdefault(f["line"], set()).add(f["match"])
        # Line 1 holds two killed forms; both must be reported in one run.
        self.assertTrue(any("bg-gradient-to-r" in m for m in by_line.get(1, ())), by_line)
        self.assertTrue(any("bg-clip-text" in m for m in by_line.get(1, ())), by_line)
        self.assertIn(2, by_line, "arbitrary blur-[120px] glow orb was missed")
        self.assertIn(3, by_line, "zero-offset shadow glow halo was missed")
        self.assertNotIn(4, by_line, "the locked flat surface was flagged")

    def test_hook_mode_blocks_and_explains(self) -> None:
        payload = json.dumps({"tool_input": {"file_path": str(self.project / "src/Hero.tsx")}, "cwd": str(self.project)})
        res = run(str(TASTE), "--hook", stdin=payload)
        self.assertEqual(res.returncode, 2)
        self.assertIn("Use instead", res.stderr)

    def test_hook_is_silent_without_taste_lock(self) -> None:
        shutil.rmtree(self.project / ".taste-lock")
        payload = json.dumps({"tool_input": {"file_path": str(self.project / "src/Hero.tsx")}, "cwd": str(self.project)})
        res = run(str(TASTE), "--hook", stdin=payload)
        self.assertEqual(res.returncode, 0, res.stderr)


class AgentLegibleStaticTests(unittest.TestCase):
    """static_audit.py: one of each blocker in broken.html, none in fixed.html."""

    def audit(self, name: str) -> dict:
        res = run(str(AUDIT), "--input", str(FIX / "agent-legible" / name), "--format", "json")
        self.assertEqual(res.returncode, 0, res.stderr)
        return json.loads(res.stdout)

    def test_every_blocker_is_found(self) -> None:
        cats = {f["category"] for f in self.audit("broken.html")["findings"]}
        expected = {
            "DIV_SOUP_CONTROL", "NAMELESS_CONTROL", "UNLABELED_INPUT", "FAKE_NAVIGATION",
            "UNCONTAINED_DIALOG", "NAMELESS_DIALOG", "DISABLED_WITHOUT_REASON",
        }
        self.assertEqual(expected - cats, set())

    def test_fixed_markup_is_clean(self) -> None:
        report = self.audit("fixed.html")
        self.assertEqual(report["findings"], [], report["findings"])
        self.assertIn('dialog "Remove item?"', report["tree_text"])


class WritingRuleTests(unittest.TestCase):
    """CONTRIBUTING.md: no em dashes in skill text, docs or code."""

    def test_no_em_dashes(self) -> None:
        offenders = []
        for path in sorted((ROOT / "plugins").rglob("*")) + [ROOT / "README.md", ROOT / "CONTRIBUTING.md"]:
            if not path.is_file() or path.suffix not in {".md", ".py", ".mjs", ".json", ".html"}:
                continue
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                # A dash shown as a literal value in backticks (`\u2014`) is data, not prose.
                if "\u2014" in line.replace("`\u2014`", ""):
                    offenders.append(f"{path.relative_to(ROOT)}:{n}")
        self.assertEqual(offenders, [], "em dashes found; use a comma, colon or full stop")


if __name__ == "__main__":
    unittest.main()
