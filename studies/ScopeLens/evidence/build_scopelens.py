#!/usr/bin/env python3
"""Master offline builder and clean evidence packager for ScopeLens.

Reads only the 6 local files inside dispatch/scopelens, generates annual.csv, windows.csv,
revisions.csv, sources.csv, ScopeLens.html, SHA256SUMS.txt, and ScopeLens-evidence.zip.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import sys
import zipfile

from scopelens_data import generate_all_tables
from scopelens_html import generate_html_file

ORIGINAL_SIX_FILES = [
    "scopecompare.csv",
    "scopecompare_sources.csv",
    "scopecompare_README.md",
    "scopepeers.csv",
    "scopepeers_sources.csv",
    "scopepeers_README.md",
]

GENERATED_DELIVERABLES = [
    "annual.csv",
    "windows.csv",
    "revisions.csv",
    "sources.csv",
    "ScopeLens.html",
    "README.md",
    "README.zh-CN.md",
    "scopelens_data.py",
    "scopelens_html.py",
    "build_scopelens.py",
    "test_scopelens.py",
]


def build_bundle(base_dir: Path) -> dict[str, object]:
    tables = generate_all_tables(base_dir)
    html_path = generate_html_file(base_dir, tables)

    all_tracked = ORIGINAL_SIX_FILES + GENERATED_DELIVERABLES
    checksum_lines = []
    for name in all_tracked:
        p = base_dir / name
        if not p.is_file():
            raise FileNotFoundError(f"Missing required file before packaging: {name}")
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        checksum_lines.append(f"{digest}  {name}")

    sha_path = base_dir / "SHA256SUMS.txt"
    sha_path.write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")

    archive_files = all_tracked + ["SHA256SUMS.txt"]
    zip_path = base_dir / "ScopeLens-evidence.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name in archive_files:
            zf.write(base_dir / name, arcname=name)

    # Strict self-audit of ScopeLens-evidence.zip
    forbidden_markers = [
        "/" + "Users/",
        "/" + "home/",
        "C:" + "\\",
        "." + "gemini-task",
    ]
    env_user = os.environ.get("USER", "").strip()
    if len(env_user) >= 3:
        forbidden_markers.append("/" + env_user + "/")

    with zipfile.ZipFile(zip_path, "r") as zf:
        names = zf.namelist()
        assert names == archive_files, f"Archive contents mismatch: {names}"
        for arcname in names:
            assert "/" not in arcname and "\\" not in arcname, f"Non-flat archive path: {arcname}"
            assert not arcname.lower().endswith(".pdf"), f"Restricted PDF leaked: {arcname}"
            text = zf.read(arcname).decode("utf-8")
            for marker in forbidden_markers:
                assert marker not in text, f"Forbidden private path/session marker {marker!r} in {arcname}"

    return {
        "status": "PASS",
        "annual_rows": len(tables["annual"]),
        "windows_rows": len(tables["windows"]),
        "revisions_rows": len(tables["revisions"]),
        "sources_rows": len(tables["sources"]),
        "html_bytes": html_path.stat().st_size,
        "zip_name": zip_path.name,
        "zip_bytes": zip_path.stat().st_size,
        "zip_file_count": len(archive_files),
    }


def main() -> int:
    base_dir = Path(__file__).resolve().parent
    summary = build_bundle(base_dir)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
