#!/usr/bin/env python3
"""Build deterministic, cross-platform skill zip archives into dist/."""

from __future__ import annotations

import argparse
import io
import pathlib
import posixpath
import re
import stat
import sys
import zipfile

FIXED_TIME = (2026, 11, 29, 0, 0, 0)
CREDIT_LINE = "Skill by Shreeraj Narwade, shreerajnarwade.com"
MAX_DESCRIPTION_CHARS = 200
IGNORED_NAMES = {".DS_Store", "Thumbs.db", "__pycache__"}


def find_skill_dirs(repo_root: pathlib.Path) -> list[pathlib.Path]:
    skills = []
    for skill_md in sorted((repo_root / "plugins").glob("*/skills/*/SKILL.md")):
        skills.append(skill_md.parent)
    return skills


def validate_skill_dir(skill_dir: pathlib.Path) -> None:
    skill_name = skill_dir.name
    skill_md = skill_dir / "SKILL.md"
    text = skill_md.read_bytes().decode("utf-8-sig").replace("\r\n", "\n")

    parts = re.split(r"^---\n", text, maxsplit=2, flags=re.MULTILINE)
    if len(parts) != 3:
        raise ValueError(f"{skill_md}: missing YAML frontmatter delimiters")

    frontmatter = parts[1]
    m_name = re.search(r"^name:\s*(.+)$", frontmatter, re.MULTILINE)
    if not m_name or m_name.group(1).strip().strip('"\'') != skill_name:
        raise ValueError(f"{skill_md}: frontmatter name must match folder '{skill_name}'")

    m_desc = re.search(r"^description:\s*(.+)$", frontmatter, re.MULTILINE)
    if not m_desc:
        raise ValueError(f"{skill_md}: frontmatter is missing a description")
    description = m_desc.group(1).strip()
    if len(description) >= 2 and description[0] == description[-1] and description[0] in "\"'":
        description = description[1:-1]
    if len(description) > MAX_DESCRIPTION_CHARS:
        raise ValueError(
            f"{skill_md}: description is {len(description)} characters; "
            f"Claude.ai uploads allow at most {MAX_DESCRIPTION_CHARS}"
        )

    if "CC-BY-NC-4.0" not in frontmatter:
        raise ValueError(f"{skill_md}: frontmatter must declare CC-BY-NC-4.0 license")

    if CREDIT_LINE not in text:
        raise ValueError(f"{skill_md}: missing required credit line '{CREDIT_LINE}'")

    for req_file in ("LICENSE", "NOTICE"):
        if not (skill_dir / req_file).is_file():
            raise ValueError(f"{skill_dir}: missing required {req_file}")

    notice_text = (skill_dir / "NOTICE").read_text(encoding="utf-8")
    if CREDIT_LINE not in notice_text:
        raise ValueError(f"{skill_dir / 'NOTICE'}: missing required credit line")


# Text files get LF line endings in the zip, whatever the checkout used (Windows autocrlf).
TEXT_SUFFIXES = {
    ".md", ".txt", ".json", ".yml", ".yaml", ".py", ".sh",
    ".js", ".mjs", ".cjs", ".ts", ".html", ".css", ".svg",
}


def zip_contents(raw: bytes) -> list[tuple]:
    """What a zip holds, independent of how zlib compressed it.

    Compressed bytes differ between zlib builds (Windows vs Linux, Python
    versions), so --check compares names, metadata and file data instead.
    """
    with zipfile.ZipFile(io.BytesIO(raw), "r") as zf:
        return [
            (i.filename, i.date_time, i.external_attr, i.compress_type, zf.read(i.filename))
            for i in zf.infolist()
        ]


