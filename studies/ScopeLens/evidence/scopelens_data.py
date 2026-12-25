#!/usr/bin/env python3
"""Data pipeline for ScopeLens: parses the 6 local files in dispatch/scopelens offline
and produces annual.csv, windows.csv, revisions.csv, sources.csv, and structured payload.
"""

from __future__ import annotations

import csv
from pathlib import Path
import re

ANNUAL_COLUMNS = [
    "series_id",
    "is_primary_series",
    "entity",
    "short_name",
    "year",
    "period_label",
    "calendar_type",
    "period_start",
    "period_end",
    "location_tco2e",
    "location_mmt",
    "market_tco2e",
    "market_mmt",
    "electricity_mwh",
    "original_unit",
    "rounding_step_tco2e",
    "scope2_energy_coverage",
    "missing_reason",
    "edition_and_policy_note",
    "boundary",
    "report_edition",
    "locator",
    "url",
    "source_ids",
]

WINDOWS_COLUMNS = [
    "series_id",
    "is_primary_series",
    "entity",
    "short_name",
    "calendar_type",
    "start_year",
    "end_year",
    "window_label",
    "window_class",
    "is_full_window",
    "market_start_tco2e",
    "market_end_tco2e",
    "market_delta_tco2e",
    "market_delta_mmt",
    "market_pct_change",
    "market_low_base_flag",
    "market_direction",
    "location_start_tco2e",
    "location_end_tco2e",
    "location_delta_tco2e",
    "location_delta_mmt",
    "location_pct_change",
    "location_direction",
    "directions_opposite",
    "alignment_status",
    "rounding_band_tco2e",
    "rounding_impact",
    "missing_reason",
    "method_or_edition_caveat",
    "report_edition",
]

REVISIONS_COLUMNS = [
    "case_id",
    "change_category",
    "entity",
    "window_label",
    "comparison_subject",
    "baseline_view_label",
    "baseline_start_tco2e",
    "baseline_end_tco2e",
    "baseline_delta_tco2e",
    "baseline_direction",
    "alternate_view_label",
    "alternate_start_tco2e",
    "alternate_end_tco2e",
    "alternate_delta_tco2e",
    "alternate_direction",
    "flipped_direction",
    "headline_impact_en",
    "headline_impact_zh",
    "evidence_locator",
    "source_ids",
]

SOURCES_COLUMNS = [
    "unified_source_id",
    "local_origin_file",
    "original_source_id",
    "entity",
    "title_or_edition",
    "edition_date",
    "covered_periods",
    "locator",
    "url",
    "notes",
]

WINDOW_PAIRS = [
    (2022, 2025, "full_window_4yr_span", True),
    (2022, 2024, "sub_window_2yr_span", False),
    (2023, 2025, "sub_window_2yr_span", False),
    (2022, 2023, "adjacent_1yr_step", False),
    (2023, 2024, "adjacent_1yr_step", False),
    (2024, 2025, "adjacent_1yr_step", False),
]


def _fmt_mmt(val_tco2e: int | None, decimals: int = 6) -> str:
    if val_tco2e is None:
        return ""
    mmt = val_tco2e / 1_000_000.0
    return f"{mmt:.{decimals}f}"


def _parse_int_or_none(raw: str) -> int | None:
    txt = raw.strip()
    if txt == "":
        return None
    return int(txt)


def _extract_period_bounds(period_str: str) -> tuple[str, str, str, str]:
    # e.g. "CY2022 (2022-01-01 to 2022-12-31)" or "FY22 (2021-07-01 to 2022-06-30)"
    m = re.match(r"^([A-Z0-9]+)\s*\((\d{4}-\d{2}-\d{2})\s+to\s+(\d{4}-\d{2}-\d{2})\)$", period_str.strip())
    if not m:
        raise ValueError(f"Unrecognized period format: {period_str!r}")
    code, start_d, end_d = m.group(1), m.group(2), m.group(3)
    cal_type = "FY_JUL_JUN" if code.startswith("FY") else "CY_JAN_DEC"
    return code, cal_type, start_d, end_d


