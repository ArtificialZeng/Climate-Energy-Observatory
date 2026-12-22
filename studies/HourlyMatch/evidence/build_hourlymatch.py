#!/usr/bin/env python3
"""Offline reproducible builder and verifier for the Google 24/7 CFE HourlyMatch study.

Regenerates from verified official Google disclosures (no network, pure Python stdlib):
  - hourlymatch.csv
  - sources.csv
  - HourlyMatch.html
  - HourlyMatch-evidence.zip (with verbatim source excerpts, audit JSON, and SHA256SUMS.txt)

Strictly adheres to methodological guardrails:
  1. Never multiplies E * (1 - p) when facility coverage or denominator does not match (2020 excluded).
  2. Separates data-center-only hourly CFE ('CFE across Google data centers (hourly)') from
     company-wide 'Google CFE' (which mixes offices).
  3. Excludes annual 100% renewable energy certificate matching and contracted GW capacity.
  4. Preserves both original reported figures and latest restated (2026 Environmental Report) figures,
     evaluating +/-50 MWh and +/-0.5 percentage-point display rounding bounds on every adjacent year pair.
"""

from __future__ import annotations

import csv
import hashlib
import json
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Display rounding half-ULP bounds in Google Environmental Reports:
# - Electricity consumption (MWh) in 2023-2026 reports is rounded to nearest 100 MWh -> +/- 50 MWh.
# - Hourly CFE (%) is reported as whole integer percentage -> +/- 0.5 percentage points (+/- 0.005).
E_HALF_ULP_MWH = 50.0
P_HALF_ULP_PCT = 0.5

RAW_YEARS = [
    {
        "year": 2020,
        "dc_e_original_mwh": None,  # Not broken out in 2021/2022/2023/2024 reports (only total ops 15,138,543 MWh)
        "dc_e_2025_vintage_mwh": 14426600,  # First disclosed in 2025 Env Report (dropped from 5-yr window in 2026 Report)
        "dc_e_latest_mwh": 14426600,
        "dc_e_latest_source_report": "Google 2025 Environmental Report (2020 not in 2026 5-yr table)",
        "total_ops_e_original_mwh": 15138543,
        "total_ops_e_latest_mwh": 15166800,
        "dc_e_unit_reported": "MWh (rounded to nearest 100 in 2025 Report; unsplit total in exact MWh in 2021 Report)",
        "dc_e_scope": "Operational control: Google-owned & -operated data centers + leased/colocation IT load (2025 Report)",
        "cfe_dc_original_pct": 67,
        "cfe_dc_latest_pct": 67,
        "cfe_offices_latest_pct": None,
        "cfe_total_ops_latest_pct": None,
        "cfe_dc_scope": "Google-owned and -operated data centers ONLY (excludes third-party/colocation DCs and offices)",
        "cfe_weighting_method": "Load-weighted hourly matching across regional grids (capped at hourly load L_h)",
        "denominator_match_verified": "NO",
        "comparable_for_product": "NO",
        "exclusion_or_caveat": (
            "GAP/DO NOT MULTIPLY: 2021-2024 reports did not split 2020 DC electricity from total operations "
            "(15,138,543 MWh). While 2025 Report disclosed 2020 DC electricity (14,426,600 MWh), its recalculation "
            "note explicitly added third-party DC CFE only back to 2021 (66%->65%), leaving 2020 CFE (67%) limited "
            "to Google-owned & -operated DCs. Facility coverage of E_2020 and p_2020 do not match."
        ),
    },
    {
        "year": 2021,
        "dc_e_original_mwh": 17659000,  # First split in 2025 Env Report (unsplit total was 18,287,143 MWh in 2022 Report)
        "dc_e_2025_vintage_mwh": 17659000,
        "dc_e_latest_mwh": 17429800,  # Restated in 2026 Env Report
        "dc_e_latest_source_report": "Google 2026 Environmental Report",
        "total_ops_e_original_mwh": 18287143,
        "total_ops_e_latest_mwh": 18058300,
        "dc_e_unit_reported": "MWh (rounded to nearest 100)",
        "dc_e_scope": "Google-owned & -operated DCs (total electricity) + colocation/leased DCs (IT load electricity)",
        "cfe_dc_original_pct": 66,  # 2022-2024 Reports (owned & operated DCs only)
        "cfe_dc_latest_pct": 65,  # Recalculated in 2025 Report & retained in 2026 Report (adds third-party DCs)
        "cfe_offices_latest_pct": None,
        "cfe_total_ops_latest_pct": None,
        "cfe_dc_scope": "All Google data center operations, including third-party-operated facilities (excludes offices)",
        "cfe_weighting_method": "Load-weighted hourly matching: sum_h min(L_h, ContractedCFE_h + Rem_h*GridCFE_h) / sum_h L_h",
        "denominator_match_verified": "YES_WITH_COLO_OVERHEAD_CAVEAT",
        "comparable_for_product": "YES",
        "exclusion_or_caveat": (
            "2021 CFE across Google DCs recalculated from 66% to 65% in 2025 Report to include third-party DC "
            "consumption; 2021 DC electricity restated from 17,659,000 to 17,429,800 MWh in 2026 Report (colocation "
            "IT load refinement & moving colocation overhead electricity to Scope 3 Cat 8). Unassured CFE note does "
            "not specify whether third-party DC CFE load includes colocation overhead (~1.3% vintage delta)."
        ),
    },
    {
        "year": 2022,
        "dc_e_original_mwh": 20806200,  # First split in 2025 Env Report (unsplit total was 21,776,200 MWh in 2023 Report)
        "dc_e_2025_vintage_mwh": 20806200,
        "dc_e_latest_mwh": 20616500,  # Restated in 2026 Env Report
        "dc_e_latest_source_report": "Google 2026 Environmental Report",
        "total_ops_e_original_mwh": 21776200,
        "total_ops_e_latest_mwh": 21586400,
        "dc_e_unit_reported": "MWh (rounded to nearest 100)",
        "dc_e_scope": "Google-owned & -operated DCs (total electricity) + colocation/leased DCs (IT load electricity)",
        "cfe_dc_original_pct": 64,
        "cfe_dc_latest_pct": 64,
        "cfe_offices_latest_pct": 54,  # Originally 56% in 2023 Report, restated to 54% in 2024-2026 Reports
        "cfe_total_ops_latest_pct": 64,
        "cfe_dc_scope": "All Google data center operations, including third-party-operated facilities (excludes offices)",
        "cfe_weighting_method": "Load-weighted hourly matching: sum_h min(L_h, ContractedCFE_h + Rem_h*GridCFE_h) / sum_h L_h",
        "denominator_match_verified": "YES_WITH_COLO_OVERHEAD_CAVEAT",
        "comparable_for_product": "YES",
        "exclusion_or_caveat": (
            "First year Google expanded CFE reporting in real time to third-party DCs and (in a separate row) offices. "
            "We use DC-only hourly CFE (64%), excluding offices (54%). DC electricity restated from 20,806,200 to "
            "20,616,500 MWh in 2026 Report (-0.91%)."
        ),
    },
    {
        "year": 2023,
        "dc_e_original_mwh": 24294900,  # First split in 2025 Env Report (2024 Report text noted '>24 TWh'; total 25,307,000 MWh)
        "dc_e_2025_vintage_mwh": 24294900,
        "dc_e_latest_mwh": 23980800,  # Restated in 2026 Env Report
        "dc_e_latest_source_report": "Google 2026 Environmental Report",
        "total_ops_e_original_mwh": 25307000,
        "total_ops_e_latest_mwh": 24994000,
        "dc_e_unit_reported": "MWh (rounded to nearest 100)",
        "dc_e_scope": "Google-owned & -operated DCs (total electricity) + colocation/leased DCs (IT load electricity)",
        "cfe_dc_original_pct": 64,
        "cfe_dc_latest_pct": 64,
        "cfe_offices_latest_pct": 56,
        "cfe_total_ops_latest_pct": 64,
        "cfe_dc_scope": "All Google data center operations, including third-party-operated facilities (excludes offices)",
        "cfe_weighting_method": "Load-weighted hourly matching: sum_h min(L_h, ContractedCFE_h + Rem_h*GridCFE_h) / sum_h L_h",
        "denominator_match_verified": "YES_WITH_COLO_OVERHEAD_CAVEAT",
        "comparable_for_product": "YES",
        "exclusion_or_caveat": (
            "Reported DC hourly CFE held at 64% (flat integer vs 2022); sub-integer sign of 2022->2023 CFE change "
            "is masked by whole-percent rounding (-1.0 pp to +1.0 pp), while unmatched MWh unambiguously rose. "
            "DC electricity restated from 24,294,900 to 23,980,800 MWh in 2026 Report (-1.29%)."
        ),
    },
    {
        "year": 2024,
        "dc_e_original_mwh": 30825600,  # Originally reported & EY-assured in 2025 Env Report
        "dc_e_2025_vintage_mwh": 30825600,
        "dc_e_latest_mwh": 30637100,  # Restated in 2026 Env Report
        "dc_e_latest_source_report": "Google 2026 Environmental Report",
        "total_ops_e_original_mwh": 32179900,
        "total_ops_e_latest_mwh": 31713900,
        "dc_e_unit_reported": "MWh (rounded to nearest 100)",
        "dc_e_scope": "Google-owned & -operated DCs (total electricity) + colocation/leased DCs (IT load electricity)",
        "cfe_dc_original_pct": 66,
        "cfe_dc_latest_pct": 66,
        "cfe_offices_latest_pct": 60,
        "cfe_total_ops_latest_pct": 66,
        "cfe_dc_scope": "All Google data center operations, including third-party-operated facilities (excludes offices)",
        "cfe_weighting_method": "Load-weighted hourly matching: sum_h min(L_h, ContractedCFE_h + Rem_h*GridCFE_h) / sum_h L_h",
        "denominator_match_verified": "YES_WITH_COLO_OVERHEAD_CAVEAT",
        "comparable_for_product": "YES",
        "exclusion_or_caveat": (
            "QUALIFYING TRANSITION (2023->2024): DC hourly CFE rose 64%->66% (+2 pp reported; [+1.0, +3.0] pp "
            "rounding interval) while unmatched DC electricity rose +1,783,526 MWh (+20.66%) in 2026 restated data "
            "(+1,734,540 MWh in 2025 original data). Non-flippable under all rounding and restatement bounds."
        ),
    },
    {
        "year": 2025,
        "dc_e_original_mwh": 42415800,  # Reported & EY-assured in 2026 Env Report & FY2025 Assurance Letter
        "dc_e_2025_vintage_mwh": None,
        "dc_e_latest_mwh": 42415800,
        "dc_e_latest_source_report": "Google 2026 Environmental Report & FY2025 EY Assurance Letter",
        "total_ops_e_original_mwh": 43586600,
        "total_ops_e_latest_mwh": 43586600,
        "dc_e_unit_reported": "MWh (rounded to nearest 100)",
        "dc_e_scope": "Google-owned & -operated DCs (total electricity) + colocation/leased DCs (IT load electricity)",
        "cfe_dc_original_pct": 65,
        "cfe_dc_latest_pct": 65,
        "cfe_offices_latest_pct": 64,
        "cfe_total_ops_latest_pct": 65,
        "cfe_dc_scope": "All Google data center operations, including third-party-operated facilities (excludes offices & marketplace GCs)",
        "cfe_weighting_method": "Load-weighted hourly matching: sum_h min(L_h, ContractedCFE_h + Rem_h*GridCFE_h) / sum_h L_h",
        "denominator_match_verified": "YES_WITH_COLO_OVERHEAD_CAVEAT",
        "comparable_for_product": "YES",
        "exclusion_or_caveat": (
            "Reported DC hourly CFE fell 66%->65% while DC electricity surged +38.45% to 42,415,800 MWh and "
            "unmatched DC electricity reached 14,845,530 MWh (+42.52%). Marketplace Granular Certificates were "
            "excluded from 2025 CFE (Google notes global CFE would be 69% if included, and will include them from 2026)."
        ),
    },
]