def build_zip_bytes(skill_dir: pathlib.Path) -> bytes:
    skill_name = skill_dir.name
    buf = io.BytesIO()

    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        # Sort by the POSIX path string: Windows sorts Path objects case-insensitively,
        # which would put SKILL.md after scripts/ and change the zip between machines.
        dirs = [skill_dir] + sorted(
            (p for p in skill_dir.rglob("*")
             if p.is_dir() and not any(part in IGNORED_NAMES for part in p.parts)),
            key=lambda p: p.relative_to(skill_dir).as_posix(),
        )
        for d in dirs:
            rel = skill_name if d == skill_dir else f"{skill_name}/{d.relative_to(skill_dir).as_posix()}"
            zi = zipfile.ZipInfo(rel + "/", date_time=FIXED_TIME)
            zi.create_system = 3
            zi.compress_type = zipfile.ZIP_STORED
            zi.external_attr = (stat.S_IFDIR | 0o755) << 16
            zf.writestr(zi, b"")

        files = sorted(
            (p for p in skill_dir.rglob("*")
             if p.is_file() and not any(part in IGNORED_NAMES for part in p.parts)),
            key=lambda p: p.relative_to(skill_dir).as_posix(),
        )
        for f in files:
            rel = f"{skill_name}/{f.relative_to(skill_dir).as_posix()}"
            data = f.read_bytes()
            if f.suffix.lower() in TEXT_SUFFIXES or f.name in {"LICENSE", "NOTICE"}:
                data = data.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")
            zi = zipfile.ZipInfo(rel, date_time=FIXED_TIME)
            zi.create_system = 3
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = (stat.S_IFREG | 0o644) << 16
            zf.writestr(zi, data)

    return buf.getvalue()


def verify_zip_bytes(raw: bytes, skill_name: str) -> None:
    with zipfile.ZipFile(io.BytesIO(raw), "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            raise ValueError(f"{skill_name}.zip corrupt entry: {bad}")
        names = set(zf.namelist())
        for req in (f"{skill_name}/SKILL.md", f"{skill_name}/LICENSE", f"{skill_name}/NOTICE"):
            if req not in names:
                raise ValueError(f"{skill_name}.zip missing {req}")
        for name in sorted(names):
            if name.endswith(".md"):
                txt = zf.read(name).decode("utf-8")
                if "\r" in txt:
                    raise ValueError(f"{skill_name}.zip has CR line endings in {name}")
                base = posixpath.dirname(name)
                for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", txt):
                    if link.startswith(("http://", "https://", "mailto:", "#")):
                        continue
                    path_part = link.split("#", 1)[0]  # links to a heading point at the file
                    target = posixpath.normpath(posixpath.join(base, path_part))
                    if target not in names:
                        raise ValueError(f"{skill_name}.zip broken link in {name}: {link} -> {target}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify zips without rewriting dist/")
    args = parser.parse_args()

    repo_root = pathlib.Path(__file__).resolve().parent.parent
    dist_dir = repo_root / "dist"
    skill_dirs = find_skill_dirs(repo_root)
    if not skill_dirs:
        print("No skills found under plugins/*/skills/*/", file=sys.stderr)
        return 1

    if not args.check:
        dist_dir.mkdir(parents=True, exist_ok=True)

    for skill_dir in skill_dirs:
        validate_skill_dir(skill_dir)
        zip_bytes = build_zip_bytes(skill_dir)
        verify_zip_bytes(zip_bytes, skill_dir.name)
        out_path = dist_dir / f"{skill_dir.name}.zip"

        if args.check:
            if not out_path.is_file():
                print(f"Missing {out_path}; run python scripts/build-zips.py", file=sys.stderr)
                return 1
            if zip_contents(out_path.read_bytes()) != zip_contents(zip_bytes):
                print(f"Stale {out_path}; run python scripts/build-zips.py", file=sys.stderr)
                return 1
            print(f"OK {out_path.relative_to(repo_root)} ({len(zip_bytes)} bytes)")
        else:
            out_path.write_bytes(zip_bytes)
            print(f"Built {out_path.relative_to(repo_root)} ({len(zip_bytes)} bytes)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
