#!/usr/bin/env python3
"""Master offline builder and clean evidence packager for WaterLedger."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import sys
import zipfile

from waterledger_data import build_water_sites_and_changes
from waterledger_html import write_waterledger_html

DELIVERABLE_FILES = [
    "water_sites.csv",
    "changes.csv",
    "sources.csv",
    "README.md",
    "README.zh-CN.md",
    "WaterLedger.html",
    "waterledger_data.py",
    "waterledger_html.py",
    "build_waterledger.py",
    "test_waterledger.py",
]


def build_all(base_dir: Path) -> dict[str, object]:
    summary = build_water_sites_and_changes(base_dir)
    html_path = write_waterledger_html(base_dir, summary)

    sha_lines = []
    for name in DELIVERABLE_FILES:
        p = base_dir / name
        if not p.is_file():
            raise FileNotFoundError(f"Missing required deliverable: {name}")
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        sha_lines.append(f"{digest}  {name}")

    sha_path = base_dir / "SHA256SUMS.txt"
    sha_path.write_text("\n".join(sha_lines) + "\n", encoding="utf-8")

    archive_members = DELIVERABLE_FILES + ["SHA256SUMS.txt"]
    zip_path = base_dir / "WaterLedger-evidence.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name in archive_members:
            zf.write(base_dir / name, arcname=name)

    # Privacy & cleanliness self-audit (exclude PDFs, private local paths, and task logs)
    forbidden = [
        "/" + "Users/",
        "/" + "home/",
        "C:" + "\\",
        "." + "gemini-task",
    ]
    env_user = os.environ.get("USER", "").strip()
    if len(env_user) >= 3:
        forbidden.append("/" + env_user + "/")

    with zipfile.ZipFile(zip_path, "r") as zf:
        names = zf.namelist()
        assert names == archive_members, f"Unexpected zip contents: {names}"
        for arcname in names:
            assert "/" not in arcname and "\\" not in arcname
            assert not arcname.lower().endswith(".pdf")
            txt = zf.read(arcname).decode("utf-8")
            for marker in forbidden:
                assert marker not in txt, f"Forbidden marker {marker!r} found in {arcname}"

    return {
        "status": "PASS",
        "html_bytes": html_path.stat().st_size,
        "zip_name": zip_path.name,
        "zip_bytes": zip_path.stat().st_size,
        "zip_files": len(archive_members),
        "concentration_2024_2025": summary["concentration_2024_2025"],
    }


def main() -> int:
    res = build_all(Path(__file__).resolve().parent)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