SOURCES = [
    {
        "source_id": "SRC-01",
        "report_year": 2026,
        "data_years_covered": "2021-2025",
        "document_title": "Google 2026 Environmental Report",
        "table_or_section": "Detailed disclosures: Ambitions (Carbon-free energy ambition) & Environmental data (Electricity consumption; CFE across Google data centers [hourly]) & Endnotes 154, 194, 213, 214, 218, 219",
        "url": "https://sustainability.google/files/google-2026-environmental-report.pdf",
        "pages": "pp. 72, 82-95, 112-118",
        "published_date": "2026-06-30",
        "retrieved_at_utc": "2026-12-22T15:12:00Z",
        "unit": "MWh (nearest 100); % (whole integer)",
        "coverage_boundary": "Electricity consumption - Data centers: Google-owned & -operated DCs + IT load at colocation DCs (excludes offices: 628,500-1,170,800 MWh, and excludes colocation overhead moved to Scope 3 Cat 8). CFE across Google data centers (hourly): load-weighted hourly CFE across all DC operations including third-party DCs (excludes offices and 2025 marketplace GCs).",
        "original_values_verbatim": "Data centers (MWh): 2021=17,429,800; 2022=20,616,500; 2023=23,980,800; 2024=30,637,100; 2025=42,415,800. Offices and other facilities (MWh): 2021=628,500; 2022=969,900; 2023=1,013,200; 2024=1,076,800; 2025=1,170,800. Total electricity consumption (MWh): 2021=18,058,300; 2022=21,586,400; 2023=24,994,000; 2024=31,713,900; 2025=43,586,600. CFE across Google data centers (hourly) (%): 2021=65; 2022=64; 2023=64; 2024=66; 2025=65. CFE across Google offices (hourly) (%): 2022=54; 2023=56; 2024=60; 2025=64. CFE across Google data centers and offices (hourly) (%): 2022=64; 2023=64; 2024=66; 2025=65.",
    },
    {
        "source_id": "SRC-02",
        "report_year": 2026,
        "data_years_covered": "2025",
        "document_title": "Alphabet Inc. 2026 (FY2025) Independent Accountants' Review Report (Ernst & Young LLP)",
        "table_or_section": "Appendix A: Schedules of Select Environmental Metrics; Boundaries and general methodology (Scope 2 & Scope 3 Category 8 Note 12); Alphabet's Schedule of Electricity Consumption",
        "url": "https://sustainability.google/files/alphabet-fy2025-environmental-indicators-assurance-letter/",
        "pages": "pp. 1-9 (esp. pp. 3, 4, 5, 7, 9)",
        "published_date": "2026-06-22",
        "retrieved_at_utc": "2026-12-22T15:18:00Z",
        "unit": "MWh (nearest 100)",
        "coverage_boundary": "Operational control boundary: Purchased electricity includes owned & operated global data centers and purchased electricity related to Alphabet's IT assets at leased/colocation data centers (Scope 2); overhead electricity (cooling, lighting, security) at colocation facilities where Google is a lessee is accounted for separately in Scope 3 Category 8 (555,000 tCO2e inventory / 499,000 tCO2e ambition-based).",
        "original_values_verbatim": "FY2025 Data centers = 42,415,800 MWh; Offices and other facilities = 1,170,800 MWh; Total electricity consumption = 43,586,600 MWh (Purchased electricity 43,476,000 MWh + On-site renewable electricity 24,800 MWh + on-site non-renewable).",
    },
    {
        "source_id": "SRC-03",
        "report_year": 2025,
        "data_years_covered": "2020-2024",
        "document_title": "Google 2025 Environmental Report",
        "table_or_section": "Appendix: Carbon-free energy moonshot (p. 79); Environmental data - Electricity consumption & Recalculation of previous environmental metrics (pp. 98-114)",
        "url": "https://sustainability.google/reports/google-2025-environmental-report/",
        "pages": "pp. 79, 98-114 (PDF mirror verified: smartenergydecisions.com/wp-content/uploads/2025/07/google-2025-environmental-report-1.pdf)",
        "published_date": "2025-06-16",
        "retrieved_at_utc": "2026-12-22T15:13:00Z",
        "unit": "MWh (nearest 100); % (whole integer)",
        "coverage_boundary": "First multi-year split of Data centers vs Office and other facilities electricity (2020-2024). Explicitly recalculated 2021 'CFE across Google data centers (hourly)' from 66% to 65% to include third-party DC consumption (already included in 2022 and 2023; NOT added to 2020).",
        "original_values_verbatim": "Data centers (MWh): 2020=14,426,600; 2021=17,659,000; 2022=20,806,200; 2023=24,294,900; 2024=30,825,600. Office and other facilities (MWh): 2020=740,200; 2021=628,100; 2022=970,000; 2023=1,012,100; 2024=1,354,300. Total electricity consumption (MWh): 2020=15,166,800; 2021=18,287,100; 2022=21,776,200; 2023=25,307,000; 2024=32,179,900. Global CFE across Google data centers (%): 2022=64; 2023=64; 2024=66 (2021 recalculated to 65%).",
    },
    {
        "source_id": "SRC-04",
        "report_year": 2024,
        "data_years_covered": "2019-2023",
        "document_title": "Google 2024 Environmental Report",
        "table_or_section": "Net-zero carbon: Carbon-free energy (pp. 35-38); Appendix: Environmental data (pp. 70-79) & Endnotes 122, 129",
        "url": "https://sustainability.google/reports/google-2024-environmental-report/",
        "pages": "pp. 13, 35-38, 70-79 (PDF mirror verified: smartenergydecisions.com/wp-content/uploads/2025/04/google-2024-environmental-report.pdf)",
        "published_date": "2024-07-02",
        "retrieved_at_utc": "2026-12-22T15:13:00Z",
        "unit": "MWh (nearest 100); % (whole integer)",
        "coverage_boundary": "Total electricity consumption covers all data centers and offices combined (no DC-only MWh row in table; p. 13 notes '>24 TWh' for DCs in 2023). Hourly CFE table separates DCs, offices, and combined portfolio; 2019-2021 DC CFE excluded third-party DCs while 2022-2023 included third-party DCs.",
        "original_values_verbatim": "Total electricity consumption (MWh): 2019=12,237,200; 2020=15,138,500; 2021=18,287,100; 2022=21,776,200; 2023=25,307,000. CFE across Google data centers (hourly) (%): 2019=61; 2020=67; 2021=66; 2022=64; 2023=64. CFE across Google offices (hourly) (%): 2022=54 (restated from 56); 2023=56. CFE across Google data centers and offices (hourly) (%): 2022=64; 2023=64.",
    },
    {
        "source_id": "SRC-05",
        "report_year": 2023,
        "data_years_covered": "2018-2022",
        "document_title": "Google 2023 Environmental Report",
        "table_or_section": "Operating sustainably: Carbon-free energy (pp. 43-45); Appendix: Environmental data & Endnotes 89, 154",
        "url": "https://sustainability.google/reports/google-2023-environmental-report/",
        "pages": "pp. 43-45, 72-85 (PDF mirror verified: iabhongkong.com/sites/default/files/2023-08/Google-2023-Environmental-Report.pdf)",
        "published_date": "2023-07-24",
        "retrieved_at_utc": "2026-12-22T15:13:00Z",
        "unit": "MWh (nearest 100); % (whole integer)",
        "coverage_boundary": "Documented boundary transition on p. 43: 'In 2022, we expanded our reporting from only Google-owned and -operated data centers to also incorporate offices and third-party data centers.'",
        "original_values_verbatim": "Total electricity consumption (MWh): 2021=18,287,100; 2022=21,776,200. CFE across Google data centers (hourly) (%): 2019=61; 2020=67; 2021=66; 2022=64. CFE across Google offices (hourly) (%): 2022=56. CFE across Google data centers and offices (hourly) (%): 2022=64.",
    },
    {
        "source_id": "SRC-06",
        "report_year": 2022,
        "data_years_covered": "2017-2021",
        "document_title": "Google Environmental Report 2022",
        "table_or_section": "Advancing carbon-free energy (p. 10); Environmental data (p. 13) & Endnote 43 (p. 16)",
        "url": "https://sustainability.google/reports/google-2022-environmental-report/",
        "pages": "pp. 3, 10, 13, 16 (official file: kstatic.googleusercontent.com/files/2a9842aeadbd49aabf60395add74e26a6431ae05a9aa938e3f84a8e97f26e19d4bf5614454da12f2405888122b66948ec8d5c7ac5c4f04bd49b380162a15eb1b)",
        "published_date": "2022-06-01",
        "retrieved_at_utc": "2026-12-22T15:12:30Z",
        "unit": "MWh (exact integer); % (whole integer)",
        "coverage_boundary": "Total electricity consumption covers global operations (DCs, offices, networking, other facilities) without a DC-only MWh split. Carbon-free energy across Google data centers (hourly) covers Google-owned and -operated DCs only.",
        "original_values_verbatim": "Total electricity consumption (MWh): 2019=12,237,198; 2020=15,138,543; 2021=18,287,143. Carbon-free energy across Google data centers (hourly) (%): 2019=61; 2020=67; 2021=66.",
    },
    {
        "source_id": "SRC-07",
        "report_year": 2021,
        "data_years_covered": "2016-2020",
        "document_title": "Google Environmental Report 2021",
        "table_or_section": "Advancing carbon-free energy (p. 9); Environmental data (p. 12) & Endnote 41 (p. 15)",
        "url": "https://net0tracker.com/download/supporting_docs/general/Alphabet_Inc._Google_2021_sustainability_report.pdf",
        "pages": "pp. 9, 11, 12, 15",
        "published_date": "2021-12-01",
        "retrieved_at_utc": "2026-12-22T15:13:10Z",
        "unit": "MWh (exact integer); % (whole integer)",
        "coverage_boundary": "Total electricity consumption covers global operations (data centers, offices, networking, other facilities) without a DC-only MWh split. Carbon-free energy across Google data centers (hourly) covers Google-owned and -operated DCs only.",
        "original_values_verbatim": "Total electricity consumption (MWh): 2019=12,237,198; 2020=15,138,543. Carbon-free energy across Google data centers (hourly) (%): 2019=61; 2020=67.",
    },
    {
        "source_id": "SRC-08",
        "report_year": 2021,
        "data_years_covered": "Methodology (2019-2025 framework)",
        "document_title": "24/7 Carbon-Free Energy: Methodologies and Metrics (Google White Paper)",
        "table_or_section": "CFE Score definition, hourly regional grid matching cap, and load-weighted portfolio aggregation",
        "url": "https://sustainability.google/reports/24x7-carbon-free-energy-methodologies-metrics/",
        "pages": "Full white paper (referenced in 2021-2026 Environmental Reports)",
        "published_date": "2021-02-01",
        "retrieved_at_utc": "2026-12-22T15:12:00Z",
        "unit": "Dimensionless ratio / % of MWh",
        "coverage_boundary": "Defines hourly regional matching: in each grid region and hour h, Contracted CFE is matched up to load L_h (excess generation in hour h receives zero credit); any remaining load (L_h - Contracted CFE_h) is multiplied by regional hourly Grid CFE% (Electricity Maps, non-residual). Portfolio annual CFE% is load-weighted total matched CFE MWh divided by total load MWh.",
        "original_values_verbatim": "Annual CFE % = sum_{r,h} min(L_{r,h}, E_{PPA,r,h} + max(0, L_{r,h} - E_{PPA,r,h}) * f_{grid,r,h}) / sum_{r,h} L_{r,h}.",
    },
]


