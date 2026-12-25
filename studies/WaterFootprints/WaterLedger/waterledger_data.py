#!/usr/bin/env python3
"""Offline data builder and arithmetic audit for WaterLedger (Google Data Center Water 2023-2025).

Uses only Python 3 standard library modules. Operates strictly inside dispatch/waterledger.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

GALLONS_TO_MEGALITERS = 3.785411784  # 1 million US gallons = 3.785411784 megaliters (ML)

WATER_SITES_COLUMNS = [
    "entity",
    "site_id",
    "site_name_raw",
    "region_group",
    "year",
    "water_consumption_orig",
    "orig_unit",
    "water_consumption_ml",
    "potable_withdrawal_orig",
    "non_potable_withdrawal_orig",
    "reclaimed_withdrawal_orig",
    "water_source_class",
    "withdrawal_orig",
    "discharge_orig",
    "row_type",
    "report_edition",
    "table_header",
    "page_locator",
    "url",
    "notes",
]

CHANGES_COLUMNS = [
    "site_id",
    "site_name",
    "region_group",
    "match_group_24_25",
    "water_source_class_2025",
    "cons_2023_mgal",
    "cons_2024_mgal",
    "cons_2025_mgal",
    "delta_24_25_mgal",
    "delta_24_25_ml",
    "pct_change_24_25",
    "direction_24_25",
    "pos_rank_24_25",
    "share_of_matched_pos_gain_pct",
    "share_of_official_dc_net_change_pct",
    "delta_23_25_mgal",
    "pct_change_23_25",
    "notes",
]

SOURCES_COLUMNS = [
    "source_id",
    "report_edition",
    "published_date",
    "data_year_covered",
    "table_or_schedule",
    "page_locator",
    "orig_unit_and_rounding",
    "url",
    "verification_notes",
]

REGION_MAP = {
    "Ashburn, VA": "US - Virginia",
    "Berkeley County, SC": "US - South Carolina",
    "Bristow, VA": "US - Virginia",
    "Council Bluffs, IA": "US - Midwest (IA/NE)",
    "The Dalles, OR": "US - West (OR/NV/AZ)",
    "Douglas County, GA": "US - Southeast",
    "Dublin, Ireland": "Europe",
    "Eemshaven, Netherlands": "Europe",
    "Frankfurt, Germany": "Europe",
    "Fredericia, Denmark": "Europe",
    "Hamina, Finland": "Europe",
    "Hanau, Germany": "Europe",
    "Henderson, NV": "US - West (OR/NV/AZ)",
    "Inzai, Japan": "Asia-Pacific",
    "Jackson County, AL": "US - Southeast",
    "Lancaster, OH": "US - Ohio/Indiana",
    "Leesburg, VA": "US - Virginia",
    "Lenoir, NC": "US - Southeast",
    "Lockbourne, OH": "US - Ohio/Indiana",
    "Mayes County, OK": "US - South Central (OK/TX)",
    "Mesa, AZ": "US - West (OR/NV/AZ)",
    "Middenmeer, Netherlands": "Europe",
    "Midlothian, TX": "US - South Central (OK/TX)",
    "Montgomery County, TN": "US - Southeast",
    "Montreal, Canada": "Americas (Ex-US)",
    "New Albany, OH": "US - Ohio/Indiana",
    "New Haven, IN": "US - Ohio/Indiana",
    "Omaha, NE": "US - Midwest (IA/NE)",
    "Papillion, NE": "US - Midwest (IA/NE)",
    "Pflugerville, TX": "US - South Central (OK/TX)",
    "Phoenix, AZ": "US - West (OR/NV/AZ)",
    "Quilicura, Chile": "Americas (Ex-US)",
    "Red Oak, TX": "US - South Central (OK/TX)",
    "San Bernardo, Chile": "Americas (Ex-US)",
    "St. Ghislain, Belgium": "Europe",
    "Sterling, VA": "US - Virginia",
    "Storey County, NV": "US - West (OR/NV/AZ)",
    "Sydney, Australia": "Asia-Pacific",
    "Wilmer, TX": "US - South Central (OK/TX)",
    "Winschoten, Netherlands": "Europe",
}

# Verbatim 2025 named site data: (canonical_name, raw_name_in_2026_report, withdrawal, discharge, consumption, potable_w, nonpot_w, reclaimed_w, note)
# Cross-checked 100% between Google 2026 Environmental Report (pp. 96-97) and FY2025 EY Review Report (pp. 9-10)
SITES_2025 = [
    ("Ashburn, VA", "Ashburn, VA", 76.5, 23.3, 53.2, 76.5, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Berkeley County, SC", "Berkeley County, SC", 988.5, 86.8, 901.7, 988.5, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Bristow, VA", "Bristow, VA", 359.6, 92.0, 267.6, 359.6, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Council Bluffs, IA", "Council Bluffs, IA", 1746.4, 400.4, 1346.0, 1746.4, 0.0, 0.0, "Largest single campus in 2025 (1,346.0 Mgal); 100% potable withdrawal."),
    ("The Dalles, OR", "The Dalles, OR", 654.3, 185.3, 469.0, 654.3, 0.0, 0.0, "100% potable withdrawal; also cited on Report p. 35 (469 million gallons)."),
    ("Douglas County, GA", "Douglas County, GA", 440.6, 73.5, 367.1, 46.3, 0.0, 394.3, "Mixed withdrawal: 46.3 Mgal potable + 394.3 Mgal reclaimed wastewater (consumption not split by source)."),
    ("Dublin, Ireland", "Dublin, Ireland", 0.5, 0.4, 0.1, 0.5, 0.0, 0.0, "Endnote 226: air-cooled facility; 100% potable withdrawal."),
    ("Eemshaven, Netherlands", "Eemshaven, Netherlands", 532.2, 126.5, 405.7, 3.6, 528.6, 0.0, "Mixed withdrawal: 3.6 Mgal potable + 528.6 Mgal non-potable industrial water (Endnote 227; consumption not split)."),
    ("Frankfurt, Germany", "Frankfurt, Germany", 1.2, 1.0, 0.2, 1.2, 0.0, 0.0, "Air-cooled facility; 100% potable withdrawal."),
    ("Fredericia, Denmark", "Fredericia, Denmark", 88.8, 17.0, 71.8, 88.8, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Hamina, Finland", "Hamina, Finland", 4.3, 3.9, 0.4, 4.3, 0.0, 0.0, "Freshwater/potable use only; seawater used for once-through cooling and returned to sea is excluded per Note 11."),
    ("Hanau, Germany", "Hanau, Germany", 3.4, 1.5, 1.9, 3.4, 0.0, 0.0, "Air-cooled facility; 100% potable withdrawal."),
    ("Henderson, NV", "Henderson, NV", 401.7, 162.3, 239.4, 401.7, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Inzai, Japan", "Inzai, Japan", 94.6, 21.4, 73.2, 94.6, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Jackson County, AL", "Jackson County, AL", 191.0, 17.4, 173.6, 191.0, 0.0, 0.0, "100% potable withdrawal; YoY consumption DECLINED (-9.2 Mgal vs 2024)."),
    ("Lancaster, OH", "Lancaster, OH", 307.1, 171.3, 135.8, 307.1, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Leesburg, VA", "Leesburg, VA", 238.1, 47.4, 190.7, 238.1, 0.0, 0.0, "100% potable withdrawal; YoY consumption DECLINED (-0.9 Mgal vs 2024)."),
    ("Lenoir, NC", "Lenoir, NC", 378.3, 34.0, 344.3, 378.3, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Lockbourne, OH", "Lockbourne, OH", 460.8, 101.3, 359.5, 460.8, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Mayes County, OK", "Mayes County, OK", 1396.7, 315.3, 1081.4, 1396.7, 0.0, 0.0, "Second largest campus in 2025 (1,081.4 Mgal); 100% potable withdrawal."),
    ("Mesa, AZ", "Mesa, AZ", 19.4, 9.7, 9.7, 19.4, 0.0, 0.0, "Newly itemized in 2025 table (not separately listed in 2024; 2024 left blank, not 0)."),
    ("Middenmeer, Netherlands", "Middenmeer, Netherlands", 13.6, 4.3, 9.3, 13.6, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Midlothian, TX", "Midlothian, TX", 263.6, 43.4, 220.2, 263.6, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Montgomery County, TN", "Montgomery County, TN", 499.5, 74.8, 424.7, 499.5, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Montreal, Canada", "Montreal, Canada", 0.3, 0.2, 0.1, 0.3, 0.0, 0.0, "Air-cooled facility; 100% potable withdrawal."),
    ("New Albany, OH", "New Albany, OH", 1008.1, 172.4, 835.7, 1008.1, 0.0, 0.0, "Largest YoY consumption increase (+483.0 Mgal vs 2024); 100% potable withdrawal."),
    ("New Haven, IN", "New Haven, IN", 62.2, 24.4, 37.8, 62.2, 0.0, 0.0, "Newly itemized in 2025 table (not separately listed in 2024; 2024 left blank, not 0)."),
    ("Omaha, NE", "Omaha, NE", 241.8, 57.9, 183.9, 241.8, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Papillion, NE", "Papillion, NE", 677.8, 129.6, 548.2, 677.8, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Pflugerville, TX", "Pflugerville, TX", 0.4, 0.3, 0.1, 0.4, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Phoenix, AZ", "Phoenix, AZ", 0.5, 0.4, 0.1, 0.5, 0.0, 0.0, "Air-cooled design; 100% potable withdrawal."),
    ("Quilicura, Chile", "Quilicura, Chile", 278.2, 135.2, 143.0, 278.2, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Red Oak, TX", "Red Oak, TX (EY Schedule typo: Read Oak, TX)", 67.0, 16.6, 50.4, 67.0, 0.0, 0.0, "Newly itemized in 2025; spelled 'Red Oak, TX' in 2026 Report p. 97 vs 'Read Oak, TX' in FY2025 EY Schedule p. 10."),
    ("San Bernardo, Chile", "San Bernardo, Chile", 0.9, 0.8, 0.1, 0.9, 0.0, 0.0, "Air-cooled facility (Endnote 231); 100% potable withdrawal."),
    ("St. Ghislain, Belgium", "St. Ghislain, Belgium", 714.4, 263.6, 450.8, 27.6, 686.8, 0.0, "Mixed withdrawal: 27.6 Mgal potable + 686.8 Mgal non-potable canal/industrial water (Endnote 232)."),
    ("Sterling, VA", "Sterling, VA", 258.4, 58.6, 199.8, 258.4, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Storey County, NV", "Storey County, NV", 66.7, 60.0, 6.7, 66.7, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Sydney, Australia", "Sydney, Australia", 1.4, 1.2, 0.2, 1.4, 0.0, 0.0, "Air-cooled facility; 100% potable withdrawal."),
    ("Wilmer, TX", "Wilmer, TX", 2.6, 2.3, 0.3, 2.6, 0.0, 0.0, "100% potable withdrawal per Endnote 224."),
    ("Winschoten, Netherlands", "Winschoten, Netherlands", 0.1, 0.05, 0.05, 0.1, 0.0, 0.0, "Newly itemized in 2025 (<50,000 gal threshold rounded to hundredth: 0.05 Mgal)."),
]

# Verbatim 2024 named site data from Google 2025 Environmental Report (Water use by data center location & EY FY2024 Schedule)
SITES_2024 = [
    ("Ashburn, VA", "Ashburn, VA", 59.5, 3.5, 56.0, 59.5, None, None, "100% potable withdrawal."),
    ("Berkeley County, SC", "Berkeley County, SC", 853.8, 77.3, 776.5, 853.8, None, None, "100% potable withdrawal."),
    ("Bristow, VA", "Bristow, VA", 105.7, 21.3, 84.4, 105.7, None, None, "First itemized in 2024 table; 100% potable withdrawal."),
    ("Council Bluffs, IA", "Council Bluffs, IA", 1410.3, 400.1, 1010.2, 1410.3, None, None, "Largest single campus in 2024 (1,010.2 Mgal); 100% potable withdrawal."),
    ("The Dalles, OR", "The Dalles, OR", 461.1, 99.7, 361.4, 461.1, None, None, "100% potable withdrawal."),
    ("Douglas County, GA", "Douglas County, GA", 444.1, 77.2, 366.9, 7.4, 0.0, 436.7, "Mixed withdrawal: 7.4 Mgal potable + 436.7 Mgal reclaimed wastewater."),
    ("Dublin, Ireland", "Dublin, Ireland", 0.9, 0.8, 0.1, 0.9, None, None, "Air-cooled facility; 100% potable withdrawal."),
    ("Eemshaven, Netherlands", "Eemshaven, Netherlands", 416.9, 86.9, 330.0, 2.9, 414.0, 0.0, "Mixed withdrawal: 2.9 Mgal potable + 414.0 Mgal non-potable water."),
    ("Frankfurt, Germany", "Frankfurt, Germany", 2.3, 1.8, 0.5, 2.3, None, None, "Air-cooled facility; 100% potable withdrawal."),
    ("Fredericia, Denmark", "Fredericia, Denmark", 48.4, 10.6, 37.8, 48.4, None, None, "100% potable withdrawal."),
    ("Hamina, Finland", "Hamina, Finland", 3.0, 2.7, 0.3, 3.0, None, None, "Freshwater/potable only; once-through seawater cooling excluded."),
    ("Hanau, Germany", "Hanau, Germany", 1.2, 0.6, 0.6, 1.2, None, None, "First itemized in 2024; 100% potable withdrawal."),
    ("Henderson, NV", "Henderson, NV", 359.9, 152.5, 207.4, 359.9, None, None, "100% potable withdrawal."),
    ("Inzai, Japan", "Inzai, Japan", 26.0, 7.8, 18.2, 26.0, None, None, "100% potable withdrawal."),
    ("Jackson County, AL", "Jackson County, AL", 201.6, 18.8, 182.8, 201.6, None, None, "100% potable withdrawal."),
    ("Lancaster, OH", "Lancaster, OH", 207.4, 106.3, 101.1, 207.4, None, None, "100% potable withdrawal."),
    ("Leesburg, VA", "Leesburg, VA", 246.7, 55.1, 191.6, 246.7, None, None, "100% potable withdrawal."),
    ("Lenoir, NC", "Lenoir, NC", 351.7, 23.9, 327.8, 351.7, None, None, "100% potable withdrawal."),
    ("Lockbourne, OH", "Lockbourne, OH", 177.3, 34.0, 143.3, 177.3, None, None, "100% potable withdrawal."),
    ("Mayes County, OK", "Mayes County, OK", 1108.3, 275.1, 833.2, 1108.3, None, None, "Second largest campus in 2024 (833.2 Mgal); 100% potable withdrawal."),
    ("Middenmeer, Netherlands", "Middenmeer, Netherlands", 9.3, 2.8, 6.5, 9.3, None, None, "100% potable withdrawal."),
    ("Midlothian, TX", "Midlothian, TX", 221.0, 38.7, 182.3, 221.0, None, None, "100% potable withdrawal."),
    ("Montgomery County, TN", "Montgomery County, TN", 387.9, 66.1, 321.8, 387.9, None, None, "100% potable withdrawal."),
    ("Montreal, Canada", "Montreal, Canada", 0.6, 0.5, 0.1, 0.6, None, None, "Air-cooled facility; 100% potable withdrawal."),
    ("New Albany, OH", "New Albany, OH", 405.3, 52.6, 352.7, 405.3, None, None, "100% potable withdrawal."),
    ("Omaha, NE", "Omaha, NE", 44.3, 12.2, 32.1, 44.3, None, None, "First itemized in 2024; 100% potable withdrawal."),
    ("Papillion, NE", "Papillion, NE", 532.3, 115.4, 416.9, 532.3, None, None, "100% potable withdrawal."),
    ("Pflugerville, TX", "Pflugerville, TX", 0.1, 0.1, 0.01, 0.1, None, None, "First itemized in 2024 (<50k gal rounded to hundredth)."),
    ("Phoenix, AZ", "Phoenix, AZ", 0.2, 0.2, 0.03, 0.2, None, None, "First itemized in 2024 (<50k gal rounded to hundredth)."),
    ("Quilicura, Chile", "Quilicura, Chile", 219.0, 97.2, 121.8, 219.0, None, None, "100% potable withdrawal."),
    ("San Bernardo, Chile", "San Bernardo, Chile", 0.3, 0.3, 0.03, 0.3, None, None, "First itemized in 2024 (<50k gal rounded to hundredth)."),
    ("St. Ghislain, Belgium", "St. Ghislain, Belgium", 511.7, 118.4, 393.3, None, None, None, "Mixed potable and non-potable canal/industrial water withdrawal (511.7 Mgal total; split not sub-itemized in EY table)."),
    ("Sterling, VA", "Sterling, VA", 201.2, 43.0, 158.2, 201.2, None, None, "100% potable withdrawal."),
    ("Storey County, NV", "Storey County, NV", 14.9, 13.4, 1.5, 14.9, None, None, "100% potable withdrawal."),
    ("Sydney, Australia", "Sydney, Australia", 1.0, 0.9, 0.1, 1.0, None, None, "Air-cooled facility; 100% potable withdrawal."),
    ("Wilmer, TX", "Wilmer, TX", 1.9, 1.7, 0.2, 1.9, None, None, "First itemized in 2024; 100% potable withdrawal."),
]

# Verbatim 2023 named site data from Google 2024 Environmental Report (for 2023-2025 sensitivity analysis)
SITES_2023 = [
    ("Ashburn, VA", "Ashburn, VA", 57.9, 3.3, 54.6, 57.9, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Berkeley County, SC", "Berkeley County, SC", 847.2, 83.8, 763.4, 847.2, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Council Bluffs, IA", "Council Bluffs, IA", 1334.9, 354.8, 980.1, 1334.9, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("The Dalles, OR", "The Dalles, OR", 383.7, 81.3, 302.4, 383.7, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Douglas County, GA", "Douglas County, GA", 418.8, 73.2, 345.6, 34.5, 0.0, 384.3, "2023 mixed withdrawal: 34.5 potable + 384.3 reclaimed wastewater."),
    ("Dublin, Ireland", "Dublin, Ireland", 0.6, 0.5, 0.1, 0.6, 0.0, 0.0, "2023 sensitivity benchmark; air-cooled."),
    ("Eemshaven, Netherlands", "Eemshaven, Netherlands", 296.4, 64.4, 232.0, 2.1, 294.3, 0.0, "2023 mixed withdrawal: 2.1 potable + 294.3 non-potable."),
    ("Frankfurt, Germany", "Frankfurt, Germany", 2.2, 1.8, 0.4, 2.2, 0.0, 0.0, "2023 sensitivity benchmark; air-cooled."),
    ("Fredericia, Denmark", "Fredericia, Denmark", 27.0, 6.3, 20.7, 27.0, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Hamina, Finland", "Hamina, Finland", 3.0, 2.7, 0.3, 3.0, 0.0, 0.0, "2023 sensitivity benchmark; freshwater only."),
    ("Henderson, NV", "Henderson, NV", 273.8, 115.0, 158.8, 273.8, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Inzai, Japan", "Inzai, Japan", 11.2, 4.4, 6.8, 11.2, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Jackson County, AL", "Jackson County, AL", 159.8, 17.6, 142.2, 159.8, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Lancaster, OH", "Lancaster, OH", 15.4, 7.7, 7.7, 15.4, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Leesburg, VA", "Leesburg, VA", 246.8, 73.6, 173.2, 246.8, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Lenoir, NC", "Lenoir, NC", 358.1, 21.3, 336.8, 358.1, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Lockbourne, OH", "Lockbourne, OH", 31.8, 8.5, 23.3, 31.8, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Mayes County, OK", "Mayes County, OK", 1037.1, 222.0, 815.1, 1037.1, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Middenmeer, Netherlands", "Middenmeer, Netherlands", 7.1, 2.1, 5.0, 7.1, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Midlothian, TX", "Midlothian, TX", 164.3, 28.5, 135.8, 164.3, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Montgomery County, TN", "Montgomery County, TN", 342.0, 53.4, 288.6, 342.0, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Montreal, Canada", "Montreal, Canada", 0.04, 0.03, 0.01, 0.04, 0.0, 0.0, "2023 sensitivity benchmark; air-cooled."),
    ("New Albany, OH", "New Albany, OH", 152.0, 24.9, 127.1, 152.0, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Papillion, NE", "Papillion, NE", 164.2, 29.5, 134.7, 164.2, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Quilicura, Chile", "Quilicura, Chile", 190.7, 85.5, 105.2, 190.7, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("St. Ghislain, Belgium", "St. Ghislain, Belgium", 348.9, 104.7, 244.2, 22.3, 326.6, 0.0, "2023 mixed withdrawal: 22.3 potable + 326.6 non-potable."),
    ("Sterling, VA", "Sterling, VA", 81.0, 25.4, 55.6, 81.0, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Storey County, NV", "Storey County, NV", 1.9, 1.7, 0.2, 1.9, 0.0, 0.0, "2023 sensitivity benchmark; 100% potable."),
    ("Sydney, Australia", "Sydney, Australia", 0.9, 0.8, 0.1, 0.9, 0.0, 0.0, "2023 sensitivity benchmark; air-cooled."),
]


def _fmt(v: float | int | None, dec: int | None = None) -> str:
    if v is None:
        return ""
    if isinstance(v, int):
        return str(v)
    if dec is not None:
        return f"{v:.{dec}f}"
    # Preserve exact 2 decimals for <0.1 values like 0.05, 0.01, 0.03; otherwise 1 decimal
    if abs(v * 10 - round(v * 10)) > 1e-6:
        return f"{v:.2f}"
    return f"{v:.1f}"


def _source_class(canon: str) -> str:
    if canon == "Douglas County, GA":
        return "mixed_potable_and_reclaimed"
    if canon in {"Eemshaven, Netherlands", "St. Ghislain, Belgium"}:
        return "mixed_potable_and_non_potable"
    return "potable_only"


def build_sources_rows() -> list[dict[str, str]]:
    return [
        {
            "source_id": "WL-SRC-1",
            "report_edition": "Google 2026 Environmental Report",
            "published_date": "2026-06-30",
            "data_year_covered": "CY2025 site-level & DC/office split; CY2021-CY2025 global operational water",
            "table_or_schedule": "Detailed disclosures: Environmental data — Water; Water use by data centers and offices (2025); Water use by data center location (2025); Endnotes 14, 78, 180, 224-232",
            "page_locator": "pp. 35-37, 95-97, 112-118",
            "orig_unit_and_rounding": "Million gallons (global rounded to nearest 1 Mgal; site-level nearest 0.1 Mgal, or nearest 0.01 Mgal under 50,000 gal)",
            "url": "https://sustainability.google/files/google-2026-environmental-report.pdf",
            "verification_notes": "Primary source for 2025 site-level water consumption (40 named sites + Other 919.2 = 10,523 Mgal DC total), potable/non-potable/reclaimed withdrawal sub-rows, and 2021-2025 global operational consumption (4,562 -> 5,565 -> 6,352 -> 8,135 -> 10,869 Mgal, confirming zero restatement to 2024 total consumption 8,135 Mgal).",
        },
        {
            "source_id": "WL-SRC-2",
            "report_edition": "Alphabet Inc. FY2025 Independent Accountants' Review Report (Ernst & Young LLP)",
            "published_date": "2026-06-22",
            "data_year_covered": "CY2025 (2025-01-01 to 2025-12-31)",
            "table_or_schedule": "Appendix A: Global Operational Water Use (p. 4); Alphabet's Schedule of Water Use by Data Centers and Offices (p. 9); Alphabet's Schedule of Water Use by Data Center Location (p. 10 & Note 20)",
            "page_locator": "pp. 4, 9-10",
            "orig_unit_and_rounding": "Million gallons (global nearest 1 Mgal; site-level nearest 0.1 Mgal, or 0.01 Mgal if <50,000 gal)",
            "url": "https://sustainability.google/files/alphabet-fy2025-environmental-indicators-assurance-letter/",
            "verification_notes": "EY limited-assurance schedule cross-verifying every 2025 site's withdrawal, discharge, and consumption (notes typo 'Read Oak, TX' on p. 10 vs 'Red Oak, TX' in 2026 Environmental Report p. 97).",
        },
        {
            "source_id": "WL-SRC-3",
            "report_edition": "Google 2025 Environmental Report (including FY2024 EY Independent Accountants' Review Report)",
            "published_date": "2025-06-16",
            "data_year_covered": "CY2024 site-level & DC/office split; CY2020-CY2024 global operational water",
            "table_or_schedule": "Appendix: Environmental data — Water use by data centers and offices (2024) & Water use by data center location (2024); EY Schedule of Water Use by Data Center Location (CY2024)",
            "page_locator": "Environmental data Water tables (pp. 99-103) & EY Review Appendix A (Note 18); official landing page + verified PDF copy from report_urls.csv",
            "orig_unit_and_rounding": "Million gallons (global nearest 1 Mgal; site-level nearest 0.1 Mgal, or 0.01 Mgal if <50,000 gal)",
            "url": "https://sustainability.google/reports/google-2025-environmental-report/",
            "verification_notes": "Primary source for 2024 site-level water consumption (36 named sites = 7,017.67 Mgal + Other 768.9 Mgal = 7,786.57 -> 7,787 Mgal official DC total; Offices = 348; Global Total = 8,135 Mgal). Notes EY Schedule printed transposed '786.9' on Other row while main report table printed '768.9' (= 828.9 - 60.0).",
        },
        {
            "source_id": "WL-SRC-4",
            "report_edition": "Google 2024 Environmental Report",
            "published_date": "2024-07-02",
            "data_year_covered": "CY2023 site-level & DC total (sensitivity benchmark)",
            "table_or_schedule": "Appendix: Environmental data — Water use by data center location (2023)",
            "page_locator": "Appendix Environmental data Water tables (pp. 74-77); official landing page + verified PDF copy from report_urls.csv",
            "orig_unit_and_rounding": "Million gallons (nearest 0.1 Mgal, or 0.01 Mgal if <50,000 gal)",
            "url": "https://sustainability.google/reports/google-2024-environmental-report/",
            "verification_notes": "Sensitivity benchmark for 2023 site-level water consumption (29 named sites = 5,460.01 Mgal + Other 640.6 Mgal = 6,100.61 -> 6,100.6 Mgal official DC total).",
        },
    ]


def build_water_sites_and_changes(base_dir: Path) -> dict[str, object]:
    rows: list[dict[str, str]] = []

    def add_year_block(
        year: int,
        site_tuples: list[tuple],
        other_row: tuple,
        dc_total_row: tuple,
        office_row: tuple | None,
        global_row: tuple,
        edition: str,
        t_header: str,
        p_loc: str,
        url: str,
    ) -> None:
        for canon, raw_name, w, d, c, pw, npw, rw, note in site_tuples:
            rows.append(
                {
                    "entity": "Google (Alphabet Inc.)",
                    "site_id": canon,
                    "site_name_raw": raw_name,
                    "region_group": REGION_MAP[canon],
                    "year": str(year),
                    "water_consumption_orig": _fmt(c),
                    "orig_unit": "million gallons",
                    "water_consumption_ml": f"{c * GALLONS_TO_MEGALITERS:.3f}",
                    "potable_withdrawal_orig": _fmt(pw),
                    "non_potable_withdrawal_orig": _fmt(npw),
                    "reclaimed_withdrawal_orig": _fmt(rw),
                    "water_source_class": _source_class(canon),
                    "withdrawal_orig": _fmt(w),
                    "discharge_orig": _fmt(d),
                    "row_type": "named_campus",
                    "report_edition": edition,
                    "table_header": t_header,
                    "page_locator": p_loc,
                    "url": url,
                    "notes": note,
                }
            )

        # Unallocated 'Other data center locations'
        ow, od, oc, opw, onpw, orw, onote = other_row
        rows.append(
            {
                "entity": "Google (Alphabet Inc.)",
                "site_id": "OTHER_DC_LOCATIONS",
                "site_name_raw": "Other data center locations",
                "region_group": "Unallocated multi-site pool",
                "year": str(year),
                "water_consumption_orig": _fmt(oc),
                "orig_unit": "million gallons",
                "water_consumption_ml": f"{oc * GALLONS_TO_MEGALITERS:.3f}",
                "potable_withdrawal_orig": _fmt(opw),
                "non_potable_withdrawal_orig": _fmt(onpw),
                "reclaimed_withdrawal_orig": _fmt(orw),
                "water_source_class": "mixed_potable_nonpotable_reclaimed",
                "withdrawal_orig": _fmt(ow),
                "discharge_orig": _fmt(od),
                "row_type": "other_unallocated_dc",
                "report_edition": edition,
                "table_header": t_header,
                "page_locator": p_loc,
                "url": url,
                "notes": onote,
            }
        )

        # Official Data centers total
        dw, dd, dc_c, dpw, dnpw, drw, dnote = dc_total_row
        rows.append(
            {
                "entity": "Google (Alphabet Inc.)",
                "site_id": "OFFICIAL_DC_TOTAL",
                "site_name_raw": "Data centers total",
                "region_group": "Global Data Centers",
                "year": str(year),
                "water_consumption_orig": _fmt(dc_c),
                "orig_unit": "million gallons",
                "water_consumption_ml": f"{dc_c * GALLONS_TO_MEGALITERS:.3f}",
                "potable_withdrawal_orig": _fmt(dpw),
                "non_potable_withdrawal_orig": _fmt(dnpw),
                "reclaimed_withdrawal_orig": _fmt(drw),
                "water_source_class": "all_dc_sources",
                "withdrawal_orig": _fmt(dw),
                "discharge_orig": _fmt(dd),
                "row_type": "official_dc_total",
                "report_edition": edition,
                "table_header": t_header,
                "page_locator": p_loc,
                "url": url,
                "notes": dnote,
            }
        )

        if office_row is not None:
            fw, fd, fc, fnote = office_row
            rows.append(
                {
                    "entity": "Google (Alphabet Inc.)",
                    "site_id": "OFFICES_AND_OTHER",
                    "site_name_raw": "Offices and other facilities",
                    "region_group": "Global Offices (Excluded from DC analysis)",
                    "year": str(year),
                    "water_consumption_orig": _fmt(fc),
                    "orig_unit": "million gallons",
                    "water_consumption_ml": f"{fc * GALLONS_TO_MEGALITERS:.3f}",
                    "potable_withdrawal_orig": "",
                    "non_potable_withdrawal_orig": "",
                    "reclaimed_withdrawal_orig": "",
                    "water_source_class": "offices_excluded",
                    "withdrawal_orig": _fmt(fw),
                    "discharge_orig": _fmt(fd),
                    "row_type": "official_offices_excluded",
                    "report_edition": edition,
                    "table_header": "Water use by data centers and offices",
                    "page_locator": p_loc,
                    "url": url,
                    "notes": fnote,
                }
            )

        gw, gd, gc, gnote = global_row
        rows.append(
            {
                "entity": "Google (Alphabet Inc.)",
                "site_id": "OFFICIAL_GLOBAL_OPERATIONAL_TOTAL",
                "site_name_raw": "Global operational water total (DCs + Offices)",
                "region_group": "Global Corporate Total (Reference Only)",
                "year": str(year),
                "water_consumption_orig": _fmt(gc),
                "orig_unit": "million gallons",
                "water_consumption_ml": f"{gc * GALLONS_TO_MEGALITERS:.3f}",
                "potable_withdrawal_orig": "",
                "non_potable_withdrawal_orig": "",
                "reclaimed_withdrawal_orig": "",
                "water_source_class": "corporate_total_reference",
                "withdrawal_orig": _fmt(gw) if gw is not None else "",
                "discharge_orig": _fmt(gd) if gd is not None else "",
                "row_type": "official_corporate_total_reference",
                "report_edition": edition,
                "table_header": "Environmental data — Water",
                "page_locator": p_loc,
                "url": url,
                "notes": gnote,
            }
        )

    # Populate 2023 (Sensitivity benchmark from 2024 Report)
    add_year_block(
        year=2023,
        site_tuples=SITES_2023,
        other_row=(698.5, 57.9, 640.6, 31.1, 296.6, 370.8, "Unallocated smaller/non-itemized DC locations (2023)."),
        dc_total_row=(7657.2, 1556.6, 6100.6, 5984.6, 917.5, 755.1, "Official 2023 Data centers total (6,100.6 Mgal consumption)."),
        office_row=None,
        global_row=(8653, 2301, 6352, "Official 2023 global operational water total (confirmed unchanged at 6,352 Mgal consumption in 2026 Report p. 95)."),
        edition="Google 2024 Environmental Report (2024-07-02)",
        t_header="Water use by data center location (2023)",
        p_loc="Appendix: Environmental data — Water (pp. 74-77)",
        url="https://sustainability.google/reports/google-2024-environmental-report/",
    )

    # Populate 2024 (Primary baseline from 2025 Report)
    add_year_block(
        year=2024,
        site_tuples=SITES_2024,
        other_row=(
            828.9,
            60.0,
            768.9,
            10.7,
            377.9,
            440.3,
            "Main Environmental Data table prints 768.9 Mgal (= 828.9 - 60.0); EY Schedule at back of 2025 Report prints digit-transposed '786.9' while keeping 828.9, 60.0, and Total 7,787.",
        ),
        dc_total_row=(9866, 2079, 7787, None, None, None, "Official 2024 Data centers total rounded to nearest 1 Mgal (sum of 36 named 7,017.67 + Other 768.90 = 7,786.57 -> 7,787 Mgal; +0.43 Mgal rounding residual)."),
        office_row=(1145, 797, 348, "Excluded from data center consumption denominator."),
        global_row=(11011, 2876, 8135, "Confirmed unchanged at 11,011 withdrawal / 2,876 discharge / 8,135 Mgal consumption in 2026 Report 5-year table (Endnote 180 notes only 2024 freshwater replenishment denominator was recalculated)."),
        edition="Google 2025 Environmental Report (2025-06-16)",
        t_header="Water use by data center location (2024) & EY Schedule (CY2024)",
        p_loc="Appendix: Environmental data — Water (pp. 99-103) & EY Review Schedule",
        url="https://sustainability.google/reports/google-2025-environmental-report/",
    )

    # Populate 2025 (Primary target from 2026 Report & FY2025 EY Review)
    add_year_block(
        year=2025,
        site_tuples=SITES_2025,
        other_row=(1020.3, 101.1, 919.2, 17.4, 479.1, 523.8, "Unallocated multi-site DC pool in 2025 (919.2 Mgal consumption; +150.3 Mgal vs 768.9 Mgal in 2024)."),
        dc_total_row=(13562, 3039, 10523, 10949, 1695, 918, "Official 2025 Data centers total rounded to nearest 1 Mgal (EY-assured)."),
        office_row=(1127, 781, 346, "Excluded from data center consumption denominator."),
        global_row=(14689, 3820, 10869, "Official 2025 global operational total (10,869 Mgal = 10,523 DC + 346 Offices; +33.61% / reported 34% vs 8,135 Mgal in 2024)."),
        edition="Google 2026 Environmental Report (2026-06-30) & FY2025 EY Review (2026-06-22)",
        t_header="Water use by data center location (2025) & EY Schedule (p. 10)",
        p_loc="Report pp. 95-97; EY Review pp. 4, 9-10",
        url="https://sustainability.google/files/google-2026-environmental-report.pdf",
    )

    # Write water_sites.csv
    with (base_dir / "water_sites.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=WATER_SITES_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    # Write sources.csv
    sources = build_sources_rows()
    with (base_dir / "sources.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=SOURCES_COLUMNS)
        writer.writeheader()
        writer.writerows(sources)

    # Arithmetic & Reconciliation Audit
    m23 = {t[0]: t for t in SITES_2023}
    m24 = {t[0]: t for t in SITES_2024}
    m25 = {t[0]: t for t in SITES_2025}

    sum_named_23 = round(sum(t[4] for t in SITES_2023), 4)
    sum_named_24 = round(sum(t[4] for t in SITES_2024), 4)
    sum_named_25 = round(sum(t[4] for t in SITES_2025), 4)

    sum_all_23 = round(sum_named_23 + 640.6, 4)
    sum_all_24 = round(sum_named_24 + 768.9, 4)
    sum_all_25 = round(sum_named_25 + 919.2, 4)

    official_dc_23 = 6100.6
    official_dc_24 = 7787.0
    official_dc_25 = 10523.0
    official_dc_net_24_25 = round(official_dc_25 - official_dc_24, 4)  # +2,736.0 Mgal (+35.14%)
    official_dc_net_23_25 = round(official_dc_25 - official_dc_23, 4)  # +4,422.4 Mgal (+72.49%)

    all_site_names = sorted(set(m23) | set(m24) | set(m25))
    matched_24_25 = [s for s in all_site_names if s in m24 and s in m25]
    only_2025_vs_24 = [s for s in all_site_names if s not in m24 and s in m25]
    only_2024_vs_25 = [s for s in all_site_names if s in m24 and s not in m25]

    # Compute positive gains among the 36 matched 2024-2025 sites
    matched_deltas = []
    for s in matched_24_25:
        d = round(m25[s][4] - m24[s][4], 4)
        matched_deltas.append((s, d))

    pos_matched = sorted([(s, d) for s, d in matched_deltas if d > 0], key=lambda x: (-x[1], x[0]))
    neg_matched = sorted([(s, d) for s, d in matched_deltas if d < 0], key=lambda x: (x[1], x[0]))
    flat_matched = [s for s, d in matched_deltas if d == 0]

    total_pos_gain_matched = round(sum(d for _, d in pos_matched), 4)
    total_neg_drop_matched = round(sum(d for _, d in neg_matched), 4)
    net_matched_change = round(sum(d for _, d in matched_deltas), 4)
    pos_rank_map = {s: idx + 1 for idx, (s, _) in enumerate(pos_matched)}

    changes_rows: list[dict[str, str]] = []
    # Sort changes: matched positive by descending delta, then matched flat/negative, then 2025-only newly itemized, then Other & Official totals
    ordered_sites = (
        [s for s, _ in pos_matched]
        + flat_matched
        + [s for s, _ in neg_matched]
        + sorted(only_2025_vs_24, key=lambda s: -m25[s][4])
    )

    for s in ordered_sites:
        c23 = m23[s][4] if s in m23 else None
        c24 = m24[s][4] if s in m24 else None
        c25 = m25[s][4] if s in m25 else None

        if c24 is not None and c25 is not None:
            m_group = "matched_2024_2025"
            d24_25 = round(c25 - c24, 4)
            d24_25_ml = d24_25 * GALLONS_TO_MEGALITERS
            pct24_25 = f"{(d24_25 / c24) * 100.0:+.2f}%" if c24 >= 1.0 else f"{(d24_25 / c24) * 100.0:+.2f}% (tiny <1 Mgal base)"
            if d24_25 > 0:
                dir24_25 = "UP"
                rk = str(pos_rank_map[s])
                sh_pos = f"{(d24_25 / total_pos_gain_matched) * 100.0:.2f}%"
                sh_net = f"{(d24_25 / official_dc_net_24_25) * 100.0:.2f}%"
            elif d24_25 < 0:
                dir24_25 = "DOWN"
                rk = ""
                sh_pos = ""
                sh_net = f"{(d24_25 / official_dc_net_24_25) * 100.0:.2f}%"
            else:
                dir24_25 = "FLAT"
                rk = ""
                sh_pos = ""
                sh_net = "0.00%"
        else:
            m_group = "only_2025_newly_itemized"
            d24_25 = None
            d24_25_ml = None
            pct24_25 = ""
            dir24_25 = "UNMATCHED_NEW_DISCLOSURE_2025"
            rk = ""
            sh_pos = ""
            sh_net = ""

        if c23 is not None and c25 is not None:
            d23_25 = round(c25 - c23, 4)
            pct23_25 = f"{(d23_25 / c23) * 100.0:+.2f}%" if c23 >= 1.0 else f"{(d23_25 / c23) * 100.0:+.2f}% (tiny base)"
        else:
            d23_25 = None
            pct23_25 = ""

        note = m25[s][8] if s in m25 else ""
        if s == "Red Oak, TX":
            note = "Newly itemized in 2025 (2024 blank, never treated as 0); spelled 'Red Oak, TX' in 2026 Report p. 97 vs 'Read Oak, TX' in FY2025 EY Schedule p. 10."

        changes_rows.append(
            {
                "site_id": s,
                "site_name": s,
                "region_group": REGION_MAP[s],
                "match_group_24_25": m_group,
                "water_source_class_2025": _source_class(s),
                "cons_2023_mgal": _fmt(c23),
                "cons_2024_mgal": _fmt(c24),
                "cons_2025_mgal": _fmt(c25),
                "delta_24_25_mgal": _fmt(d24_25),
                "delta_24_25_ml": f"{d24_25_ml:.3f}" if d24_25_ml is not None else "",
                "pct_change_24_25": pct24_25,
                "direction_24_25": dir24_25,
                "pos_rank_24_25": rk,
                "share_of_matched_pos_gain_pct": sh_pos,
                "share_of_official_dc_net_change_pct": sh_net,
                "delta_23_25_mgal": _fmt(d23_25),
                "pct_change_23_25": pct23_25,
                "notes": note,
            }
        )

    # Append summary reconciliation rows to changes.csv
    changes_rows.append(
        {
            "site_id": "SUBTOTAL_MATCHED_36_SITES",
            "site_name": "Subtotal: 36 Matched Named Campuses (2024 & 2025)",
            "region_group": "Matched Named Fleet",
            "match_group_24_25": "summary_matched_subtotal",
            "water_source_class_2025": "33_potable_only_plus_3_mixed",
            "cons_2023_mgal": "",
            "cons_2024_mgal": f"{sum_named_24:.2f}",
            "cons_2025_mgal": f"{sum_named_24 + net_matched_change:.2f}",
            "delta_24_25_mgal": f"{net_matched_change:.2f}",
            "delta_24_25_ml": f"{net_matched_change * GALLONS_TO_MEGALITERS:.3f}",
            "pct_change_24_25": f"{(net_matched_change / sum_named_24) * 100.0:+.2f}%",
            "direction_24_25": "UP",
            "pos_rank_24_25": "",
            "share_of_matched_pos_gain_pct": "",
            "share_of_official_dc_net_change_pct": f"{(net_matched_change / official_dc_net_24_25) * 100.0:.2f}%",
            "delta_23_25_mgal": "",
            "pct_change_23_25": "",
            "notes": f"{len(pos_matched)} increased (+{total_pos_gain_matched:.2f} Mgal), {len(flat_matched)} flat (Dublin 0.1, Montreal 0.1), {len(neg_matched)} decreased ({total_neg_drop_matched:.2f} Mgal).",
        }
    )
    new_25_sum = round(sum(m25[s][4] for s in only_2025_vs_24), 4)
    changes_rows.append(
        {
            "site_id": "SUBTOTAL_NEWLY_ITEMIZED_4_SITES_2025",
            "site_name": "Subtotal: 4 Newly Itemized Campuses in 2025 (2024 Blank)",
            "region_group": "Newly Itemized in 2025",
            "match_group_24_25": "summary_unmatched_2025_only",
            "water_source_class_2025": "potable_only",
            "cons_2023_mgal": "",
            "cons_2024_mgal": "",
            "cons_2025_mgal": f"{new_25_sum:.2f}",
            "delta_24_25_mgal": "",
            "delta_24_25_ml": "",
            "pct_change_24_25": "",
            "direction_24_25": "UNMATCHED_NEW_DISCLOSURE_2025",
            "pos_rank_24_25": "",
            "share_of_matched_pos_gain_pct": "",
            "share_of_official_dc_net_change_pct": "",
            "delta_23_25_mgal": "",
            "pct_change_23_25": "",
            "notes": "Red Oak TX (50.4), New Haven IN (37.8), Mesa AZ (9.7), Winschoten NL (0.05). Excluded from matched YoY delta because 2024 prior status (whether inside Other or newly active) is not separately disclosed.",
        }
    )
    other_delta_24_25 = round(919.2 - 768.9, 4)
    changes_rows.append(
        {
            "site_id": "OTHER_DC_LOCATIONS",
            "site_name": "Other data center locations (Unallocated multi-site pool)",
            "region_group": "Unallocated multi-site pool",
            "match_group_24_25": "unallocated_other_pool",
            "water_source_class_2025": "mixed_potable_nonpotable_reclaimed",
            "cons_2023_mgal": "640.6",
            "cons_2024_mgal": "768.9",
            "cons_2025_mgal": "919.2",
            "delta_24_25_mgal": f"{other_delta_24_25:.1f}",
            "delta_24_25_ml": f"{other_delta_24_25 * GALLONS_TO_MEGALITERS:.3f}",
            "pct_change_24_25": f"{(other_delta_24_25 / 768.9) * 100.0:+.2f}%",
            "direction_24_25": "UP",
            "pos_rank_24_25": "",
            "share_of_matched_pos_gain_pct": "",
            "share_of_official_dc_net_change_pct": f"{(other_delta_24_25 / official_dc_net_24_25) * 100.0:.2f}%",
            "delta_23_25_mgal": f"{919.2 - 640.6:.1f}",
            "pct_change_23_25": f"{((919.2 - 640.6) / 640.6) * 100.0:+.2f}%",
            "notes": "2024 main report table = 768.9 Mgal (EY Schedule transposed digits as 786.9); pool composition changes when campuses graduate to named rows.",
        }
    )
    changes_rows.append(
        {
            "site_id": "OFFICIAL_DC_TOTAL",
            "site_name": "Official Data centers total (Published Integer Benchmark)",
            "region_group": "Global Data Centers",
            "match_group_24_25": "official_dc_total_benchmark",
            "water_source_class_2025": "all_dc_sources",
            "cons_2023_mgal": "6100.6",
            "cons_2024_mgal": "7787",
            "cons_2025_mgal": "10523",
            "delta_24_25_mgal": f"{official_dc_net_24_25:.0f}",
            "delta_24_25_ml": f"{official_dc_net_24_25 * GALLONS_TO_MEGALITERS:.3f}",
            "pct_change_24_25": f"{(official_dc_net_24_25 / official_dc_24) * 100.0:+.2f}%",
            "direction_24_25": "UP",
            "pos_rank_24_25": "",
            "share_of_matched_pos_gain_pct": "",
            "share_of_official_dc_net_change_pct": "100.00%",
            "delta_23_25_mgal": f"{official_dc_net_23_25:.1f}",
            "pct_change_23_25": f"{(official_dc_net_23_25 / official_dc_23) * 100.0:+.2f}%",
            "notes": f"2024 site+Other sum = {sum_all_24:.2f} (rounding diff vs 7,787 = {sum_all_24 - official_dc_24:+.2f} Mgal); 2025 site+Other sum = {sum_all_25:.2f} (diff vs 10,523 = {sum_all_25 - official_dc_25:+.2f} Mgal).",
        }
    )

    with (base_dir / "changes.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=CHANGES_COLUMNS)
        writer.writeheader()
        writer.writerows(changes_rows)

    # Concentration metrics (Top 1, Top 3, Top 5 positive increments among 36 matched sites)
    top1_gain = round(sum(d for _, d in pos_matched[:1]), 4)
    top3_gain = round(sum(d for _, d in pos_matched[:3]), 4)
    top5_gain = round(sum(d for _, d in pos_matched[:5]), 4)

    rest_after_top1_matched_net = round(net_matched_change - top1_gain, 4)
    rest_after_top3_matched_net = round(net_matched_change - top3_gain, 4)
    rest_after_top5_matched_net = round(net_matched_change - top5_gain, 4)

    # 2023 -> 2025 sensitivity concentration (29 3-year matched sites)
    matched_23_25 = [s for s in all_site_names if s in m23 and s in m25]
    pos_23_25 = sorted(
        [(s, round(m25[s][4] - m23[s][4], 4)) for s in matched_23_25 if (m25[s][4] - m23[s][4]) > 0],
        key=lambda x: (-x[1], x[0]),
    )
    neg_23_25 = sorted(
        [(s, round(m25[s][4] - m23[s][4], 4)) for s in matched_23_25 if (m25[s][4] - m23[s][4]) < 0],
        key=lambda x: (x[1], x[0]),
    )
    tot_pos_23_25 = round(sum(d for _, d in pos_23_25), 4)
    top1_23_25 = pos_23_25[0][1]
    top3_23_25 = round(sum(d for _, d in pos_23_25[:3]), 4)
    top5_23_25 = round(sum(d for _, d in pos_23_25[:5]), 4)

    summary = {
        "reconciliation": {
            "2023": {
                "named_count": len(SITES_2023),
                "named_sum_mgal": sum_named_23,
                "other_mgal": 640.6,
                "site_plus_other_sum_mgal": sum_all_23,
                "official_dc_total_mgal": official_dc_23,
                "rounding_or_unexplained_diff_mgal": round(sum_all_23 - official_dc_23, 4),
            },
            "2024": {
                "named_count": len(SITES_2024),
                "named_sum_mgal": sum_named_24,
                "other_mgal": 768.9,
                "other_ey_transposed_typo_mgal": 786.9,
                "site_plus_other_sum_mgal": sum_all_24,
                "official_dc_total_mgal": official_dc_24,
                "rounding_or_unexplained_diff_mgal": round(sum_all_24 - official_dc_24, 4),
                "offices_mgal": 348,
                "global_operational_total_mgal": 8135,
            },
            "2025": {
                "named_count": len(SITES_2025),
                "named_sum_mgal": sum_named_25,
                "other_mgal": 919.2,
                "site_plus_other_sum_mgal": sum_all_25,
                "official_dc_total_mgal": official_dc_25,
                "rounding_or_unexplained_diff_mgal": round(sum_all_25 - official_dc_25, 4),
                "offices_mgal": 346,
                "global_operational_total_mgal": 10869,
            },
        },
        "groups_2024_2025": {
            "matched_count": len(matched_24_25),
            "pos_count": len(pos_matched),
            "flat_count": len(flat_matched),
            "neg_count": len(neg_matched),
            "only_2025_newly_itemized": [(s, m25[s][4]) for s in only_2025_vs_24],
            "only_2024_disappeared": only_2024_vs_25,
            "spelling_variants": [
                "Red Oak, TX (2026 Environmental Report p. 97) vs Read Oak, TX (FY2025 EY Review Report p. 10) — both 2025, 50.4 Mgal"
            ],
        },
        "concentration_2024_2025": {
            "official_dc_net_change_mgal": official_dc_net_24_25,
            "official_dc_pct_change": round((official_dc_net_24_25 / official_dc_24) * 100.0, 2),
            "matched_36_net_change_mgal": net_matched_change,
            "matched_30_total_positive_gain_mgal": total_pos_gain_matched,
            "matched_4_total_negative_drop_mgal": total_neg_drop_matched,
            "top_5_gainers": [
                {
                    "rank": idx + 1,
                    "site": s,
                    "cons_2024_mgal": m24[s][4],
                    "cons_2025_mgal": m25[s][4],
                    "delta_mgal": d,
                    "share_of_pos_gain_pct": round((d / total_pos_gain_matched) * 100.0, 2),
                    "share_of_official_dc_net_pct": round((d / official_dc_net_24_25) * 100.0, 2),
                }
                for idx, (s, d) in enumerate(pos_matched[:5])
            ],
            "top1_mgal": top1_gain,
            "top1_share_of_pos_pct": round((top1_gain / total_pos_gain_matched) * 100.0, 2),
            "top1_share_of_official_net_pct": round((top1_gain / official_dc_net_24_25) * 100.0, 2),
            "top3_mgal": top3_gain,
            "top3_share_of_pos_pct": round((top3_gain / total_pos_gain_matched) * 100.0, 2),
            "top3_share_of_official_net_pct": round((top3_gain / official_dc_net_24_25) * 100.0, 2),
            "top5_mgal": top5_gain,
            "top5_share_of_pos_pct": round((top5_gain / total_pos_gain_matched) * 100.0, 2),
            "top5_share_of_official_net_pct": round((top5_gain / official_dc_net_24_25) * 100.0, 2),
            "remaining_35_matched_after_top1_net_mgal": rest_after_top1_matched_net,
            "remaining_33_matched_after_top3_net_mgal": rest_after_top3_matched_net,
            "remaining_31_matched_after_top5_net_mgal": rest_after_top5_matched_net,
            "official_net_minus_top1_mgal": round(official_dc_net_24_25 - top1_gain, 4),
            "official_net_minus_top3_mgal": round(official_dc_net_24_25 - top3_gain, 4),
            "declining_sites_24_25": [
                {"site": s, "cons_2024_mgal": m24[s][4], "cons_2025_mgal": m25[s][4], "delta_mgal": d}
                for s, d in neg_matched
            ],
            "flat_sites_24_25": [
                {"site": s, "cons_2024_mgal": m24[s][4], "cons_2025_mgal": m25[s][4]}
                for s in flat_matched
            ],
        },
        "sensitivity_2023_2025": {
            "matched_29_count": len(matched_23_25),
            "official_dc_net_23_25_mgal": official_dc_net_23_25,
            "matched_29_pos_gain_mgal": tot_pos_23_25,
            "top_5_gainers_23_25": pos_23_25[:5],
            "top1_share_of_pos_23_25_pct": round((top1_23_25 / tot_pos_23_25) * 100.0, 2),
            "top3_share_of_pos_23_25_pct": round((top3_23_25 / tot_pos_23_25) * 100.0, 2),
            "top5_share_of_pos_23_25_pct": round((top5_23_25 / tot_pos_23_25) * 100.0, 2),
            "declining_sites_23_25": neg_23_25,
        },
    }
    return summary


if __name__ == "__main__":
    res = build_water_sites_and_changes(Path(__file__).resolve().parent)
    print(json.dumps(res, indent=2, ensure_ascii=False))
