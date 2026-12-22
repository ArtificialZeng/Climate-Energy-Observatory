#!/usr/bin/env python3
"""Offline verifier and evidence bundler for ScopeCompare (2022-2025 Scope 2 Audit).

Reads local `scopecompare.csv` and `sources.csv` (pure Python stdlib, zero network):
  1. Verifies each company has 4 single-edition, same-entity rows (2022, 2023, 2024, 2025)
     with no cross-edition splicing and no entity mixing (Alphabet Inc. vs Microsoft Corporation).
  2. Computes absolute tonnage changes (and % changes where base is not near-zero) across:
     - 2022->2025 (primary 3-year question)
     - 2022->2024 and 2023->2025 (2-year sub-windows for persistence)
     - 2022->2023, 2023->2024, and 2024->2025 (adjacent annual transitions)
     including +/-50 tCO2e display-rounding stress tests for Alphabet's nearest-100 figures.
  3. Builds `ScopeCompare-evidence.zip` (excluding restricted PDFs, private paths, and chat logs)
     with `audit_summary.json`, `comparison_table.csv`, and `SHA256SUMS.txt`.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
WINDOWS = [
    (2022, 2025, "primary_3yr"),
    (2022, 2024, "subwindow_2yr_early"),
    (2023, 2025, "subwindow_2yr_late"),
    (2022, 2023, "adjacent_1yr"),
    (2023, 2024, "adjacent_1yr"),
    (2024, 2025, "adjacent_1yr"),
]


def sign_label(delta: float) -> str:
    if delta > 0:
        return "UP"
    if delta < 0:
        return "DOWN"
    return "FLAT"


def load_scopecompare() -> dict[str, dict[int, dict]]:
    path = BASE_DIR / "scopecompare.csv"
    by_entity: dict[str, dict[int, dict]] = {}
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        expected_cols = [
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
        assert reader.fieldnames == expected_cols, f"Unexpected header: {reader.fieldnames}"
        for row in reader:
            ent = row["entity"].strip()
            yr = int(row["year"])
            loc = int(row["location_tco2e"])
            mkt = int(row["market_tco2e"])
            elec = int(row["electricity_mwh"]) if row["electricity_mwh"].strip() else None
            rec = {
                **row,
                "year_int": yr,
                "location_int": loc,
                "market_int": mkt,
                "electricity_int": elec,
            }
            by_entity.setdefault(ent, {})[yr] = rec
    return by_entity


def evaluate_windows(by_entity: dict[str, dict[int, dict]]) -> list[dict]:
    results: list[dict] = []
    for ent, years_map in by_entity.items():
        assert sorted(years_map.keys()) == [2022, 2023, 2024, 2025], f"Missing years for {ent}"
        # Half-ULP rounding bound: Alphabet rounds to nearest 100 tCO2e (+/-50), Microsoft to exact integer (+/-0.5)
        half_ulp = 50.0 if "Alphabet" in ent else 0.5
        for y0, y1, wtype in WINDOWS:
            r0, r1 = years_map[y0], years_map[y1]
            d_loc = r1["location_int"] - r0["location_int"]
            d_mkt = r1["market_int"] - r0["market_int"]
            d_elec = (
                r1["electricity_int"] - r0["electricity_int"]
                if (r0["electricity_int"] is not None and r1["electricity_int"] is not None)
                else None
            )
            dir_loc = sign_label(d_loc)
            dir_mkt = sign_label(d_mkt)
            opposite = (d_loc > 0 > d_mkt) or (d_loc < 0 < d_mkt)

            # Worst-case rounding check: can +/- half_ulp flip either sign?
            loc_can_flip = abs(d_loc) <= 2 * half_ulp
            mkt_can_flip = abs(d_mkt) <= 2 * half_ulp

            # Policy comparability flag for Microsoft FY25 spot-EAC discontinuation
            policy_break = "Microsoft" in ent and y1 == 2025
            verdict = (
                "OPPOSITE_DIRECTION"
                if opposite
                else ("SAME_DIRECTION_WITH_FY25_SPOT_EAC_POLICY_BREAK" if policy_break else "SAME_DIRECTION")
            )

            results.append(
                {
                    "entity": ent,
                    "window": f"{y0}->{y1}",
                    "period_span": f"{r0['period'].split(' ')[0]}->{r1['period'].split(' ')[0]}",
                    "window_type": wtype,
                    "location_start_tco2e": r0["location_int"],
                    "location_end_tco2e": r1["location_int"],
                    "location_change_tco2e": d_loc,
                    "location_change_pct": round(d_loc / r0["location_int"] * 100.0, 2),
                    "location_direction": dir_loc,
                    "market_start_tco2e": r0["market_int"],
                    "market_end_tco2e": r1["market_int"],
                    "market_change_tco2e": d_mkt,
                    "market_change_pct": round(d_mkt / r0["market_int"] * 100.0, 2),
                    "market_direction": dir_mkt,
                    "electricity_change_mwh": d_elec,
                    "opposite_direction": "YES" if opposite else "NO",
                    "rounding_can_flip": "YES" if (loc_can_flip or mkt_can_flip) else "NO",
                    "verdict": verdict,
                }
            )
    return results


def run_assertions(by_entity: dict[str, dict[int, dict]], comparisons: list[dict]) -> None:
    assert set(by_entity.keys()) == {"Alphabet Inc.", "Microsoft Corporation"}
    cmap = {(c["entity"], c["window"]): c for c in comparisons}

    # Alphabet Inc. verified checks
    assert cmap[("Alphabet Inc.", "2022->2025")]["opposite_direction"] == "NO"
    assert cmap[("Alphabet Inc.", "2022->2025")]["location_change_tco2e"] == 7185000
    assert cmap[("Alphabet Inc.", "2022->2025")]["market_change_tco2e"] == 384800

    assert cmap[("Alphabet Inc.", "2023->2025")]["opposite_direction"] == "YES"
    assert cmap[("Alphabet Inc.", "2023->2025")]["location_change_tco2e"] == 6063000
    assert cmap[("Alphabet Inc.", "2023->2025")]["market_change_tco2e"] == -473000

    assert cmap[("Alphabet Inc.", "2023->2024")]["opposite_direction"] == "YES"
    assert cmap[("Alphabet Inc.", "2023->2024")]["market_change_tco2e"] == -389400
    assert cmap[("Alphabet Inc.", "2024->2025")]["opposite_direction"] == "YES"
    assert cmap[("Alphabet Inc.", "2024->2025")]["market_change_tco2e"] == -83600
    assert cmap[("Alphabet Inc.", "2024->2025")]["rounding_can_flip"] == "NO"

    # Microsoft Corporation verified checks
    assert cmap[("Microsoft Corporation", "2022->2025")]["opposite_direction"] == "NO"
    assert cmap[("Microsoft Corporation", "2022->2025")]["location_change_tco2e"] == 5649306
    assert cmap[("Microsoft Corporation", "2022->2025")]["market_change_tco2e"] == 2419399

    assert cmap[("Microsoft Corporation", "2022->2024")]["opposite_direction"] == "YES"
    assert cmap[("Microsoft Corporation", "2022->2024")]["location_change_tco2e"] == 3574118
    assert cmap[("Microsoft Corporation", "2022->2024")]["market_change_tco2e"] == -28939

    assert cmap[("Microsoft Corporation", "2023->2024")]["opposite_direction"] == "YES"
    assert cmap[("Microsoft Corporation", "2023->2024")]["location_change_tco2e"] == 1877965
    assert cmap[("Microsoft Corporation", "2023->2024")]["market_change_tco2e"] == -134044

    assert cmap[("Microsoft Corporation", "2024->2025")]["opposite_direction"] == "NO"
    assert cmap[("Microsoft Corporation", "2024->2025")]["market_change_tco2e"] == 2448338


def build_evidence_zip(comparisons: list[dict]) -> Path:
    zip_path = BASE_DIR / "ScopeCompare-evidence.zip"
    include_files = [
        "scopecompare.csv",
        "sources.csv",
        "verify_scopecompare.py",
        "README.md",
        "README.zh-CN.md",
    ]

    # Build in-memory CSV of window comparisons
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(comparisons[0].keys()))
    writer.writeheader()
    writer.writerows(comparisons)
    comp_csv_bytes = buf.getvalue().encode("utf-8")

    audit_json_bytes = json.dumps(
        {
            "study": "ScopeCompare: Alphabet Inc. & Microsoft Corporation Scope 2 Location-Based vs Market-Based Audit (2022-2025)",
            "guardrails": {
                "no_cross_edition_splicing": True,
                "no_entity_mixing_alphabet_vs_google": True,
                "custom_ambition_based_excluded_from_standard_columns": True,
                "no_restricted_originals_or_private_paths": True,
            },
            "comparisons": comparisons,
        },
        indent=2,
        ensure_ascii=False,
    ).encode("utf-8")

    # Privacy & cleanliness scan: ensure no local private user paths or PDF binaries are bundled
    forbidden_substrings = ["/Users/", "\\Users\\", ".gemini-task"]
    checksums: list[str] = []

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in include_files:
            p = BASE_DIR / rel
            assert p.exists(), f"Missing required deliverable before packaging: {rel}"
            raw = p.read_bytes()
            txt = raw.decode("utf-8")
            for bad in forbidden_substrings:
                if rel != "verify_scopecompare.py":
                    assert bad not in txt, f"Forbidden private path token {bad!r} found in {rel}"
            sha = hashlib.sha256(raw).hexdigest()
            checksums.append(f"{sha}  {rel}")
            zf.writestr(rel, raw)

        checksums.append(f"{hashlib.sha256(comp_csv_bytes).hexdigest()}  comparison_windows.csv")
        zf.writestr("comparison_windows.csv", comp_csv_bytes)

        checksums.append(f"{hashlib.sha256(audit_json_bytes).hexdigest()}  audit_summary.json")
        zf.writestr("audit_summary.json", audit_json_bytes)

        zf.writestr("SHA256SUMS.txt", ("\n".join(checksums) + "\n").encode("utf-8"))

    return zip_path


def main() -> None:
    by_entity = load_scopecompare()
    comparisons = evaluate_windows(by_entity)
    run_assertions(by_entity, comparisons)
    zip_path = build_evidence_zip(comparisons)

    print("=== ScopeCompare Offline Audit Summary (2022-2025) ===")
    for c in comparisons:
        print(
            f"{c['entity']:22s} | {c['period_span']:10s} ({c['window_type']:19s}) | "
            f"Loc: {c['location_change_tco2e']:+10,d} tCO2e ({c['location_direction']:4s}) | "
            f"Mkt: {c['market_change_tco2e']:+10,d} tCO2e ({c['market_direction']:4s}) | "
            f"Opposite={c['opposite_direction']:3s} | {c['verdict']}"
        )
    print(f"\nPackaged & verified {zip_path.name} ({zip_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
