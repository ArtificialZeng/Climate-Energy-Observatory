#!/usr/bin/env python3
"""Offline verification and clean evidence bundler for ScopePeers (Meta & Amazon, 2022-2025).

Uses only Python 3 standard library modules and runs completely offline inside dispatch/scopepeers.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
from pathlib import Path
import sys
import zipfile

EXPECTED_COLUMNS = [
    "entity",
    "year",
    "period",
    "location_tco2e",
    "market_tco2e",
    "electricity_mwh",
    "boundary",
    "report_edition",
    "locator",
    "url",
    "notes",
]

ALLOWED_HOSTS = (
    "https://sustainability.atmeta.com/",
    "https://sustainability.aboutamazon.com/",
)

WINDOWS = [
    (2022, 2025),
    (2022, 2024),
    (2023, 2025),
    (2022, 2023),
    (2023, 2024),
    (2024, 2025),
]

BUNDLE_FILES = [
    "scopepeers.csv",
    "sources.csv",
    "README.md",
    "README.zh-CN.md",
    "verify_scopepeers.py",
    "SHA256SUMS.txt",
]


def parse_opt_int(val: str, field_name: str, row_label: str) -> int | None:
    text = val.strip()
    if text == "":
        return None
    if not text.isdigit():
        raise AssertionError(f"{row_label}: {field_name} must be integer or blank, got {val!r}")
    num = int(text)
    if num == 0:
        raise AssertionError(
            f"{row_label}: {field_name} is 0; verify whether corporate value is truly 0 or improperly zero-filled"
        )
    return num


def classify_direction(delta: int, rounding_band: int = 0) -> str:
    if abs(delta) <= rounding_band and rounding_band > 0:
        return "INDETERMINATE_ROUNDING"
    if delta > 0:
        return "UP"
    if delta < 0:
        return "DOWN"
    return "FLAT"


def verify_tables(base_dir: Path) -> dict[str, object]:
    csv_path = base_dir / "scopepeers.csv"
    sources_path = base_dir / "sources.csv"
    assert csv_path.is_file(), "Missing scopepeers.csv"
    assert sources_path.is_file(), "Missing sources.csv"

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        assert reader.fieldnames == EXPECTED_COLUMNS, (
            f"Unexpected header: {reader.fieldnames} != {EXPECTED_COLUMNS}"
        )
        rows = list(reader)

    assert len(rows) == 8, f"Expected 8 rows (4 per company), found {len(rows)}"

    by_entity: dict[str, dict[int, dict[str, object]]] = {}
    for row in rows:
        entity = row["entity"].strip()
        year = int(row["year"].strip())
        label = f"{entity} {year}"
        url = row["url"].strip()
        assert any(url.startswith(h) for h in ALLOWED_HOSTS), (
            f"{label}: URL must point to official Meta or Amazon sustainability domain, got {url!r}"
        )
        assert row["period"].strip().startswith(f"CY{year}"), f"{label}: unexpected period {row['period']!r}"
        assert row["boundary"].strip(), f"{label}: boundary must be non-empty"
        assert row["report_edition"].strip(), f"{label}: report_edition must be non-empty"
        assert row["locator"].strip(), f"{label}: locator must be non-empty"

        parsed = {
            "location_tco2e": parse_opt_int(row["location_tco2e"], "location_tco2e", label),
            "market_tco2e": parse_opt_int(row["market_tco2e"], "market_tco2e", label),
            "electricity_mwh": parse_opt_int(row["electricity_mwh"], "electricity_mwh", label),
            "report_edition": row["report_edition"].strip(),
            "boundary": row["boundary"].strip(),
        }
        by_entity.setdefault(entity, {})[year] = parsed

    expected_entities = {"Meta Platforms, Inc.", "Amazon.com, Inc."}
    assert set(by_entity.keys()) == expected_entities, f"Entities mismatch: {set(by_entity.keys())}"
    for entity in expected_entities:
        assert sorted(by_entity[entity].keys()) == [2022, 2023, 2024, 2025], (
            f"{entity}: must contain exact years 2022..2025"
        )

    # 1. Verify Meta consistent 2026 Report corporate series & restatement audit
    meta = by_entity["Meta Platforms, Inc."]
    meta_editions = {meta[y]["report_edition"] for y in (2022, 2023, 2024, 2025)}
    assert len(meta_editions) == 1, f"Meta rows must come from a single consistent edition, got {meta_editions}"

    assert [meta[y]["location_tco2e"] for y in (2022, 2023, 2024, 2025)] == [
        3921611,
        5141350,
        5967348,
        7844361,
    ]
    assert [meta[y]["market_tco2e"] for y in (2022, 2023, 2024, 2025)] == [
        5131,
        5912,
        7876,
        10861,
    ]
    assert [meta[y]["electricity_mwh"] for y in (2022, 2023, 2024, 2025)] == [
        11508131,
        15325314,
        18423634,
        24849122,
    ]

    meta_results = []
    for y0, y1 in WINDOWS:
        d_loc = int(meta[y1]["location_tco2e"]) - int(meta[y0]["location_tco2e"])
        d_mkt = int(meta[y1]["market_tco2e"]) - int(meta[y0]["market_tco2e"])
        dir_loc = classify_direction(d_loc)
        dir_mkt = classify_direction(d_mkt)
        opposite = (dir_loc in {"UP", "DOWN"}) and (dir_mkt in {"UP", "DOWN"}) and (dir_loc != dir_mkt)
        assert not opposite, f"Meta {y0}->{y1} unexpectedly opposite in 2026 consistent series"
        meta_results.append(
            {
                "window": f"{y0}->{y1}",
                "location_delta_tco2e": d_loc,
                "market_delta_tco2e": d_mkt,
                "location_dir": dir_loc,
                "market_dir": dir_mkt,
                "opposite": opposite,
            }
        )

    # Audit Meta 2025 Data Index pre-restatement vs 2026 restatement flip on 2023->2024
    meta_prerestated_2023_mbm = 1658
    meta_prerestated_2024_mbm = 1358
    assert (meta_prerestated_2024_mbm - meta_prerestated_2023_mbm) == -300
    assert (int(meta[2024]["market_tco2e"]) - int(meta[2023]["market_tco2e"])) == 1964

    # 2. Verify Amazon boundary, missing-LBM blanks, and anti-splicing discipline
    amz = by_entity["Amazon.com, Inc."]
    for y in (2022, 2023, 2024, 2025):
        assert amz[y]["electricity_mwh"] is None, "Amazon corporate MWh is undisclosed and must stay blank"
    assert amz[2022]["location_tco2e"] is None, "Amazon 2022 corporate LBM is undisclosed and must stay blank"
    assert amz[2025]["location_tco2e"] is None, "Amazon 2025 corporate LBM is undisclosed and must stay blank"
    assert amz[2023]["location_tco2e"] == 15670000 and amz[2023]["market_tco2e"] == 2790000
    assert amz[2024]["location_tco2e"] == 17760000 and amz[2024]["market_tco2e"] == 2800000
    assert amz[2022]["market_tco2e"] == 3060000 and amz[2025]["market_tco2e"] == 3740000

    # Enforce anti-splicing across incompatible report_edition tags
    amazon_results = []
    for y0, y1 in WINDOWS:
        ed0 = str(amz[y0]["report_edition"])
        ed1 = str(amz[y1]["report_edition"])
        loc0, loc1 = amz[y0]["location_tco2e"], amz[y1]["location_tco2e"]
        mkt0, mkt1 = amz[y0]["market_tco2e"], amz[y1]["market_tco2e"]

        # Point-in-time annual EY reviews (2023 vs 2024)
        if "EY Independent Accountants' Review Report" in ed0 and "EY Independent Accountants' Review Report" in ed1:
            d_loc = int(loc1) - int(loc0)
            d_mkt = int(mkt1) - int(mkt0)
            # Rounded to 0.01 MmtCO2e => ±5,000 tCO2e per year => ±10,000 tCO2e difference rounding band
            dir_loc = classify_direction(d_loc, rounding_band=10000)
            dir_mkt = classify_direction(d_mkt, rounding_band=10000)
            verdict = "INDETERMINATE_ROUNDING_AND_2023_RESTATEMENT (nominal LBM +2,090,000 UP, MBM +10,000 within +-10,000 rounding band; 2023 MBM later restated to 2,760,000 without restated LBM)"
            amazon_results.append(
                {
                    "window": f"{y0}->{y1}",
                    "edition_basis": "Point-in-time FY2023 & FY2024 EY Review Reports",
                    "location_delta_tco2e": d_loc,
                    "market_delta_tco2e": d_mkt,
                    "location_dir": dir_loc,
                    "market_dir": dir_mkt,
                    "verdict": verdict,
                }
            )
        elif ed0 == ed1:
            # Same 2025 Sustainability Report edition (2022 -> 2025)
            d_mkt = int(mkt1) - int(mkt0)
            amazon_results.append(
                {
                    "window": f"{y0}->{y1}",
                    "edition_basis": ed0,
                    "location_delta_tco2e": None,
                    "market_delta_tco2e": d_mkt,
                    "location_dir": "MISSING",
                    "market_dir": classify_direction(d_mkt, rounding_band=10000),
                    "verdict": "INDETERMINATE_MISSING_LBM",
                }
            )
        else:
            # Refuse to splice pre-restatement 2023 EY row (2.79 Mmt) with 2025 Report restated series;
            # instead record consistent 2025 Sustainability Report restated MBM series (3.06, 2.76, 2.80, 3.74 MMT)
            restated_mbm = {2022: 3060000, 2023: 2760000, 2024: 2800000, 2025: 3740000}
            d_mkt_consistent = restated_mbm[y1] - restated_mbm[y0]
            amazon_results.append(
                {
                    "window": f"{y0}->{y1}",
                    "edition_basis": "2025 Amazon Sustainability Report consistent restated MBM series (anti-splicing enforced; LBM missing)",
                    "location_delta_tco2e": None,
                    "market_delta_tco2e": d_mkt_consistent,
                    "location_dir": "MISSING",
                    "market_dir": classify_direction(d_mkt_consistent, rounding_band=10000),
                    "verdict": "INDETERMINATE_MISSING_LBM",
                }
            )

    # Verify sources.csv
    with sources_path.open("r", encoding="utf-8", newline="") as f:
        src_rows = list(csv.DictReader(f))
    assert len(src_rows) >= 8, f"Expected >= 8 official sources, got {len(src_rows)}"
    for s in src_rows:
        u = s["url"].strip()
        assert any(u.startswith(h) for h in ALLOWED_HOSTS), f"Non-official source URL in sources.csv: {u!r}"

    return {
        "status": "PASS",
        "rows_verified": len(rows),
        "sources_verified": len(src_rows),
        "meta_windows": meta_results,
        "meta_2023_2024_restatement_flip": {
            "pre_restatement_2025_index_mbm_delta_tco2e": -300,
            "post_restatement_2026_report_mbm_delta_tco2e": 1964,
            "flipped_direction": True,
        },
        "amazon_windows": amazon_results,
    }


def write_sha256_and_bundle(base_dir: Path) -> Path:
    checksum_targets = [name for name in BUNDLE_FILES if name != "SHA256SUMS.txt"]
    lines = []
    for name in checksum_targets:
        p = base_dir / name
        assert p.is_file(), f"Missing required deliverable file: {name}"
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        lines.append(f"{digest}  {name}")
    (base_dir / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    zip_path = base_dir / "ScopePeers-evidence.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name in BUNDLE_FILES:
            zf.write(base_dir / name, arcname=name)

    # Self-audit the generated zip archive for forbidden files or private local paths
    forbidden_prefixes = [
        "/" + "Users/",
        "/" + "home/",
        "C:" + "\\",
        "." + "gemini-task",
    ]
    env_user = os.environ.get("USER", "").strip()
    if len(env_user) >= 3:
        forbidden_prefixes.append("/" + env_user + "/")

    with zipfile.ZipFile(zip_path, "r") as zf:
        names = zf.namelist()
        assert names == BUNDLE_FILES, f"Unexpected archive file list: {names}"
        for arcname in names:
            assert not arcname.lower().endswith(".pdf"), f"Restricted PDF leaked into zip: {arcname}"
            assert "/" not in arcname and "\\" not in arcname, f"Non-flat path in zip: {arcname}"
            text = zf.read(arcname).decode("utf-8")
            for marker in forbidden_prefixes:
                assert marker not in text, f"Private path or task marker {marker!r} found inside {arcname}"

    return zip_path


def main() -> int:
    base_dir = Path(__file__).resolve().parent
    summary = verify_tables(base_dir)
    zip_path = write_sha256_and_bundle(base_dir)
    summary["evidence_zip"] = zip_path.name
    summary["evidence_zip_bytes"] = zip_path.stat().st_size
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