def compute_unmatched_bounds(e_mwh: int, p_pct: int) -> tuple[float, float, float]:
    """Return (point_mwh, min_mwh, max_mwh) under +/-50 MWh and +/-0.5 pp rounding."""
    u_point = e_mwh * (1.0 - p_pct / 100.0)
    # To minimize U = E * (1 - p): use E_min = E - 50 and p_max = p + 0.5 -> (1 - p)_min
    u_min = (e_mwh - E_HALF_ULP_MWH) * (1.0 - (p_pct + P_HALF_ULP_PCT) / 100.0)
    # To maximize U = E * (1 - p): use E_max = E + 50 and p_min = p - 0.5 -> (1 - p)_max
    u_max = (e_mwh + E_HALF_ULP_MWH) * (1.0 - (p_pct - P_HALF_ULP_PCT) / 100.0)
    return u_point, u_min, u_max


def build_dataset() -> tuple[list[dict], list[dict]]:
    rows = []
    by_year = {}
    for item in RAW_YEARS:
        yr = item["year"]
        comp = item["comparable_for_product"] == "YES"
        e_lat = item["dc_e_latest_mwh"]
        p_lat = item["cfe_dc_latest_pct"]
        if comp:
            u_pt, u_lo, u_hi = compute_unmatched_bounds(e_lat, p_lat)
            m_pt = e_lat - u_pt
        else:
            u_pt = u_lo = u_hi = m_pt = None

        e_25 = item["dc_e_2025_vintage_mwh"]
        if comp and e_25 is not None:
            u25_pt, u25_lo, u25_hi = compute_unmatched_bounds(e_25, p_lat)
        else:
            u25_pt = u25_lo = u25_hi = None

        rec = {
            **item,
            "matched_mwh_point": m_pt,
            "unmatched_mwh_point": u_pt,
            "unmatched_mwh_min": u_lo,
            "unmatched_mwh_max": u_hi,
            "unmatched_2025_vintage_point": u25_pt,
            "unmatched_2025_vintage_min": u25_lo,
            "unmatched_2025_vintage_max": u25_hi,
        }
        rows.append(rec)
        by_year[yr] = rec

    transitions = []
    for i in range(1, len(rows)):
        prev_r = rows[i - 1]
        curr_r = rows[i]
        pair_label = f"{prev_r['year']}->{curr_r['year']}"
        both_comp = (
            prev_r["comparable_for_product"] == "YES"
            and curr_r["comparable_for_product"] == "YES"
        )
        dp_pt = curr_r["cfe_dc_latest_pct"] - prev_r["cfe_dc_latest_pct"]
        # Continuous values rounding to p1 and p2 lie in [p - 0.5, p + 0.5)
        # Open-interval bounds for dp = p2_true - p1_true: (dp_pt - 1.0, dp_pt + 1.0)
        dp_min = dp_pt - 1.0
        dp_max = dp_pt + 1.0

        if not both_comp:
            t = {
                "pair": pair_label,
                "comparable": "NO",
                "dp_reported_pp": dp_pt,
                "dp_interval_pp": f"({dp_min:+.1f}, {dp_max:+.1f}) [scope break]",
                "du_point_mwh": None,
                "du_min_mwh": None,
                "du_max_mwh": None,
                "du_2025_vintage_point_mwh": None,
                "du_2025_vintage_min_mwh": None,
                "qualifies_reported": "INCOMPARABLE_SCOPE_GAP",
                "precision_can_flip": "N/A_SCOPE_MISMATCH",
                "strongest_counterexample": (
                    "2020 CFE (67%) covers only Google-owned & -operated DCs while 2021 restated CFE (65%) "
                    "includes third-party DCs; also reported CFE fell (-2 pp restated, -1 pp original)."
                ),
            }
            curr_r["yoy_status"] = t["qualifies_reported"]
            curr_r["precision_can_flip_vs_prev"] = t["precision_can_flip"]
            transitions.append(t)
            continue

        du_pt = curr_r["unmatched_mwh_point"] - prev_r["unmatched_mwh_point"]
        du_min = curr_r["unmatched_mwh_min"] - prev_r["unmatched_mwh_max"]
        du_max = curr_r["unmatched_mwh_max"] - prev_r["unmatched_mwh_min"]

        if (
            prev_r["unmatched_2025_vintage_point"] is not None
            and curr_r["unmatched_2025_vintage_point"] is not None
        ):
            du25_pt = (
                curr_r["unmatched_2025_vintage_point"]
                - prev_r["unmatched_2025_vintage_point"]
            )
            du25_min = (
                curr_r["unmatched_2025_vintage_min"]
                - prev_r["unmatched_2025_vintage_max"]
            )
        else:
            du25_pt = du25_min = None

        # Determine qualification under reported point values and under full rounding intervals:
        # Under half-up rounding, p_true in [p - 0.5, p + 0.5).
        # Thus if dp_pt >= 2, dp_true > +1.0 > 0 always.
        # If dp_pt == 0, dp_true in (-1.0, +1.0), so true dp CAN be positive (up to +1.0 pp) OR negative!
        # If dp_pt <= -1, p2_true < p2 + 0.5 <= p1 - 0.5 <= p1_true, so dp_true < 0 strictly!
        if dp_pt > 0 and du_pt > 0:
            qual_rep = "YES"
            can_flip = "NO" if (dp_min >= 0 and du_min > 0) else "YES"
        elif dp_pt == 0 and du_min > 0:
            qual_rep = "NO_FLAT_REPORTED_CFE"
            can_flip = "YES_ON_CFE_SIGN"
        else:
            qual_rep = "NO_CFE_DECREASED"
            can_flip = "NO"

        if pair_label == "2023->2024":
            # Compute exact threshold CFE needed in 2024 to prevent unmatched MWh from rising
            req_p24_from_64 = (
                1.0 - prev_r["unmatched_mwh_point"] / curr_r["dc_e_latest_mwh"]
            ) * 100.0
            ce = (
                f"Adversarial min-deltaU corner: E23=23,980,850 & p23=63.5% (U23_max=8,753,010.25 MWh) vs "
                f"E24=30,637,050 & p24=66.5% (U24_min=10,263,411.75 MWh) still gives deltaU_min=+1,510,401.50 MWh "
                f"(+17.26%) and delta_p>=+1.0 pp (min-delta_p corner: 64.499%->65.500%). Preventing unmatched growth "
                f"at p23=64% would require p24>={req_p24_from_64:.2f}%."
            )
        elif pair_label == "2022->2023":
            # Concrete hidden-increase counterexample
            u22_ex = 20616500 * (1.0 - 0.6355)
            u23_ex = 23980800 * (1.0 - 0.6445)
            ce = (
                f"Strongest precision-flip counterexample: both years display 64%, but true p22=63.55% and "
                f"p23=64.45% (+0.90 pp rise) round to 64%->64% while unmatched electricity still rises from "
                f"{u22_ex:,.1f} to {u23_ex:,.1f} MWh (+{u23_ex - u22_ex:,.1f} MWh; min possible deltaU=+{du_min:,.2f} MWh)."
            )
        elif pair_label == "2021->2022":
            ce = (
                f"Under standard half-up integer rounding, p21 in [64.5%, 65.5%) and p22 in [63.5%, 64.5%), so "
                f"p22 < 64.5% <= p21 (strict CFE increase impossible; even near-tie 64.50%->64.49% is -0.01 pp). "
                f"Unmatched MWh rose +{du_pt:,.0f} MWh (min +{du_min:,.2f} MWh)."
            )
        elif pair_label == "2024->2025":
            ce = (
                f"Under standard half-up rounding, p24 in [65.5%, 66.5%) and p25 in [64.5%, 65.5%), so p25 < 65.5% "
                f"<= p24 (strict CFE increase impossible under official GC-excluded definition). Unmatched MWh surged "
                f"+{du_pt:,.0f} MWh (min +{du_min:,.2f} MWh). Note: applying marketplace GCs would lift 2025 global "
                f"CFE to ~69% (still ~13.15M unmatched MWh vs 10.42M in 2024), a separate non-official counterfactual."
            )
        else:
            ce = ""

        t = {
            "pair": pair_label,
            "comparable": "YES",
            "dp_reported_pp": dp_pt,
            "dp_interval_pp": f"({dp_min:+.1f}, {dp_max:+.1f})",
            "du_point_mwh": du_pt,
            "du_min_mwh": du_min,
            "du_max_mwh": du_max,
            "du_2025_vintage_point_mwh": du25_pt,
            "du_2025_vintage_min_mwh": du25_min,
            "qualifies_reported": qual_rep,
            "precision_can_flip": can_flip,
            "strongest_counterexample": ce,
        }
        curr_r["yoy_status"] = qual_rep
        curr_r["precision_can_flip_vs_prev"] = can_flip
        curr_r["yoy_du_point_mwh"] = du_pt
        curr_r["yoy_du_min_mwh"] = du_min
        curr_r["yoy_du_max_mwh"] = du_max
        transitions.append(t)

    rows[0]["yoy_status"] = "BASE_YEAR_INCOMPARABLE"
    rows[0]["precision_can_flip_vs_prev"] = "N/A_BASE_YEAR"
    return rows, transitions


