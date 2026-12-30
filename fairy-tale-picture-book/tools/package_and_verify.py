#!/usr/bin/env python3
"""Verify fairy-tale-picture-book skill integrity and build a clean WorkBuddy marketplace ZIP."""

from __future__ import annotations

import py_compile
import re
import sys
import zipfile
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DIST_DIR = SKILL_DIR / "dist"

EXPECTED_FILES = {
    "SKILL.md",
    "assets/picture_book_template.html",
    "references/consistency_rules.md",
    "references/qa_checklist.md",
    "references/story_prompts.md",
    "scripts/build_book.py",
    "scripts/build_pdf.py",
    "scripts/compile_prompts.py",
}


def main() -> int:
    errors: list[str] = []

    def ok(msg: str) -> None:
        print(f"[PASS] {msg}")

    def fail(msg: str) -> None:
        print(f"[FAIL] {msg}")
        errors.append(msg)

    # 1. Required 8 core files exist
    missing = sorted(f for f in EXPECTED_FILES if not (SKILL_DIR / f).is_file())
    if missing:
        fail(f"Missing required core files: {missing}")
        return 1
    ok(f"All {len(EXPECTED_FILES)} core marketplace files present: {sorted(EXPECTED_FILES)}")

    # 2. Encoding, BOM, LF, non-truncated
    encoding_err = False
    for rel in sorted(EXPECTED_FILES):
        raw = (SKILL_DIR / rel).read_bytes()
        if b"\r\n" in raw:
            fail(f"CRLF (\\r\\n) detected in {rel}; must be Unix LF (\\n)")
            encoding_err = True
        if raw.startswith(b"\xef\xbb\xbf"):
            fail(f"UTF-8 BOM detected in {rel}; must be UTF-8 without BOM")
            encoding_err = True
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            fail(f"Invalid UTF-8 in {rel}: {exc}")
            encoding_err = True
            continue
        if len(text.strip()) < 200:
            fail(f"File {rel} appears truncated or too short ({len(text)} chars)")
            encoding_err = True
    if not encoding_err:
        ok("All core files are valid UTF-8 (no BOM), non-truncated, and strictly Unix LF")

    # 3. SKILL.md frontmatter check
    skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    fm_match = re.match(r"^---\n(.*?)\n---\n", skill_md, re.DOTALL)
    skill_version = "2.7.0"
    if not fm_match:
        fail("SKILL.md missing valid YAML frontmatter delimited by ---")
    else:
        fm = fm_match.group(1)
        ver_match = re.search(r"^version:\s*([^\s]+)\s*$", fm, re.MULTILINE)
        if ver_match:
            skill_version = ver_match.group(1).strip('"\'')
        else:
            fail("Frontmatter missing version field")

        required_keys = [
            "name: fairy-tale-picture-book",
            f"version: {skill_version}",
            'author: "Steven的能量场"',
            "display_name:",
            "display_name_en:",
            "description:",
            "description_zh:",
            "description_en:",
            "examples_zh:",
            "examples_en:",
        ]
        fm_err = False
        for rk in required_keys:
            if rk not in fm:
                fail(f"Frontmatter missing expected entry: {rk}")
                fm_err = True
        if "agent_created" in fm:
            fail("Frontmatter still contains internal draft flag 'agent_created'")
            fm_err = True

        for ex_key in ("examples_zh", "examples_en"):
            sec = re.search(rf"^{ex_key}:\s*\n((?:\s+-\s+.*\n?)*)", fm, re.MULTILINE)
            items = re.findall(r"^\s+-\s+", sec.group(1), re.MULTILINE) if sec else []
            if not (1 <= len(items) <= 3):
                fail(f"Frontmatter '{ex_key}' must have 1-3 items (WorkBuddy limit <= 3), found {len(items)}")
                fm_err = True

        if not fm_err:
            ok(f'SKILL.md frontmatter verified (author="Steven的能量场", v{skill_version}, examples <= 3, no agent_created)')

    # 4. Cross-file reference check
    refs_in_skill = set(re.findall(r"@((?:references|assets)/[A-Za-z0-9_./-]+)", skill_md))
    ref_err = False
    for ref in sorted(refs_in_skill):
        if ref not in EXPECTED_FILES:
            fail(f"Broken reference in SKILL.md: @{ref} does not exist in EXPECTED_FILES")
            ref_err = True
    if refs_in_skill and not ref_err:
        ok(f"All referenced sub-files in SKILL.md resolve cleanly: {sorted(refs_in_skill)}")

    # 5. Python syntax check on scripts
    py_err = False
    for rel in sorted(f for f in EXPECTED_FILES if f.endswith(".py")):
        try:
            py_compile.compile(str(SKILL_DIR / rel), doraise=True)
        except py_compile.PyCompileError as exc:
            fail(f"Syntax error in {rel}: {exc}")
            py_err = True
    if not py_err:
        ok("All Python scripts compile cleanly")

    # 6. Build deterministic clean ZIP (excludes docs/, README*.md, tools/, dist/, LICENSE, __pycache__)
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    for old_zip in DIST_DIR.glob("fairy-tale-picture-book*.zip"):
        old_zip.unlink()

    zip_path = DIST_DIR / f"fairy-tale-picture-book-v{skill_version}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in sorted(EXPECTED_FILES):
            zf.write(SKILL_DIR / rel, arcname=f"fairy-tale-picture-book/{rel}")

    with zipfile.ZipFile(zip_path, "r") as zf:
        zfiles = {zi.filename for zi in zf.infolist() if not zi.is_dir()}
        expected_zfiles = {f"fairy-tale-picture-book/{f}" for f in EXPECTED_FILES}
        if zfiles == expected_zfiles:
            ok(f"ZIP archive dist/{zip_path.name} contains exact {len(EXPECTED_FILES)} clean files under 'fairy-tale-picture-book/'")
        else:
            fail(f"ZIP archive mismatch. Expected {sorted(expected_zfiles)}, got {sorted(zfiles)}")

    if errors:
        print(f"\nVerification FAILED with {len(errors)} error(s).")
        return 1

    print(f"\nALL CHECKS PASSED (v{skill_version} READY FOR WORKBUDDY MARKETPLACE)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