def load_local_inputs(base_dir: Path) -> dict[str, list[dict[str, str]]]:
    required = [
        "scopecompare.csv",
        "scopecompare_sources.csv",
        "scopecompare_README.md",
        "scopepeers.csv",
        "scopepeers_sources.csv",
        "scopepeers_README.md",
    ]
    for name in required:
        p = base_dir / name
        if not p.is_file():
            raise FileNotFoundError(f"Missing required local input file: {name}")

    def read_csv(name: str) -> list[dict[str, str]]:
        with (base_dir / name).open("r", encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    return {
        "scopecompare": read_csv("scopecompare.csv"),
        "scopecompare_sources": read_csv("scopecompare_sources.csv"),
        "scopepeers": read_csv("scopepeers.csv"),
        "scopepeers_sources": read_csv("scopepeers_sources.csv"),
    }


def build_sources_table(inputs: dict[str, list[dict[str, str]]]) -> list[dict[str, str]]:
    unified: list[dict[str, str]] = []
    for row in inputs["scopecompare_sources"]:
        oid = row["source_id"].strip()
        unified.append(
            {
                "unified_source_id": oid,
                "local_origin_file": "scopecompare_sources.csv",
                "original_source_id": oid,
                "entity": row["entity"].strip(),
                "title_or_edition": row["report_edition"].strip(),
                "edition_date": row["published_date"].strip(),
                "covered_periods": row["period_covered"].strip(),
                "locator": row["locator"].strip(),
                "url": row["url"].strip(),
                "notes": f"Units: {row['original_units'].strip()} | {row['boundary_and_methodology'].strip()}",
            }
        )
    for row in inputs["scopepeers_sources"]:
        oid = row["source_id"].strip()
        uid = f"SRC-P-{oid}"
        unified.append(
            {
                "unified_source_id": uid,
                "local_origin_file": "scopepeers_sources.csv",
                "original_source_id": oid,
                "entity": row["entity"].strip(),
                "title_or_edition": row["title"].strip(),
                "edition_date": row["edition_date"].strip(),
                "covered_periods": row["covered_periods"].strip(),
                "locator": row["key_locators"].strip(),
                "url": row["url"].strip(),
                "notes": f"Boundary: {row['scope_boundary'].strip()} | {row['verification_notes'].strip()}",
            }
        )
    return unified


def build_annual_table(inputs: dict[str, list[dict[str, str]]]) -> list[dict[str, str]]:
    annual: list[dict[str, str]] = []

    # 1. Alphabet & Microsoft from scopecompare.csv (all primary single-edition series)
    for row in inputs["scopecompare"]:
        entity = row["entity"].strip()
        year = int(row["year"].strip())
        code, cal_type, p_start, p_end = _extract_period_bounds(row["period"])
        loc = _parse_int_or_none(row["location_tco2e"])
        mkt = _parse_int_or_none(row["market_tco2e"])
        elec = _parse_int_or_none(row["electricity_mwh"])

        if entity == "Alphabet Inc.":
            series_id = "ALPHABET_2026_ENV_REPORT"
            short_name = "Alphabet"
            orig_unit = "tCO2e (nearest 100); MWh (nearest 100)"
            round_step = "100"
            cov = "GHG Protocol Scope 2 operational-control indirect energy emissions (lessee colocation overhead reclassified to Scope 3 Cat 8 in 2026 edition)"
            sids = "SRC-G1;SRC-G2" if year == 2025 else "SRC-G1"
            pol = "Consistent 2026 Environmental Report series (2022-2025 restated for colocation overhead boundary)."
        elif entity == "Microsoft Corporation":
            series_id = "MICROSOFT_2026_FACT_SHEET"
            short_name = "Microsoft"
            orig_unit = "mtCO2e (exact integer, 1 mtCO2e = 1 tCO2e); MWh (exact integer)"
            round_step = "1"
            cov = "GHG Protocol Scope 2 purchased electricity, chilled water, and steam (Scope 2 is broader than electricity alone)"
            sids = "SRC-M1;SRC-M2;SRC-M3" if year in (2022, 2023) else ("SRC-M1;SRC-M2" if year == 2024 else "SRC-M1")
            if year == 2025:
                pol = (
                    "FY25 certificate rule change: discontinued short-term unbundled spot EACs from existing projects "
                    "(Feb 2025, starting FY25) without recalculating FY22-FY24, and applied EU AIB 2024 residual mix factors."
                )
            else:
                pol = "Zero historical restatement across 2024/2025/2026 Data Fact Sheets; FY22-FY24 market-based Scope 2 included short-term unbundled spot EACs."
        else:
            raise ValueError(f"Unexpected entity in scopecompare.csv: {entity}")

        annual.append(
            {
                "series_id": series_id,
                "is_primary_series": "true",
                "entity": entity,
                "short_name": short_name,
                "year": str(year),
                "period_label": code,
                "calendar_type": cal_type,
                "period_start": p_start,
                "period_end": p_end,
                "location_tco2e": "" if loc is None else str(loc),
                "location_mmt": _fmt_mmt(loc, 4),
                "market_tco2e": "" if mkt is None else str(mkt),
                "market_mmt": _fmt_mmt(mkt, 4),
                "electricity_mwh": "" if elec is None else str(elec),
                "original_unit": orig_unit,
                "rounding_step_tco2e": round_step,
                "scope2_energy_coverage": cov,
                "missing_reason": "",
                "edition_and_policy_note": pol,
                "boundary": row["boundary"].strip(),
                "report_edition": row["report_edition"].strip(),
                "locator": row["locator"].strip(),
                "url": row["url"].strip(),
                "source_ids": sids,
            }
        )

    # 2. Meta & Amazon from scopepeers.csv + verified historical edition rows from scopepeers_sources.csv
    amz_peers_by_year: dict[int, dict[str, str]] = {}
    meta_peers_by_year: dict[int, dict[str, str]] = {}
    for row in inputs["scopepeers"]:
        entity = row["entity"].strip()
        year = int(row["year"].strip())
        if entity == "Meta Platforms, Inc.":
            meta_peers_by_year[year] = row
        elif entity == "Amazon.com, Inc.":
            amz_peers_by_year[year] = row

    # Meta primary consistent series (2026 Meta Sustainability Report, 2022-2025)
    for year in (2022, 2023, 2024, 2025):
        row = meta_peers_by_year[year]
        code, cal_type, p_start, p_end = _extract_period_bounds(row["period"])
        loc = _parse_int_or_none(row["location_tco2e"])
        mkt = _parse_int_or_none(row["market_tco2e"])
        elec = _parse_int_or_none(row["electricity_mwh"])
        if year == 2022:
            pol = "2026 Report restated 2022 corporate MBM from 273 to 5,131 tCO2e (+4,858 offices MBM correction); low residual MBM base."
        elif year == 2023:
            pol = "2026 error-correction restatement raised 2023 corporate MBM from 1,658 to 5,912 tCO2e (+4,254 tCO2e; EY FY2025 Review Note 43)."
        elif year == 2024:
            pol = "2026 error-correction restatement raised 2024 corporate MBM from 1,358 to 7,876 tCO2e (+6,518 tCO2e), flipping 2023->2024 MBM from -300 DOWN to +1,964 UP."
        else:
            pol = "EY-reviewed FY2025 inventory; Scope 2 LBM and MBM are identical under GHGP-Aligned and Meta Management's Criteria."

        annual.append(
            {
                "series_id": "META_2026_SUST_REPORT",
                "is_primary_series": "true",
                "entity": "Meta Platforms, Inc.",
                "short_name": "Meta",
                "year": str(year),
                "period_label": code,
                "calendar_type": cal_type,
                "period_start": p_start,
                "period_end": p_end,
                "location_tco2e": "" if loc is None else str(loc),
                "location_mmt": _fmt_mmt(loc, 6),
                "market_tco2e": "" if mkt is None else str(mkt),
                "market_mmt": _fmt_mmt(mkt, 6),
                "electricity_mwh": "" if elec is None else str(elec),
                "original_unit": "metric tonnes CO2e (exact integer); MWh (exact integer)",
                "rounding_step_tco2e": "1",
                "scope2_energy_coverage": "GHG Protocol Scope 2 operational-control Global Facilities corporate-wide (Data centers + Offices; standalone DC sub-item excluded)",
                "missing_reason": "",
                "edition_and_policy_note": pol,
                "boundary": row["boundary"].strip(),
                "report_edition": row["report_edition"].strip(),
                "locator": row["locator"].strip(),
                "url": row["url"].strip(),
                "source_ids": "SRC-P-M1;SRC-P-M2",
            }
        )

    # Extract Amazon 2025 Accessible Tables consistent restated MBM series from scopepeers_sources.csv (A1)
    a1_rows = [r for r in inputs["scopepeers_sources"] if r["source_id"].strip() == "A1"]
    assert len(a1_rows) == 1, "Expected source A1 in scopepeers_sources.csv"
    a1 = a1_rows[0]
    # Verify verbatim 2022=3.06, 2023=2.76, 2024=2.80, 2025=3.74 in A1 locator
    assert "2022=3.06, 2023=2.76, 2024=2.80, 2025=3.74" in a1["key_locators"], (
        "Expected Amazon 2022-2025 restated MBM series in source A1"
    )
    amz_restated_mbm = {2022: 3060000, 2023: 2760000, 2024: 2800000, 2025: 3740000}

    for year in (2022, 2023, 2024, 2025):
        peer_row = amz_peers_by_year[year]
        code, cal_type, p_start, p_end = _extract_period_bounds(peer_row["period"])
        mkt = amz_restated_mbm[year]
        if year == 2022:
            miss = "Corporate 2022 location-based Scope 2 and corporate electricity MWh are not disclosed in inspected Amazon Sustainability Report / Accessible Tables / GRI index."
            pol = "Consistent 2025 Sustainability Report MBM series (3.06 MMT CO2e; Carbon Methodology p. 2 Note 1 defines Scope 2 line as GHG Protocol market-based)."
        elif year == 2023:
            miss = "Restated 2023 location-based Scope 2 and corporate electricity MWh are not disclosed in 2025 Report (pre-restatement FY2023 EY Review LBM 15.67 / MBM 2.79 MmtCO2e recorded separately in AMZN_EY_ASSURANCE without splicing)."
            pol = "2025 Sustainability Report restates 2023 Scope 2 MBM from 2.79 MmtCO2e (FY2023 EY Review) to 2.76 MMT CO2e (2,760,000 tCO2e)."
        elif year == 2024:
            miss = "2025 Report Accessible Tables omits LBM column and corporate electricity MWh (FY2024 EY Review LBM 17.76 / MBM 2.80 MmtCO2e recorded in AMZN_EY_ASSURANCE)."
            pol = "2024 Scope 2 MBM is 2.80 MMT CO2e (2,800,000 tCO2e), identical across FY2024 EY Review Report and 2025 Sustainability Report."
        else:
            miss = "Corporate 2025 location-based Scope 2 (standalone 2025 EY review schedule), corporate electricity MWh, and standalone global AWS Scope 2 are not publicly disclosed in inspected official materials."
            pol = "2025 Scope 2 MBM rose to 3.74 MMT CO2e (3,740,000 tCO2e, +34% YoY vs 2.80 MMT in 2024)."

        annual.append(
            {
                "series_id": "AMAZON_2025_SUST_REPORT",
                "is_primary_series": "true",
                "entity": "Amazon.com, Inc.",
                "short_name": "Amazon",
                "year": str(year),
                "period_label": code,
                "calendar_type": cal_type,
                "period_start": p_start,
                "period_end": p_end,
                "location_tco2e": "",
                "location_mmt": "",
                "market_tco2e": str(mkt),
                "market_mmt": _fmt_mmt(mkt, 2),
                "electricity_mwh": "",
                "original_unit": "MMT CO2e (2 decimal places, 0.01 MMT = 10,000 tCO2e)",
                "rounding_step_tco2e": "10000",
                "scope2_energy_coverage": "GHG Protocol Scope 2 market-based indirect emissions from purchased electricity across consolidated Amazon.com, Inc. (including global AWS)",
                "missing_reason": miss,
                "edition_and_policy_note": pol,
                "boundary": amz_peers_by_year[2022]["boundary"].strip(),
                "report_edition": "2025 Amazon Sustainability Report & Accessible Tables (published 2026-07)",
                "locator": "2025 Sustainability Report p. 46; Accessible Tables p. 5 & Footnote 2; Carbon Methodology pp. 2-3",
                "url": a1["url"].strip(),
                "source_ids": "SRC-P-A1;SRC-P-A2;SRC-P-A3;SRC-P-A6;SRC-P-A7",
            }
        )

    # 3. Historical / secondary official series (is_primary_series = false) for restatement & EY paired audit
    # 3a. Meta 2025 Environmental Data Index pre-restatement series (2022-2024, source M3)
    m3_rows = [r for r in inputs["scopepeers_sources"] if r["source_id"].strip() == "M3"]
    assert len(m3_rows) == 1, "Expected source M3 in scopepeers_sources.csv"
    m3 = m3_rows[0]
    assert "2022=273, 2023=1,658, 2024=1,358" in m3["verification_notes"], "Expected Meta pre-restatement MBM values in M3"
    meta_pre_mbm = {2022: 273, 2023: 1658, 2024: 1358}
    for year in (2022, 2023, 2024):
        base_row = meta_peers_by_year[year]
        code, cal_type, p_start, p_end = _extract_period_bounds(base_row["period"])
        loc = _parse_int_or_none(base_row["location_tco2e"])
        elec = _parse_int_or_none(base_row["electricity_mwh"])
        mkt = meta_pre_mbm[year]
        annual.append(
            {
                "series_id": "META_2025_ENV_DATA_INDEX_PRERESTATED",
                "is_primary_series": "false",
                "entity": "Meta Platforms, Inc.",
                "short_name": "Meta (2025 Index Pre-Restated)",
                "year": str(year),
                "period_label": code,
                "calendar_type": cal_type,
                "period_start": p_start,
                "period_end": p_end,
                "location_tco2e": "" if loc is None else str(loc),
                "location_mmt": _fmt_mmt(loc, 6),
                "market_tco2e": str(mkt),
                "market_mmt": _fmt_mmt(mkt, 6),
                "electricity_mwh": "" if elec is None else str(elec),
                "original_unit": "metric tonnes CO2e (exact integer); MWh (exact integer)",
                "rounding_step_tco2e": "1",
                "scope2_energy_coverage": "GHG Protocol Scope 2 Total facilities corporate-wide (prior to 2026 error-correction restatement)",
                "missing_reason": "",
                "edition_and_policy_note": "Pre-restatement Oct 2025 edition (subsequently corrected in 2026 Report & FY2025 EY Review Note 43).",
                "boundary": "Operational control: Meta Total facilities corporate-wide (data centers + offices)",
                "report_edition": "Meta 2025 Environmental Data Index (published 2025-10)",
                "locator": m3["key_locators"].strip(),
                "url": m3["url"].strip(),
                "source_ids": "SRC-P-M3",
            }
        )

    # 3b. Amazon FY2023 & FY2024 EY Independent Accountants' Review Reports (paired LBM + MBM)
    for year, sid in ((2023, "SRC-P-A5"), (2024, "SRC-P-A4")):
        row = amz_peers_by_year[year]
        code, cal_type, p_start, p_end = _extract_period_bounds(row["period"])
        loc = _parse_int_or_none(row["location_tco2e"])
        mkt = _parse_int_or_none(row["market_tco2e"])
        annual.append(
            {
                "series_id": "AMAZON_EY_REVIEW_POINT_IN_TIME",
                "is_primary_series": "false",
                "entity": "Amazon.com, Inc.",
                "short_name": "Amazon (EY Annual Review)",
                "year": str(year),
                "period_label": code,
                "calendar_type": cal_type,
                "period_start": p_start,
                "period_end": p_end,
                "location_tco2e": "" if loc is None else str(loc),
                "location_mmt": _fmt_mmt(loc, 2),
                "market_tco2e": "" if mkt is None else str(mkt),
                "market_mmt": _fmt_mmt(mkt, 2),
                "electricity_mwh": "",
                "original_unit": "MmtCO2e (2 decimal places, 0.01 MmtCO2e = 10,000 tCO2e)",
                "rounding_step_tco2e": "10000",
                "scope2_energy_coverage": "GHG Protocol Scope 2 purchased electricity LBM and MBM under global operational control",
                "missing_reason": "Corporate electricity MWh not reported in EY Scope 1 & 2 review schedule.",
                "edition_and_policy_note": (
                    "Point-in-time annual EY review (pre-restatement 2.79 MmtCO2e MBM in 2023, later restated to 2.76 MMT in 2025 Report without restated 2023 LBM)."
                    if year == 2023
                    else "Point-in-time annual EY review (2.80 MmtCO2e MBM matches 2025 Report; LBM 17.76 MmtCO2e)."
                ),
                "boundary": row["boundary"].strip(),
                "report_edition": row["report_edition"].strip(),
                "locator": row["locator"].strip(),
                "url": row["url"].strip(),
                "source_ids": sid,
            }
        )

    return annual


def _eval_window_row(
    series_rows: dict[int, dict[str, str]],
    y0: int,
    y1: int,
    w_class: str,
    is_full: bool,
) -> dict[str, str]:
    r0 = series_rows[y0]
    r1 = series_rows[y1]
    sid = r0["series_id"]
    is_prim = r0["is_primary_series"]
    entity = r0["entity"]
    short_name = r0["short_name"]
    cal_type = r0["calendar_type"]
    step = int(r0["rounding_step_tco2e"])
    # Sum of two independent half-step rounding bounds = 2 * (0.5 * step) = step
    rounding_band = step if step > 1 else 0

    m0 = _parse_int_or_none(r0["market_tco2e"])
    m1 = _parse_int_or_none(r1["market_tco2e"])
    l0 = _parse_int_or_none(r0["location_tco2e"])
    l1 = _parse_int_or_none(r1["location_tco2e"])

    w_label = f"{r0['period_label']}->{r1['period_label']}"

    def eval_leg(v0: int | None, v1: int | None) -> tuple[str, str, str, str]:
        if v0 is None or v1 is None:
            return "", "", "", "UNKNOWN_MISSING"
        delta = v1 - v0
        mmt_d = f"{delta / 1_000_000.0:+.6f}" if step < 10000 else f"{delta / 1_000_000.0:+.2f}"
        pct = f"{(delta / v0) * 100.0:+.2f}%" if v0 > 0 else ""
        if rounding_band > 0 and abs(delta) <= rounding_band:
            direction = "INDETERMINATE_ROUNDING"
        elif delta > 0:
            direction = "UP"
        elif delta < 0:
            direction = "DOWN"
        else:
            direction = "FLAT"
        return str(delta), mmt_d, pct, direction

    m_delta_s, m_mmt_s, m_pct_s, m_dir = eval_leg(m0, m1)
    l_delta_s, l_mmt_s, l_pct_s, l_dir = eval_leg(l0, l1)

    low_base = "false"
    if m0 is not None and m0 < 500_000:
        low_base = "true_extreme_under_15k" if m0 < 15_000 else "true_under_500k"

    if m_dir in {"UP", "DOWN"} and l_dir in {"UP", "DOWN"}:
        if m_dir != l_dir:
            opposite = "YES"
            align = f"OPPOSITE (LBM {l_dir} vs MBM {m_dir})"
        else:
            opposite = "NO"
            align = f"SAME_{m_dir}"
    else:
        opposite = "UNKNOWN"
        if l_dir == "UNKNOWN_MISSING":
            align = f"UNKNOWN_MISSING_LBM (MBM {m_dir})"
        elif m_dir == "INDETERMINATE_ROUNDING" or l_dir == "INDETERMINATE_ROUNDING":
            align = f"INDETERMINATE_ROUNDING (LBM {l_dir}, MBM {m_dir})"
        else:
            align = f"UNKNOWN ({l_dir} / {m_dir})"

    # Rounding impact note
    if rounding_band == 0:
        r_impact = "Exact integer tCO2e/mtCO2e reporting; zero rounding ambiguity."
    else:
        parts = []
        if m0 is not None and m1 is not None:
            md = abs(m1 - m0)
            if md <= rounding_band:
                parts.append(
                    f"CRITICAL: MBM |delta| ({md:,} tCO2e) <= ±{rounding_band:,} tCO2e rounding band; direction cannot be strictly resolved."
                )
            else:
                parts.append(f"MBM |delta| ({md:,} tCO2e) exceeds ±{rounding_band:,} tCO2e rounding band ({md / rounding_band:.1f}x band).")
        if l0 is not None and l1 is not None:
            ld = abs(l1 - l0)
            parts.append(f"LBM |delta| ({ld:,} tCO2e) exceeds ±{rounding_band:,} tCO2e rounding band ({ld / rounding_band:.1f}x band).")
        r_impact = " ".join(parts)

    # Missing reason
    miss_reasons = []
    if l0 is None:
        miss_reasons.append(f"{y0} LBM undisclosed in {sid}")
    if l1 is None:
        miss_reasons.append(f"{y1} LBM undisclosed in {sid}")
    miss_str = "; ".join(miss_reasons)

    # Method or edition caveat
    caveat = ""
    if entity == "Microsoft Corporation" and y1 == 2025:
        caveat = (
            "Fiscal year (Jul-Jun); FY25 discontinued short-term unbundled spot EACs (Feb 2025) without recalculating FY22-FY24 "
            "and adopted EU AIB 2024 residual mix, creating an un-restated certificate boundary shift in FY25 MBM."
        )
    elif entity == "Microsoft Corporation":
        caveat = "Fiscal year (Jul-Jun); Scope 2 includes purchased electricity, chilled water, and steam; FY22-FY24 MBM included short-term spot EACs."
    elif sid == "META_2026_SUST_REPORT" and (y0, y1) == (2023, 2024):
        caveat = "Post-restatement 2026 Report series: 2026 error correction flipped 2023->2024 corporate MBM from -300 tCO2e DOWN (in 2025 Data Index) to +1,964 tCO2e UP; tiny residual MBM base."
    elif sid == "META_2026_SUST_REPORT":
        caveat = "Post-restatement 2026 Report corporate Global Facilities series (standalone DC sub-item excluded); tiny residual MBM base (<11k tCO2e) — prioritize absolute tCO2e over % change."
    elif sid == "META_2025_ENV_DATA_INDEX_PRERESTATED":
        caveat = "Pre-restatement Oct 2025 Data Index series (subsequently corrected in 2026 Report & EY FY2025 Review Note 43)."
    elif sid == "AMAZON_2025_SUST_REPORT":
        caveat = "Consistent 2025 Report MBM series (restating 2023 MBM from 2.79 to 2.76 MMT); corporate LBM for 2022, restated 2023, and 2025 is not disclosed in report tables."
    elif sid == "AMAZON_EY_REVIEW_POINT_IN_TIME":
        caveat = "Point-in-time FY2023 vs FY2024 EY Review schedules; 2023 MBM (2.79 Mmt) is pre-restatement (later restated to 2.76 MMT without restated 2023 LBM) and +0.01 Mmt delta sits on ±0.01 Mmt rounding boundary."
    elif entity == "Alphabet Inc.":
        caveat = "Consistent 2026 Environmental Report series (CY Jan-Dec; colocation overhead reclassified to Scope 3 Cat 8 across 2022-2025)."

    return {
        "series_id": sid,
        "is_primary_series": is_prim,
        "entity": entity,
        "short_name": short_name,
        "calendar_type": cal_type,
        "start_year": str(y0),
        "end_year": str(y1),
        "window_label": w_label,
        "window_class": w_class,
        "is_full_window": "true" if is_full else "false",
        "market_start_tco2e": "" if m0 is None else str(m0),
        "market_end_tco2e": "" if m1 is None else str(m1),
        "market_delta_tco2e": m_delta_s,
        "market_delta_mmt": m_mmt_s,
        "market_pct_change": m_pct_s,
        "market_low_base_flag": low_base,
        "market_direction": m_dir,
        "location_start_tco2e": "" if l0 is None else str(l0),
        "location_end_tco2e": "" if l1 is None else str(l1),
        "location_delta_tco2e": l_delta_s,
        "location_delta_mmt": l_mmt_s,
        "location_pct_change": l_pct_s,
        "location_direction": l_dir,
        "directions_opposite": opposite,
        "alignment_status": align,
        "rounding_band_tco2e": str(rounding_band),
        "rounding_impact": r_impact,
        "missing_reason": miss_str,
        "method_or_edition_caveat": caveat,
        "report_edition": r1["report_edition"] if r0["report_edition"] == r1["report_edition"] else f"{r0['report_edition']} -> {r1['report_edition']}",
    }


def build_windows_table(annual: list[dict[str, str]]) -> list[dict[str, str]]:
    by_series: dict[str, dict[int, dict[str, str]]] = {}
    for row in annual:
        by_series.setdefault(row["series_id"], {})[int(row["year"])] = row

    windows: list[dict[str, str]] = []
    # 1. All 4 primary single-edition series x all 6 windows = 24 primary rows
    primary_order = [
        "ALPHABET_2026_ENV_REPORT",
        "MICROSOFT_2026_FACT_SHEET",
        "META_2026_SUST_REPORT",
        "AMAZON_2025_SUST_REPORT",
    ]
    for sid in primary_order:
        srows = by_series[sid]
        for y0, y1, w_class, is_full in WINDOW_PAIRS:
            windows.append(_eval_window_row(srows, y0, y1, w_class, is_full))

    # 2. Secondary diagnostic edition rows (never spliced with primary!)
    # Meta 2025 Data Index pre-restatement available for 2022, 2023, 2024 (3 windows)
    meta_pre = by_series["META_2025_ENV_DATA_INDEX_PRERESTATED"]
    for y0, y1, w_class, is_full in WINDOW_PAIRS:
        if y0 in meta_pre and y1 in meta_pre:
            windows.append(_eval_window_row(meta_pre, y0, y1, w_class, is_full))

    # Amazon EY point-in-time reviews available for 2023, 2024 (1 window: 2023->2024)
    amz_ey = by_series["AMAZON_EY_REVIEW_POINT_IN_TIME"]
    windows.append(_eval_window_row(amz_ey, 2023, 2024, "adjacent_1yr_step", False))

    return windows


def build_revisions_table() -> list[dict[str, str]]:
    return [
        {
            "case_id": "REV-1-EDITION-FLIP",
            "change_category": "3_same_window_restated_edition",
            "entity": "Meta Platforms, Inc.",
            "window_label": "CY2023->CY2024",
            "comparison_subject": "Corporate Scope 2 Market-Based (Total facilities / Total operational): Pre-restatement 2025 Data Index vs Post-restatement 2026 Report",
            "baseline_view_label": "Meta 2025 Environmental Data Index (2025-10, pre-restatement MBM)",
            "baseline_start_tco2e": "1658",
            "baseline_end_tco2e": "1358",
            "baseline_delta_tco2e": "-300",
            "baseline_direction": "DOWN",
            "alternate_view_label": "2026 Meta Sustainability Report & FY2025 EY Review Note 43 (error-correction restated MBM)",
            "alternate_start_tco2e": "5912",
            "alternate_end_tco2e": "7876",
            "alternate_delta_tco2e": "+1964",
            "alternate_direction": "UP",
            "flipped_direction": "YES",
            "headline_impact_en": (
                "Error-correction restatement (+4,254 tCO2e in 2023; +6,518 tCO2e in 2024 for previously excluded/misclassified sources) "
                "flips Meta's 2023->2024 corporate market-based trajectory from -300 tCO2e DOWN (opposite to LBM +825,998 UP) to +1,964 tCO2e UP (aligned with LBM)."
            ),
            "headline_impact_zh": (
                "2026 年差错更正重述（补入既往遗漏及误分类排放源：2023 年 MBM +4,254、2024 年 +6,518 tCO2e）直接将 Meta 2023->2024 全公司市场法方向"
                "由 -300 tCO2e 下降（与所在地法反向）翻转为 +1,964 tCO2e 上升（与所在地法同向）。"
            ),
            "evidence_locator": "Meta 2025 Data Index p. 4 vs 2026 Meta Sustainability Report pp. 71-72 & FY2025 EY Review pp. 7, 22, 24 Note 43",
            "source_ids": "SRC-P-M1;SRC-P-M2;SRC-P-M3",
        },
        {
            "case_id": "REV-2-WINDOW-SHIFT-GOOG",
            "change_category": "1_shift_time_window",
            "entity": "Alphabet Inc.",
            "window_label": "CY2022->CY2025 vs CY2023->CY2025",
            "comparison_subject": "Corporate Scope 2 Market-Based within same Google 2026 Environmental Report edition",
            "baseline_view_label": "Full 4-year window CY2022->CY2025 (Market-Based, 2026 Report)",
            "baseline_start_tco2e": "2430200",
            "baseline_end_tco2e": "2815000",
            "baseline_delta_tco2e": "+384800",
            "baseline_direction": "UP",
            "alternate_view_label": "Recent 2-year window CY2023->CY2025 (Market-Based, 2026 Report)",
            "alternate_start_tco2e": "3288000",
            "alternate_end_tco2e": "2815000",
            "alternate_delta_tco2e": "-473000",
            "alternate_direction": "DOWN",
            "flipped_direction": "YES",
            "headline_impact_en": (
                "Moving the start year by one year (from 2022 to 2023) flips Alphabet's market-based Scope 2 headline from +15.83% (+384,800 tCO2e) UP "
                "to -14.39% (-473,000 tCO2e) DOWN across two consecutive annual declines (2023->2024 -389,400; 2024->2025 -83,600), refuting any 'continuous rise' claim."
            ),
            "headline_impact_zh": (
                "仅将起点从 2022 移至 2023 年，Alphabet 同版市场法范围二标题就从上升 +384,800 tCO2e（+15.83%）翻转为连续两年下降、累计 -473,000 tCO2e（-14.39%），"
                "直接证伪“四家市场法持续上升”的说法。"
            ),
            "evidence_locator": "Google 2026 Environmental Report Appendix Environmental data pp. 82-95",
            "source_ids": "SRC-G1;SRC-G2",
        },
        {
            "case_id": "REV-3-WINDOW-SHIFT-AMZN",
            "change_category": "1_shift_time_window",
            "entity": "Amazon.com, Inc.",
            "window_label": "CY2022->CY2024 vs CY2022->CY2025",
            "comparison_subject": "Corporate Scope 2 Market-Based within same 2025 Amazon Sustainability Report Accessible Tables edition",
            "baseline_view_label": "2-year window CY2022->CY2024 (Market-Based, 2025 Report Accessible Tables)",
            "baseline_start_tco2e": "3060000",
            "baseline_end_tco2e": "2800000",
            "baseline_delta_tco2e": "-260000",
            "baseline_direction": "DOWN",
            "alternate_view_label": "Full window CY2022->CY2025 (Market-Based, 2025 Report Accessible Tables)",
            "alternate_start_tco2e": "3060000",
            "alternate_end_tco2e": "3740000",
            "alternate_delta_tco2e": "+680000",
            "alternate_direction": "UP",
            "flipped_direction": "YES",
            "headline_impact_en": (
                "Through 2024, Amazon's corporate market-based Scope 2 was net DOWN -260,000 tCO2e (-8.50%) from 2022; adding 2025 (+940,000 tCO2e YoY) "
                "flips the cumulative 2022->2025 trajectory to +680,000 tCO2e (+22.22%) UP."
            ),
            "headline_impact_zh": (
                "截至 2024 年 Amazon 同版市场法范围二较 2022 年净下降 260,000 tCO2e（-8.50%）；纳入 2025 年（同比 +940,000 tCO2e）后，"
                "2022->2025 首尾翻转为净上升 +680,000 tCO2e（+22.22%）。"
            ),
            "evidence_locator": "2025 Amazon Sustainability Report p. 46; Accessible Tables p. 5",
            "source_ids": "SRC-P-A1;SRC-P-A2",
        },
        {
            "case_id": "REV-4-METHOD-SWITCH-GOOG",
            "change_category": "2_same_window_switch_method",
            "entity": "Alphabet Inc.",
            "window_label": "CY2023->CY2025",
            "comparison_subject": "Same CY2023->CY2025 period & 2026 Report edition: Location-Based vs Market-Based Scope 2",
            "baseline_view_label": "Location-Based Scope 2 (CY2023->CY2025, Google 2026 Report)",
            "baseline_start_tco2e": "9085700",
            "baseline_end_tco2e": "15148700",
            "baseline_delta_tco2e": "+6063000",
            "baseline_direction": "UP",
            "alternate_view_label": "Market-Based Scope 2 (CY2023->CY2025, Google 2026 Report)",
            "alternate_start_tco2e": "3288000",
            "alternate_end_tco2e": "2815000",
            "alternate_delta_tco2e": "-473000",
            "alternate_direction": "DOWN",
            "flipped_direction": "YES",
            "headline_impact_en": (
                "Strongest sustained dual-method divergence: over the exact same two-year period (2023->2025), Alphabet's location-based Scope 2 rose +6,063,000 tCO2e (+66.73%) "
                "while market-based Scope 2 fell -473,000 tCO2e (-14.39%), diverging in both 2023->2024 and 2024->2025."
            ),
            "headline_impact_zh": (
                "最强持续双口径反向实例：在同一 2023->2025 时段与同一 2026 报告版本下，Alphabet 所在地法上升 +6,063,000 tCO2e（+66.73%），"
                "市场法则连续两年下降、累计减少 -473,000 tCO2e（-14.39%）。"
            ),
            "evidence_locator": "Google 2026 Environmental Report pp. 82-95; EY FY2025 Review Report p. 3",
            "source_ids": "SRC-G1;SRC-G2",
        },
        {
            "case_id": "REV-5-METHOD-SWITCH-MSFT",
            "change_category": "2_same_window_switch_method",
            "entity": "Microsoft Corporation",
            "window_label": "FY22->FY24 (and FY23->FY24)",
            "comparison_subject": "Same FY22->FY24 period & 2026 Fact Sheet edition: Location-Based vs Market-Based Scope 2",
            "baseline_view_label": "Location-Based Scope 2 (FY22->FY24, Microsoft 2026 Fact Sheet)",
            "baseline_start_tco2e": "6381250",
            "baseline_end_tco2e": "9955368",
            "baseline_delta_tco2e": "+3574118",
            "baseline_direction": "UP",
            "alternate_view_label": "Market-Based Scope 2 (FY22->FY24, Microsoft 2026 Fact Sheet)",
            "alternate_start_tco2e": "288029",
            "alternate_end_tco2e": "259090",
            "alternate_delta_tco2e": "-28939",
            "alternate_direction": "DOWN",
            "flipped_direction": "YES",
            "headline_impact_en": (
                "Before FY25's spot-EAC policy change, Microsoft's FY22->FY24 location-based Scope 2 rose +3,574,118 tCO2e (+56.01%) while market-based fell -28,939 tCO2e (-10.05%; "
                "FY23->FY24: +1,877,965 UP vs -134,044 tCO2e DOWN)."
            ),
            "headline_impact_zh": (
                "在 FY25 停用短期现货非捆绑证书前，Microsoft 在 FY22->FY24 所在地法上升 +3,574,118 tCO2e（+56.01%），市场法净下降 -28,939 tCO2e（-10.05%；"
                "其中 FY23->FY24 为 +1,877,965 上升 对 -134,044 tCO2e 下降）。"
            ),
            "evidence_locator": "2026 Microsoft Environmental Data Fact Sheet Section 1.1 Tables 1A, 2, 3 (pp. 3-5)",
            "source_ids": "SRC-M1;SRC-M2",
        },
        {
            "case_id": "REV-6-CERT-POLICY-MSFT",
            "change_category": "3b_unrestated_certificate_policy_change",
            "entity": "Microsoft Corporation",
            "window_label": "FY22->FY24 vs FY24->FY25",
            "comparison_subject": "Zero historical restatement of FY22-FY24 combined with FY25 discontinuation of short-term spot EACs & EU AIB 2024 residual mix adoption",
            "baseline_view_label": "FY22->FY24 Market-Based (spot EACs included, zero restatement across 2024/2025/2026 Fact Sheets)",
            "baseline_start_tco2e": "288029",
            "baseline_end_tco2e": "259090",
            "baseline_delta_tco2e": "-28939",
            "baseline_direction": "DOWN",
            "alternate_view_label": "FY24->FY25 Market-Based (spot EACs discontinued Feb 2025 without FY22-FY24 recalculation)",
            "alternate_start_tco2e": "259090",
            "alternate_end_tco2e": "2707428",
            "alternate_delta_tco2e": "+2448338",
            "alternate_direction": "UP",
            "flipped_direction": "YES",
            "headline_impact_en": (
                "Microsoft did not restate FY22-FY24 when discontinuing short-term spot EACs in FY25 (pp. 9-10); thus the +2,448,338 tCO2e FY24->FY25 market-based jump "
                "combines electricity growth (+7.20M MWh) with a stricter certificate eligibility rule."
            ),
            "headline_impact_zh": (
                "Microsoft 在 2024/2025/2026 三版数据表中对 FY22-FY24 零重述，但自 FY25（2025 年 2 月）起停用存量项目短期现货 EACs 并引入欧盟 AIB 2024 残余因子且未重算往年；"
                "因此 FY24->FY25 市场法 +2,448,338 tCO2e 跳升同时叠加了用电增长与证书规则收紧。"
            ),
            "evidence_locator": "2026 Microsoft Environmental Data Fact Sheet Sections 1.7-1.9 (pp. 9-11) & Tables 2-3 (pp. 4-5)",
            "source_ids": "SRC-M1;SRC-M2;SRC-M3",
        },
        {
            "case_id": "REV-7-EDITION-CHECK-AMZN",
            "change_category": "3_same_window_restated_edition",
            "entity": "Amazon.com, Inc.",
            "window_label": "CY2023->CY2024",
            "comparison_subject": "Corporate Scope 2 Market-Based: FY2023/FY2024 EY Review point-in-time vs 2025 Sustainability Report restated series",
            "baseline_view_label": "Point-in-time EY Review Reports (2023 MBM 2.79 -> 2024 MBM 2.80 MmtCO2e; ±0.01 Mmt rounding band)",
            "baseline_start_tco2e": "2790000",
            "baseline_end_tco2e": "2800000",
            "baseline_delta_tco2e": "+10000",
            "baseline_direction": "INDETERMINATE_ROUNDING",
            "alternate_view_label": "2025 Sustainability Report Accessible Tables restated MBM (2023 restated 2.76 -> 2024 2.80 MMT CO2e; restated 2023 LBM unknown)",
            "alternate_start_tco2e": "2760000",
            "alternate_end_tco2e": "2800000",
            "alternate_delta_tco2e": "+40000",
            "alternate_direction": "UP",
            "flipped_direction": "NO_RESOLVED_UP",
            "headline_impact_en": (
                "In point-in-time EY reviews, 2023->2024 MBM (+10,000 tCO2e) sits inside the ±10,000 tCO2e two-decimal rounding band; "
                "the 2025 Report restates 2023 MBM to 2.76 MMT (+40,000 tCO2e UP to 2024), lifting it above rounding noise but leaving restated 2023 LBM undisclosed (UNKNOWN)."
            ),
            "headline_impact_zh": (
                "按安永当期审阅原值，Amazon 2023->2024 MBM（+10,000 tCO2e）落入 ±10,000 tCO2e 舍入不确定带；2025 报告将 2023 MBM 重述为 2.76 MMT 后，"
                "2023->2024 MBM 为 +40,000 tCO2e（超出舍入带，确认为上升，未发生下翻上反转），但因缺重述后 2023 LBM，双口径是否同向仍标为未知。"
            ),
            "evidence_locator": "FY2023 EY Review p. 2, FY2024 EY Review p. 2 vs 2025 Accessible Tables p. 5",
            "source_ids": "SRC-P-A1;SRC-P-A4;SRC-P-A5",
        },
        {
            "case_id": "REV-8-EDITION-CHECK-GOOG",
            "change_category": "3_same_window_restated_edition",
            "entity": "Alphabet Inc.",
            "window_label": "CY2023->CY2024",
            "comparison_subject": "Corporate Scope 2 Market-Based: 2025 Environmental Report (pre-colocation reclassification) vs 2026 Report (restated)",
            "baseline_view_label": "Google 2025 Environmental Report (~3.4M -> ~3.1M tCO2e, reported -11% YoY; exact 100-tonne pre-restated LBM unknown in local table)",
            "baseline_start_tco2e": "3400000",
            "baseline_end_tco2e": "3100000",
            "baseline_delta_tco2e": "-300000",
            "baseline_direction": "DOWN",
            "alternate_view_label": "Google 2026 Environmental Report (colocation overhead moved to Scope 3 Cat 8: 3,288,000 -> 2,898,600 tCO2e, -11.84%)",
            "alternate_start_tco2e": "3288000",
            "alternate_end_tco2e": "2898600",
            "alternate_delta_tco2e": "-389400",
            "alternate_direction": "DOWN",
            "flipped_direction": "NO",
            "headline_impact_en": (
                "Reclassifying lessee colocation overhead electricity to Scope 3 Cat 8 in the 2026 Report lowered absolute 2023 and 2024 Scope 2 levels "
                "but preserved Alphabet's ~11-12% YoY market-based decline in 2023->2024 (pre-restatement exact LBM not in local bundle -> marked UNKNOWN)."
            ),
            "headline_impact_zh": (
                "Alphabet 2026 报告将托管数据中心非 IT 间接开销电耗重分类至范围三第 8 类后，2023->2024 市场法维持约 11%–12% 的下降方向不变"
                "（旧版近似 ~3.4M -> ~3.1M tCO2e，重述后 3,288,000 -> 2,898,600 tCO2e；本地材料不含旧版精确 LBM，旧版双口径留标未知）。"
            ),
            "evidence_locator": "Google 2025 Environmental Report p. 105 (SRC-G3) vs Google 2026 Environmental Report pp. 82-95 (SRC-G1)",
            "source_ids": "SRC-G1;SRC-G3;SRC-G4",
        },
    ]


def write_csv(path: Path, columns: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)


def generate_all_tables(base_dir: Path) -> dict[str, list[dict[str, str]]]:
    inputs = load_local_inputs(base_dir)
    sources = build_sources_table(inputs)
    annual = build_annual_table(inputs)
    windows = build_windows_table(annual)
    revisions = build_revisions_table()

    write_csv(base_dir / "sources.csv", SOURCES_COLUMNS, sources)
    write_csv(base_dir / "annual.csv", ANNUAL_COLUMNS, annual)
    write_csv(base_dir / "windows.csv", WINDOWS_COLUMNS, windows)
    write_csv(base_dir / "revisions.csv", REVISIONS_COLUMNS, revisions)

    return {
        "sources": sources,
        "annual": annual,
        "windows": windows,
        "revisions": revisions,
    }


if __name__ == "__main__":
    out = generate_all_tables(Path(__file__).resolve().parent)
    print(
        f"Generated tables: annual={len(out['annual'])} rows, "
        f"windows={len(out['windows'])} rows, "
        f"revisions={len(out['revisions'])} rows, "
        f"sources={len(out['sources'])} rows."
    )