def write_hourlymatch_csv(rows: list[dict], transitions: list[dict]) -> Path:
    trans_by_end_year = {int(t["pair"].split("->")[1]): t for t in transitions}
    out_path = BASE_DIR / "hourlymatch.csv"
    fieldnames = [
        "year",
        "dc_electricity_mwh_original",
        "dc_electricity_mwh_2025_report",
        "dc_electricity_mwh_latest_2026_report",
        "total_ops_electricity_mwh_latest",
        "dc_electricity_unit_reported",
        "dc_electricity_scope",
        "cfe_dc_hourly_pct_original",
        "cfe_dc_hourly_pct_latest",
        "cfe_offices_hourly_pct_latest",
        "cfe_total_ops_hourly_pct_latest",
        "cfe_dc_scope",
        "cfe_weighting_method",
        "denominator_match_verified",
        "comparable_for_product",
        "matched_dc_mwh_point",
        "unmatched_dc_mwh_point",
        "unmatched_dc_mwh_min",
        "unmatched_dc_mwh_max",
        "unmatched_dc_mwh_2025_vintage_point",
        "yoy_pair",
        "yoy_cfe_change_pp_reported",
        "yoy_cfe_change_pp_interval",
        "yoy_unmatched_change_mwh_point",
        "yoy_unmatched_change_mwh_min",
        "yoy_unmatched_change_mwh_max",
        "qualifies_cfe_up_and_unmatched_up",
        "precision_can_flip_vs_prev",
        "counterexample_and_notes",
    ]
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            yr = r["year"]
            t = trans_by_end_year.get(yr)
            writer.writerow(
                {
                    "year": yr,
                    "dc_electricity_mwh_original": (
                        r["dc_e_original_mwh"] if r["dc_e_original_mwh"] is not None else "NOT_DISCLOSED_SEPARATELY"
                    ),
                    "dc_electricity_mwh_2025_report": (
                        r["dc_e_2025_vintage_mwh"] if r["dc_e_2025_vintage_mwh"] is not None else ""
                    ),
                    "dc_electricity_mwh_latest_2026_report": (
                        r["dc_e_latest_mwh"] if yr >= 2021 else "DROPPED_FROM_2026_5YR_WINDOW"
                    ),
                    "total_ops_electricity_mwh_latest": r["total_ops_e_latest_mwh"],
                    "dc_electricity_unit_reported": r["dc_e_unit_reported"],
                    "dc_electricity_scope": r["dc_e_scope"],
                    "cfe_dc_hourly_pct_original": r["cfe_dc_original_pct"],
                    "cfe_dc_hourly_pct_latest": r["cfe_dc_latest_pct"],
                    "cfe_offices_hourly_pct_latest": (
                        r["cfe_offices_latest_pct"] if r["cfe_offices_latest_pct"] is not None else "NOT_DISCLOSED"
                    ),
                    "cfe_total_ops_hourly_pct_latest": (
                        r["cfe_total_ops_latest_pct"] if r["cfe_total_ops_latest_pct"] is not None else "NOT_DISCLOSED"
                    ),
                    "cfe_dc_scope": r["cfe_dc_scope"],
                    "cfe_weighting_method": r["cfe_weighting_method"],
                    "denominator_match_verified": r["denominator_match_verified"],
                    "comparable_for_product": r["comparable_for_product"],
                    "matched_dc_mwh_point": (
                        f"{r['matched_mwh_point']:.0f}" if r["matched_mwh_point"] is not None else ""
                    ),
                    "unmatched_dc_mwh_point": (
                        f"{r['unmatched_mwh_point']:.0f}" if r["unmatched_mwh_point"] is not None else ""
                    ),
                    "unmatched_dc_mwh_min": (
                        f"{r['unmatched_mwh_min']:.2f}" if r["unmatched_mwh_min"] is not None else ""
                    ),
                    "unmatched_dc_mwh_max": (
                        f"{r['unmatched_mwh_max']:.2f}" if r["unmatched_mwh_max"] is not None else ""
                    ),
                    "unmatched_dc_mwh_2025_vintage_point": (
                        f"{r['unmatched_2025_vintage_point']:.0f}"
                        if r["unmatched_2025_vintage_point"] is not None
                        else ""
                    ),
                    "yoy_pair": t["pair"] if t else "",
                    "yoy_cfe_change_pp_reported": f"{t['dp_reported_pp']:+d}" if t else "",
                    "yoy_cfe_change_pp_interval": t["dp_interval_pp"] if t else "",
                    "yoy_unmatched_change_mwh_point": (
                        f"{t['du_point_mwh']:+.0f}" if (t and t["du_point_mwh"] is not None) else ""
                    ),
                    "yoy_unmatched_change_mwh_min": (
                        f"{t['du_min_mwh']:+.2f}" if (t and t["du_min_mwh"] is not None) else ""
                    ),
                    "yoy_unmatched_change_mwh_max": (
                        f"{t['du_max_mwh']:+.2f}" if (t and t["du_max_mwh"] is not None) else ""
                    ),
                    "qualifies_cfe_up_and_unmatched_up": t["qualifies_reported"] if t else "BASE_YEAR_INCOMPARABLE",
                    "precision_can_flip_vs_prev": t["precision_can_flip"] if t else "N/A_BASE_YEAR",
                    "counterexample_and_notes": (
                        f"{r['exclusion_or_caveat']} | {t['strongest_counterexample']}"
                        if (t and t["strongest_counterexample"])
                        else r["exclusion_or_caveat"]
                    ),
                }
            )
    return out_path


def write_sources_csv() -> Path:
    out_path = BASE_DIR / "sources.csv"
    fieldnames = list(SOURCES[0].keys())
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(SOURCES)
    return out_path


def write_html(rows: list[dict], transitions: list[dict]) -> Path:
    out_path = BASE_DIR / "HourlyMatch.html"
    payload = {
        "rows": rows,
        "transitions": transitions,
    }
    data_json = json.dumps(payload, ensure_ascii=False)
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Google 全球数据中心逐小时无碳电力匹配与未匹配电量核查 (2020–2025) | Google 24/7 CFE HourlyMatch</title>
<style>
  :root {{
    --bg: #f8fafc;
    --card: #ffffff;
    --ink: #0f172a;
    --muted: #475569;
    --border: #e2e8f0;
    --green: #0d9488;
    --green-soft: #ccfbf1;
    --amber: #d97706;
    --amber-soft: #fef3c7;
    --red: #dc2626;
    --slate: #64748b;
    --blue: #1d4ed8;
    --highlight: #fffbeb;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    padding: 24px 16px 48px;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
    background: var(--bg);
    color: var(--ink);
    line-height: 1.55;
  }}
  .wrap {{ max-width: 1080px; margin: 0 auto; }}
  header {{
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
    margin-bottom: 18px;
  }}
  h1 {{ font-size: 1.42rem; margin: 0 0 6px; letter-spacing: -0.01em; }}
  .sub {{ color: var(--muted); font-size: 0.92rem; margin: 0; max-width: 780px; }}
  .controls {{ display: flex; gap: 8px; flex-wrap: wrap; }}
  button {{
    border: 1px solid var(--border);
    background: var(--card);
    color: var(--ink);
    padding: 7px 13px;
    border-radius: 8px;
    font-size: 0.85rem;
    font-weight: 600;
    cursor: pointer;
  }}
  button.active {{
    background: var(--ink);
    color: #fff;
    border-color: var(--ink);
  }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
    gap: 12px;
    margin-bottom: 18px;
  }}
  .card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px 18px;
    box-shadow: 0 1px 2px rgba(15,23,42,0.03);
  }}
  .kpi-label {{ font-size: 0.8rem; color: var(--muted); font-weight: 600; text-transform: uppercase; }}
  .kpi-val {{ font-size: 1.45rem; font-weight: 750; margin: 4px 0; }}
  .kpi-note {{ font-size: 0.82rem; color: var(--muted); }}
  .chart-box {{ margin-bottom: 18px; }}
  .chart-header {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }}
  .chart-title {{ font-size: 1.02rem; font-weight: 700; margin: 0; }}
  .legend {{ display: flex; gap: 14px; flex-wrap: wrap; font-size: 0.82rem; color: var(--muted); }}
  .dot {{ display: inline-block; width: 11px; height: 11px; border-radius: 3px; margin-right: 5px; vertical-align: middle; }}
  svg {{ width: 100%; height: auto; display: block; overflow: visible; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.84rem; }}
  th, td {{ padding: 9px 10px; border-bottom: 1px solid var(--border); text-align: left; vertical-align: top; }}
  th {{ background: #f1f5f9; font-weight: 700; color: #334155; }}
  tr.qualify {{ background: #fef3c7; }}
  tr.ambig {{ background: #f8fafc; }}
  .badge {{
    display: inline-block;
    padding: 2px 8px;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 700;
  }}
  .b-yes {{ background: #fef3c7; color: #92400e; border: 1px solid #f59e0b; }}
  .b-amb {{ background: #e0e7ff; color: #1e40af; border: 1px solid #93c5fd; }}
  .b-no {{ background: #f1f5f9; color: #475569; }}
  .b-gap {{ background: #fee2e2; color: #991b1b; }}
  .guardrails {{ font-size: 0.84rem; color: var(--muted); margin-top: 16px; }}
  .guardrails ul {{ margin: 6px 0 0; padding-left: 18px; }}
  .guardrails li {{ margin-bottom: 4px; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1 id="title"></h1>
      <p class="sub" id="subtitle"></p>
    </div>
    <div class="controls">
      <button id="btn-zh" class="active" onclick="setLang('zh')">中文</button>
      <button id="btn-en" onclick="setLang('en')">English</button>
      <button id="btn-v26" class="active" onclick="setVintage('2026')">2026 最新重述</button>
      <button id="btn-v25" onclick="setVintage('2025')">2025 旧版口径</button>
    </div>
  </header>

  <div class="kpi-grid" id="kpis"></div>

  <div class="card chart-box">
    <div class="chart-header">
      <h2 class="chart-title" id="chart-title"></h2>
      <div class="legend" id="legend"></div>
    </div>
    <svg id="chart" viewBox="0 0 960 390" aria-label="Hourly CFE Chart"></svg>
  </div>

  <div class="card">
    <h2 class="chart-title" id="tbl-title" style="margin-bottom:10px;"></h2>
    <div style="overflow-x:auto;">
      <table id="trans-table"></table>
    </div>
    <div class="guardrails" id="guardrails"></div>
  </div>
</div>

<script>
const DATA = {data_json};
let lang = 'zh';
let vintage = '2026';

const TEXT = {{
  zh: {{
    title: 'Google 全球数据中心逐小时无碳电力匹配与未匹配电量核查 (2020–2025)',
    subtitle: '严格限定附录分列的数据中心逐小时 CFE% 与数据中心用电量 E（排除办公室、100% 年度证书匹配与采购容量 GW）；2020 因缺第三方机房 CFE 不强乘。',
    v26: '2026 最新重述 (2021–2025)',
    v25: '2025 报告口径 (2021–2024)',
    kpis: [
      ['唯一明确同升区间', '2023 → 2024', '数据中心逐小时 CFE 64%→66% (+2 pp)，未匹配电量 8.63→10.42 TWh (+1.78 TWh / +20.66%)'],
      ['极端舍入下界 (2023→2024)', '+1,510,402 MWh', '考虑 ±50 MWh 与 ±0.5 pp 误差后 Δp ≥ +1.0 pp 且 ΔU ≥ +1.51 TWh，显示精度无法翻转'],
      ['最强精度敏感反例', '2022 → 2023 (64%→64%)', '整数百分比可掩盖最高近 +1 pp 真实微升 (如 63.55%→64.45%)，而未匹配电量必升 ≥ +0.99 TWh'],
      ['2020 严格缺口处理', '不强乘 E×(1−p)', '2020 CFE (67%) 仅限自建自营机房，未含第三方租赁机房，与运营控制权用电量分母不一致']
    ],
    chartTitle: '全球数据中心用电拆分：逐小时已匹配无碳电量 vs. 未匹配电量 (TWh) 与逐小时 CFE (%)',
    legMatched: '逐小时已匹配 CFE 电量',
    legUnmatched: '未匹配总电量 E×(1−p) [含 ±0.5pp 误差棒]',
    legGap: '2020 分母口径不一致（仅列用电参考，不强乘拆分）',
    legLine: '数据中心逐小时 CFE (%)',
    tblTitle: '2020–2025 全相邻年份逐对核查与显示精度翻转检验（不挑年份）',
    cols: ['相邻年份', '可比性', 'CFE% 变化 (公布 / 真实区间)', '未匹配电量变化 点估计 (MWh)', '极端舍入区间 [最小, 最大] (MWh)', '判定结论', '精度可否翻转与反例说明'],
    badges: {{
      'YES': '同升成立 (不可翻转)',
      'NO_FLAT_REPORTED_CFE': '公布值持平 (精度敏感)',
      'NO_CFE_DECREASED': 'CFE% 下降',
      'INCOMPARABLE_SCOPE_GAP': '分母不一致 (禁乘)'
    }},
    guard: '<strong>方法边界与克制声明：</strong><ul>' +
      '<li>仅当原文支持按负荷加权且同为“自建自营+第三方数据中心（不含办公室）”时（2021–2025）计算 E×(1−p)。2026 报告将租赁托管机房非 IT 间接用电移入 Scope 3 Cat 8（致 2021–2024 数据中心用电重述下调 0.6%–1.3%），切换上方按钮可见两版口径下 2023→2024 结论完全一致。</li>' +
      '<li>未匹配电量仅表示特定区域与小时内未被 Google 合同清洁电力或区域电网无碳比例覆盖的用电缺口，<strong>不等同于纯化石发电量、实际碳排放量或 AI 单独消耗</strong>（数据中心承载搜索、YouTube、Cloud 与 AI 等全部负载）。</li></ul>'
  }},
  en: {{
    title: 'Google Global Data Center Hourly 24/7 CFE vs. Unmatched Electricity Audit (2020–2025)',
    subtitle: 'Strictly pairs data-center-only hourly CFE% with data center electricity E (excluding offices, 100% annual REC match, and contracted GW). 2020 is not multiplied due to third-party DC scope mismatch.',
    v26: '2026 Restated (2021–2025)',
    v25: '2025 Vintage (2021–2024)',
    kpis: [
      ['Confirmed Simultaneous Rise', '2023 → 2024', 'DC hourly CFE rose 64%→66% (+2 pp) while unmatched DC electricity rose 8.63→10.42 TWh (+1.78 TWh / +20.66%)'],
      ['Worst-Case Rounding Floor', '+1,510,402 MWh', 'Under ±50 MWh and ±0.5 pp bounds, Δp ≥ +1.0 pp and ΔU ≥ +1.51 TWh; display rounding cannot flip 2023→2024'],
      ['Strongest Precision Counterexample', '2022 → 2023 (64%→64%)', 'Whole-percent display can mask up to ~+1 pp true CFE gain (e.g. 63.55%→64.45%) while unmatched MWh rose ≥ +0.99 TWh'],
      ['2020 Scope Gap Guardrail', 'Not Multiplied', '2020 CFE (67%) covered owned & operated DCs only, mismatching operational-control DC electricity']
    ],
    chartTitle: 'Global Data Center Electricity: Hourly Matched CFE vs. Unmatched MWh (TWh) & Hourly CFE (%)',
    legMatched: 'Hourly Matched CFE (TWh)',
    legUnmatched: 'Unmatched Electricity E×(1−p) [with ±0.5pp bounds]',
    legGap: '2020 Denominator Mismatch (Not Multiplied)',
    legLine: 'Data Center Hourly CFE (%)',
    tblTitle: 'Exhaustive Adjacent-Year Audit & Rounding Flip Stress Test (2020–2025)',
    cols: ['Adjacent Years', 'Comparable', 'ΔCFE% (Reported / True Interval)', 'ΔUnmatched Point (MWh)', 'Rounding Interval [Min, Max] (MWh)', 'Verdict', 'Precision Flip Test & Counterexample'],
    badges: {{
      'YES': 'Both Up (Non-flippable)',
      'NO_FLAT_REPORTED_CFE': 'Flat Reported CFE (Ambiguous)',
      'NO_CFE_DECREASED': 'CFE% Decreased',
      'INCOMPARABLE_SCOPE_GAP': 'Scope Gap (Not Multiplied)'
    }},
    guard: '<strong>Methodological Boundaries & Restraint:</strong><ul>' +
      '<li>E×(1−p) is computed only for 2021–2025 where both series are annual, load-weighted, exclude offices, and include third-party DCs. In 2026 Google moved colocation overhead electricity to Scope 3 Cat 8 (-0.6% to -1.3% DC MWh restatement for 2021–2024); toggling vintages above confirms 2023→2024 holds in both.</li>' +
      '<li>Unmatched electricity is an hourly regional accounting gap and <strong>must not be equated to fossil electricity, GHG emissions, or AI-only power use</strong> (facilities serve Search, YouTube, Cloud, and AI combined).</li></ul>'
  }}
}};

function setLang(l) {{
  lang = l;
  document.getElementById('btn-zh').classList.toggle('active', l === 'zh');
  document.getElementById('btn-en').classList.toggle('active', l === 'en');
  render();
}}

function setVintage(v) {{
  vintage = v;
  document.getElementById('btn-v26').classList.toggle('active', v === '2026');
  document.getElementById('btn-v25').classList.toggle('active', v === '2025');
  render();
}}

function fmtInt(x) {{
  if (x === null || x === undefined) return '—';
  const s = Math.round(x).toLocaleString('en-US');
  return x > 0 ? '+' + s : s;
}}

function render() {{
  const t = TEXT[lang];
  document.getElementById('title').textContent = t.title;
  document.getElementById('subtitle').textContent = t.subtitle;
  document.getElementById('btn-v26').textContent = t.v26;
  document.getElementById('btn-v25').textContent = t.v25;
  document.getElementById('chart-title').textContent = t.chartTitle;
  document.getElementById('tbl-title').textContent = t.tblTitle;
  document.getElementById('guardrails').innerHTML = t.guard;

  document.getElementById('kpis').innerHTML = t.kpis.map(k => `
    <div class="card">
      <div class="kpi-label">${{k[0]}}</div>
      <div class="kpi-val">${{k[1]}}</div>
      <div class="kpi-note">${{k[2]}}</div>
    </div>
  `).join('');

  document.getElementById('legend').innerHTML = `
    <span><i class="dot" style="background:var(--green)"></i>${{t.legMatched}}</span>
    <span><i class="dot" style="background:var(--amber)"></i>${{t.legUnmatched}}</span>
    <span><i class="dot" style="background:#cbd5e1"></i>${{t.legGap}}</span>
    <span><i class="dot" style="background:var(--blue);border-radius:50%"></i>${{t.legLine}}</span>
  `;

  drawChart();
  drawTable();
}}

function drawChart() {{
  const svg = document.getElementById('chart');
  const W = 960, H = 390, padL = 64, padR = 64, padT = 32, padB = 56;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const maxTWh = 50;
  const yE = v => padT + plotH * (1 - v / maxTWh);
  const yP = p => padT + plotH * (1 - p / 100);

  let out = '';
  for (let g = 0; g <= 50; g += 10) {{
    const y = yE(g);
    out += `<line x1="${{padL}}" y1="${{y}}" x2="${{W-padR}}" y2="${{y}}" stroke="#e2e8f0" stroke-dasharray="${{g===0?'':'3,3'}}"/>`;
    out += `<text x="${{padL-10}}" y="${{y+4}}" text-anchor="end" font-size="12" fill="#64748b">${{g}} TWh</text>`;
    const pTick = g * 2;
    out += `<text x="${{W-padR+10}}" y="${{y+4}}" text-anchor="start" font-size="12" fill="#1d4ed8">${{pTick}}%</text>`;
  }}

  const step = plotW / DATA.rows.length;
  const barW = 58;
  const pts = [];

  DATA.rows.forEach((r, idx) => {{
    const cx = padL + step * (idx + 0.5);
    const x0 = cx - barW / 2;
    const is2025MissingInV25 = (vintage === '2025' && r.year === 2025);
    const eMWh = vintage === '2026' ? r.dc_e_latest_mwh : r.dc_e_2025_vintage_mwh;
    const uPt = vintage === '2026' ? r.unmatched_mwh_point : r.unmatched_2025_vintage_point;
    const uLo = vintage === '2026' ? r.unmatched_mwh_min : r.unmatched_2025_vintage_min;
    const uHi = vintage === '2026' ? r.unmatched_mwh_max : r.unmatched_2025_vintage_max;

    if (r.year === 2023 || r.year === 2024) {{
      out += `<rect x="${{cx - step*0.46}}" y="${{padT}}" width="${{step*0.92}}" height="${{plotH}}" fill="#fef3c7" opacity="0.32" rx="6"/>`;
    }}

    if (r.comparable_for_product !== 'YES') {{
      const totTWh = eMWh / 1e6;
      const yTop = yE(totTWh);
      out += `<rect x="${{x0}}" y="${{yTop}}" width="${{barW}}" height="${{yE(0)-yTop}}" fill="#cbd5e1" stroke="#94a3b8" stroke-dasharray="4,3" rx="4"/>`;
      out += `<text x="${{cx}}" y="${{yTop-8}}" text-anchor="middle" font-size="11" font-weight="600" fill="#64748b">${{lang==='zh'?'禁乘 (14.4TWh*)':'Gap (14.4TWh*)'}}</text>`;
    }} else if (!is2025MissingInV25 && eMWh) {{
      const totTWh = eMWh / 1e6;
      const uTWh = uPt / 1e6;
      const mTWh = totTWh - uTWh;
      const yBase = yE(0);
      const yMatchTop = yE(mTWh);
      const yTotTop = yE(totTWh);

      out += `<rect x="${{x0}}" y="${{yMatchTop}}" width="${{barW}}" height="${{yBase - yMatchTop}}" fill="#0d9488" rx="2"/>`;
      out += `<rect x="${{x0}}" y="${{yTotTop}}" width="${{barW}}" height="${{yMatchTop - yTotTop}}" fill="#d97706" rx="2"/>`;

      // Error bar on unmatched top (mapped relative to matched base mTWh + uLo/uHi)
      const yErrLo = yE(mTWh + uLo / 1e6);
      const yErrHi = yE(mTWh + uHi / 1e6);
      out += `<line x1="${{cx}}" y1="${{yErrHi}}" x2="${{cx}}" y2="${{yErrLo}}" stroke="#78350f" stroke-width="1.8"/>`;
      out += `<line x1="${{cx-7}}" y1="${{yErrHi}}" x2="${{cx+7}}" y2="${{yErrHi}}" stroke="#78350f" stroke-width="1.8"/>`;
      out += `<line x1="${{cx-7}}" y1="${{yErrLo}}" x2="${{cx+7}}" y2="${{yErrLo}}" stroke="#78350f" stroke-width="1.8"/>`;

      out += `<text x="${{cx}}" y="${{yTotTop-10}}" text-anchor="middle" font-size="11.5" font-weight="700" fill="#92400e">${{uTWh.toFixed(2)}} TWh</text>`;
      out += `<text x="${{cx}}" y="${{yBase-10}}" text-anchor="middle" font-size="10.5" font-weight="600" fill="#ffffff">${{mTWh.toFixed(2)}}</text>`;
      pts.push([cx, yP(r.cfe_dc_latest_pct), r.cfe_dc_latest_pct, r.year]);
    }} else {{
      out += `<text x="${{cx}}" y="${{yE(5)}}" text-anchor="middle" font-size="11" fill="#94a3b8">${{lang==='zh'?'2025报告未含':'N/A in 2025 Rpt'}}</text>`;
    }}

    out += `<text x="${{cx}}" y="${{H-28}}" text-anchor="middle" font-size="13" font-weight="700" fill="#0f172a">${{r.year}}</text>`;
    out += `<text x="${{cx}}" y="${{H-11}}" text-anchor="middle" font-size="11" fill="#64748b">CFE: ${{r.cfe_dc_latest_pct}}%${{r.year===2020?'*':''}}</text>`;
  }});

  if (pts.length > 1) {{
    const d = pts.map((p, i) => (i === 0 ? 'M' : 'L') + p[0] + ',' + p[1]).join(' ');
    out += `<path d="${{d}}" fill="none" stroke="#1d4ed8" stroke-width="2.6"/>`;
    pts.forEach(p => {{
      out += `<circle cx="${{p[0]}}" cy="${{p[1]}}" r="4.8" fill="#ffffff" stroke="#1d4ed8" stroke-width="2.6"/>`;
      out += `<text x="${{p[0]}}" y="${{p[1]-10}}" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1e40af">${{p[2]}}%</text>`;
    }});
  }}

  svg.innerHTML = out;
}}

function drawTable() {{
  const t = TEXT[lang];
  const tbl = document.getElementById('trans-table');
  let h = '<thead><tr>' + t.cols.map(c => `<th>${{c}}</th>`).join('') + '</tr></thead><tbody>';
  DATA.transitions.forEach(tr => {{
    const cls = tr.qualifies_reported === 'YES' ? 'qualify' : (tr.qualifies_reported === 'NO_FLAT_REPORTED_CFE' ? 'ambig' : '');
    const bCls = tr.qualifies_reported === 'YES' ? 'b-yes' :
                 tr.qualifies_reported === 'NO_FLAT_REPORTED_CFE' ? 'b-amb' :
                 tr.qualifies_reported === 'INCOMPARABLE_SCOPE_GAP' ? 'b-gap' : 'b-no';
    const duPt = vintage === '2026' ? tr.du_point_mwh : tr.du_2025_vintage_point_mwh;
    const duLo = vintage === '2026' ? tr.du_min_mwh : tr.du_2025_vintage_min_mwh;
    const duHi = vintage === '2026' ? tr.du_max_mwh : (tr.du_2025_vintage_point_mwh !== null ? tr.du_max_mwh : null);
    const intervalStr = (duLo !== null && duLo !== undefined)
      ? `[${{fmtInt(duLo)}}, ${{vintage==='2026'?fmtInt(duHi):'...'}}]`
      : '—';
    const dpStr = `${{tr.dp_reported_pp >= 0 ? '+' + tr.dp_reported_pp : tr.dp_reported_pp}} pp / ${{tr.dp_interval_pp}}`;

    h += `<tr class="${{cls}}">
      <td><strong>${{tr.pair}}</strong></td>
      <td>${{tr.comparable}}</td>
      <td>${{dpStr}}</td>
      <td><strong>${{fmtInt(duPt)}}</strong></td>
      <td>${{intervalStr}}</td>
      <td><span class="badge ${{bCls}}">${{t.badges[tr.qualifies_reported]}}</span></td>
      <td>${{tr.strongest_counterexample}}</td>
    </tr>`;
  }});
  h += '</tbody>';
  tbl.innerHTML = h;
}}

render();
</script>
</body>
</html>
"""
    out_path.write_text(html, encoding="utf-8")
    return out_path


def build_evidence_notes(rows: list[dict], transitions: list[dict]) -> str:
    lines = [
        "# HourlyMatch Primary Evidence & Verbatim Source Excerpts (2020–2025)",
        "",
        "## 1. Boundary & Denominator Audit Summary",
        "- **Target Metric Pair**:",
        "  - Electricity $E$: `Electricity consumption — Data centers` (MWh, rounded to nearest 100 MWh), excluding `Offices and other facilities`.",
        "  - Hourly CFE $p$: `CFE across Google data centers (hourly)` (%, whole integer), excluding `CFE across Google offices (hourly)` and company-wide `CFE across Google data centers and offices (hourly)`.",
        "- **Excluded Metrics**: 100% annual global renewable energy match (`Electricity procured from renewable sources = 100%` every year 2017–2025) and cumulative/annual contracted clean energy capacity (GW/MW).",
        "- **2020 Non-Comparability (Gap Enforced — Not Multiplied)**:",
        "  - In the 2021–2024 Environmental Reports, Google did not break out 2020 data center electricity MWh separately from company-wide electricity (`15,138,543` MWh).",
        "  - In the 2025 Environmental Report, Google reported 2020 `Data centers = 14,426,600` MWh, but its recalculation disclosure explicitly stated: *'We recalculated our 2021 \"CFE across Google data centers (hourly)\" metric to include CFE data from third-party data center consumption. CFE data from third-party data centers was already included in our previously reported 2022 and 2023 metrics.'* Thus 2020 CFE (`67%`) remains restricted to Google-owned and -operated data centers only.",
        "- **2021–2025 Alignment & Colocation Overhead Caveat**:",
        "  - Across 2021–2025, both $E_{\\text{DC}}$ and $p_{\\text{DC}}$ cover Jan 1–Dec 31, exclude offices, use load-weighted hourly regional matching, and include both Google-owned & -operated data centers and third-party/colocation data centers.",
        "  - **Colocation overhead nuance**: Per the FY2025 EY Independent Accountants' Review Report (p. 4, p. 5 Note 12, p. 7), Alphabet includes owned/operated DC electricity plus colocation **IT load** electricity in Scope 2 (`Data centers` MWh), while reclassifying colocation **overhead** electricity (cooling, lighting, security) where Google is a lessee into Scope 3 Category 8 (`Upstream leased assets`), restating 2021–2024 `Data centers` MWh downward by `188,500` to `314,100` MWh (`0.6%–1.3%`). Because the unassured CFE footnote does not specify whether third-party DC load in the CFE denominator includes colocation overhead, we verify all transitions on BOTH the 2026 restated series and the 2025 pre-reclassification series.",
        "",
        "## 2. Adjacent-Year Verification Table (2026 Latest Restated Vintage)",
        "",
    ]
    for tr in transitions:
        lines.append(
            f"- **{tr['pair']}** | comparable=`{tr['comparable']}` | "
            f"dCFE=`{tr['dp_reported_pp']:+d} pp` (interval `{tr['dp_interval_pp']}`) | "
            f"dUnmatched point=`{tr['du_point_mwh']}` MWh | "
            f"rounding min/max=`[{tr['du_min_mwh']}, {tr['du_max_mwh']}]` | "
            f"verdict=`{tr['qualifies_reported']}` | flip=`{tr['precision_can_flip']}`"
        )
        lines.append(f"  - Detail: {tr['strongest_counterexample']}")
    lines.append("")
    lines.append("## 3. Primary Source Ledger")
    for s in SOURCES:
        lines.append(
            f"- **{s['source_id']}** ({s['published_date']}): *{s['document_title']}* — {s['table_or_section']} ({s['pages']}) | URL: {s['url']}"
        )
        lines.append(f"  - Verbatim values: {s['original_values_verbatim']}")
    return "\n".join(lines) + "\n"


def write_evidence_zip(rows: list[dict], transitions: list[dict]) -> Path:
    zip_path = BASE_DIR / "HourlyMatch-evidence.zip"
    evidence_md = build_evidence_notes(rows, transitions)
    audit_json = json.dumps(
        {
            "study": "HourlyMatch (Google Global Data Center 24/7 Hourly CFE Audit)",
            "years_evaluated": [r["year"] for r in rows],
            "qualifying_pairs_unambiguous": [
                t["pair"] for t in transitions if t["qualifies_reported"] == "YES"
            ],
            "precision_sensitive_pairs": [
                t["pair"]
                for t in transitions
                if t["precision_can_flip"].startswith("YES")
            ],
            "incomparable_pairs": [
                t["pair"] for t in transitions if t["comparable"] == "NO"
            ],
            "rows": rows,
            "transitions": transitions,
            "sources": SOURCES,
        },
        indent=2,
        ensure_ascii=False,
    )

    bundled_files = [
        "hourlymatch.csv",
        "sources.csv",
        "HourlyMatch.html",
        "build_hourlymatch.py",
        "README.md",
        "README.zh-CN.md",
    ]
    checksums = []
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in bundled_files:
            p = BASE_DIR / rel
            if p.exists():
                data = p.read_bytes()
                sha = hashlib.sha256(data).hexdigest()
                checksums.append(f"{sha}  {rel}")
                zf.writestr(rel, data)

        ev_bytes = evidence_md.encode("utf-8")
        checksums.append(f"{hashlib.sha256(ev_bytes).hexdigest()}  evidence_notes.md")
        zf.writestr("evidence_notes.md", ev_bytes)

        aj_bytes = audit_json.encode("utf-8")
        checksums.append(f"{hashlib.sha256(aj_bytes).hexdigest()}  methodology_audit.json")
        zf.writestr("methodology_audit.json", aj_bytes)

        sums_bytes = ("\n".join(checksums) + "\n").encode("utf-8")
        zf.writestr("SHA256SUMS.txt", sums_bytes)
    return zip_path


def self_check(rows: list[dict], transitions: list[dict]) -> None:
    by_year = {r["year"]: r for r in rows}
    # 1. 2020 must NOT be multiplied
    assert by_year[2020]["comparable_for_product"] == "NO"
    assert by_year[2020]["unmatched_mwh_point"] is None

    # 2. Verify exact point math for 2021-2025
    expected_unmatched = {
        2021: 17429800 * 0.35,  # 6,100,430
        2022: 20616500 * 0.36,  # 7,421,940
        2023: 23980800 * 0.36,  # 8,633,088
        2024: 30637100 * 0.34,  # 10,416,614
        2025: 42415800 * 0.35,  # 14,845,530
    }
    for yr, val in expected_unmatched.items():
        got = by_year[yr]["unmatched_mwh_point"]
        assert abs(got - val) < 1e-6, f"Mismatch for {yr}: {got} vs {val}"

    # 3. Verify 2023->2024 is the sole unambiguous qualifying pair and non-flippable
    t_map = {t["pair"]: t for t in transitions}
    t2324 = t_map["2023->2024"]
    assert t2324["qualifies_reported"] == "YES"
    assert t2324["precision_can_flip"] == "NO"
    assert abs(t2324["du_point_mwh"] - 1783526.0) < 1e-6
    assert t2324["du_min_mwh"] > 1500000.0  # +1,510,401.50 MWh
    assert t2324["du_2025_vintage_min_mwh"] > 1450000.0  # +1,458,902.50 MWh

    # 4. Verify 2022->2023 is flagged as precision-sensitive on CFE sign
    t2223 = t_map["2022->2023"]
    assert t2223["qualifies_reported"] == "NO_FLAT_REPORTED_CFE"
    assert t2223["precision_can_flip"] == "YES_ON_CFE_SIGN"
    assert t2223["du_min_mwh"] > 980000.0  # +988,125.50 MWh


def main() -> None:
    rows, transitions = build_dataset()
    self_check(rows, transitions)
    csv_path = write_hourlymatch_csv(rows, transitions)
    src_path = write_sources_csv()
    html_path = write_html(rows, transitions)
    zip_path = write_evidence_zip(rows, transitions)
    print(f"Verified & wrote {csv_path.name} ({len(rows)} rows)")
    print(f"Verified & wrote {src_path.name} ({len(SOURCES)} sources)")
    print(f"Verified & wrote {html_path.name} ({html_path.stat().st_size:,} bytes)")
    print(f"Verified & wrote {zip_path.name} ({zip_path.stat().st_size:,} bytes)")
    for t in transitions:
        print(
            f"  {t['pair']}: comp={t['comparable']} dCFE={t['dp_reported_pp']:+d}pp "
            f"dU_pt={t['du_point_mwh']} dU_min={t['du_min_mwh']} "
            f"verdict={t['qualifies_reported']} flip={t['precision_can_flip']}"
        )


if __name__ == "__main__":
    main()
