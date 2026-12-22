# HourlyMatch: Google Global Data Center 24/7 Hourly CFE & Unmatched Electricity Audit (2020–2025)

## 1. Purpose & Scope
This repository provides an independent, offline-reproducible audit of Google's **corporate-level global data center hourly carbon-free energy matching (`24/7 CFE`)** from **2020 through 2025** (the latest complete annual reporting year, published June 30, 2026 in the *Google 2026 Environmental Report*).

Specifically, across all adjacent calendar years in `2020–2025`, we test **which year-over-year transitions simultaneously exhibit**:
1. **A higher hourly CFE matching percentage ($p_t > p_{t-1}$)** across global data centers, **and**
2. **A higher total volume of unmatched data center electricity ($U_t > U_{t-1}$, where $U_t = E_t \times (1 - p_t)$)**.

### Strict Scope Exclusions
- **No Scope 2 emissions comparisons** (inventory/location-based or market/ambition-based $\text{tCO}_2\text{e}$ are not compared against 24/7 CFE).
- **Excludes 100% annual renewable energy certificate (REC) matching** (`Electricity procured from renewable sources = 100%` in 2017–2025) and **contracted clean energy generation capacity (GW/MW)**.
- **Separates data-center-only metrics from company-wide metrics**: excludes office electricity (`Offices and other facilities`) and headline combined portfolio CFE (`CFE across Google data centers and offices (hourly)`).
- **Corporate-wide annual disclosures only**: no individual data center site modeling and no real-time telemetry estimation.

## 2. Denominator, Coverage & Weighting Verification (Prerequisite Gate)
Multiplying $E \times (1 - p)$ is valid **only** when $E$ and $p$ share the same annual window, facility boundary, load-weighted denominator, and exclusions:

1. **Annual Window**: Both `Electricity consumption — Data centers` ($E$) and `CFE across Google data centers (hourly)` ($p$) cover **January 1 – December 31** of each calendar/fiscal year.
2. **Load-Weighted Formula**: Per *24/7 Carbon-Free Energy: Methodologies and Metrics* (Feb 2021) and the 2024–2026 Environmental Reports (e.g., 2026 Report p. 72 & Endnote 154), hourly CFE is **load-weighted** (not a simple average across sites):
   $$\text{Annual DC CFE } p = \frac{\sum_{r,h} \min\!\left(L_{r,h},\; E_{\text{contracted},r,h} + \max(0, L_{r,h} - E_{\text{contracted},r,h}) \cdot f_{\text{grid},r,h}\right)}{\sum_{r,h} L_{r,h}}$$
   where surplus contracted generation above hourly regional load $L_{r,h}$ receives zero credit in hour $h$. Therefore, when $E = \sum_{r,h} L_{r,h}$ covers the exact same data center load boundary, $E \times (1 - p)$ equals total unmatched data center MWh up to display rounding.
3. **2020 Coverage Mismatch (`DO NOT MULTIPLY` Enforced)**:
   - The 2021–2024 Environmental Reports did **not** separately disclose 2020 data center electricity MWh (reporting only total company electricity of `15,138,543` MWh in 2021/2022 and `15,138,500` MWh in 2024).
   - Although the *Google 2025 Environmental Report* disclosed 2020 `Data centers = 14,426,600` MWh, its *Recalculation of previous environmental metrics* note explicitly states: *"We recalculated our 2021 'CFE across Google data centers (hourly)' metric to include CFE data from third-party data center consumption. CFE data from third-party data centers was already included in our previously reported 2022 and 2023 metrics."*
   - Consequently, 2020 `CFE across Google data centers (hourly) = 67%` covers **Google-owned and -operated data centers ONLY**, excluding third-party/colocation data centers included in `14,426,600` MWh. Per our strict alignment rule, **2020 is excluded from $E \times (1 - p)$ multiplication**.
4. **2021–2025 Alignment & Colocation Overhead Sensitivity**:
   - For **2021–2025**, both $E$ and $p$ exclude offices and include **both Google-owned & -operated data centers and third-party/colocation data centers** (with 2021 DC hourly CFE recalculated from `66%` to `65%` in the 2025 Report and retained in the 2026 Report).
   - **Colocation overhead caveat**: Per *Alphabet Inc. FY2025 Independent Accountants' Review Report* (Ernst & Young LLP, pp. 4, 5 Note 12, 7) and the 2026 Report recalculation notes, Alphabet's `Data centers` MWh covers total electricity at owned/operated DCs plus **IT load electricity** at leased/colocation DCs, while in 2026 Alphabet reclassified **overhead electricity** (cooling, lighting, security) at lessee colocation facilities to Scope 3 Category 8 (`Upstream leased assets`) and refined colocation IT load—restating 2021–2024 `Data centers` MWh downward by `188,500` to `314,100` MWh (`-0.61%` to `-1.29%`). Because the unassured CFE footnote does not specify whether third-party DC load in the CFE denominator is IT-only or IT+overhead, we verify all calculations across **both** the 2026 restated series and the 2025 pre-reclassification series.

## 3. Annual Data & Restatements (2020–2025)

Display precision in official tables: $E$ is rounded to the nearest `100 MWh` ($\pm 50\text{ MWh}$ half-ULP); $p$ is reported as a whole integer percentage ($\pm 0.5\text{ pp}$ half-ULP).

| Year | DC Electricity $E$ Original (MWh) | DC Electricity $E$ 2025 Rpt (MWh) | DC Electricity $E$ 2026 Restated (MWh) | DC Hourly CFE $p$ Orig / Latest | Aligned? | Unmatched $U$ Point (2026 Rpt, MWh) | Unmatched Rounding Interval $[U_{\min}, U_{\max}]$ (MWh) |
| :--- | ---: | ---: | ---: | :---: | :---: | ---: | :---: |
| **2020** | Not split (`15,138,543` total ops) | `14,426,600` | *(Outside 5-yr table)* | `67%` / `67%`* | **NO** | **Not multiplied** | Scope gap (2020 $p$ excludes 3P DCs) |
| **2021** | `17,659,000` (2025 Rpt; `18,287,143` total in 2022 Rpt) | `17,659,000` | `17,429,800` | `66%`* / `65%` | **YES** | **`6,100,430`** | `[6,013,263.75, 6,187,596.75]` |
| **2022** | `20,806,200` (2025 Rpt; `21,776,200` total in 2023 Rpt) | `20,806,200` | `20,616,500` | `64%` / `64%` | **YES** | **`7,421,940`** | `[7,318,839.75, 7,525,040.75]` |
| **2023** | `24,294,900` (2025 Rpt; `25,307,000` total in 2024 Rpt) | `24,294,900` | `23,980,800` | `64%` / `64%` | **YES** | **`8,633,088`** | `[8,513,166.25, 8,753,010.25]` |
| **2024** | `30,825,600` (2025 Rpt) | `30,825,600` | `30,637,100` | `66%` / `66%` | **YES** | **`10,416,614`** | `[10,263,411.75, 10,569,816.75]` |
| **2025** | `42,415,800` (2026 Rpt) | — | `42,415,800` | `65%` / `65%` | **YES** | **`14,845,530`** | `[14,633,433.75, 15,057,626.75]` |

*\*Note: Original `67%` (2020) and `66%` (2021, prior to 2025 recalculation) covered Google-owned and -operated data centers only.*

## 4. Exhaustive Adjacent-Year Audit & Rounding Flip Analysis

All five adjacent year pairs from 2020 to 2025 are evaluated without cherry-picking:

1. **`2020 → 2021` — Incomparable (Scope Break; Reported CFE Decreased)**:
   - Facility boundary changed (`2020` CFE excluded third-party DCs; `2021` restated CFE includes them), so $\Delta U$ is not computed. Reported CFE also decreased (`67% → 65%` restated; `67% → 66%` original owned-DC series).
2. **`2021 → 2022` — Does Not Qualify (CFE Decreased; Non-Flippable)**:
   - Reported DC CFE fell `65% → 64%` (`-1 pp`). Under standard half-up integer rounding, $p_{2021} \in [64.5\%, 65.5\%)$ and $p_{2022} \in [63.5\%, 64.5\%)$, so $p_{2022} < 64.5\% \le p_{2021}$ (a strict CFE increase is impossible). Unmatched DC electricity rose `+1,321,510` MWh (rounding floor `+1,131,243.00` MWh).
3. **`2022 → 2023` — Strongest Display-Precision Counterexample (Reported CFE Flat `64% → 64%`; Flip Possible)**:
   - Reported DC CFE stayed at `64% → 64%` (`0 pp`), while unmatched DC electricity unambiguously rose **`+1,211,148` MWh** (`7,421,940 → 8,633,088` MWh; worst-case rounding floor **`+988,125.50` MWh**).
   - **Precision flip proof**: Because integer percentages mask true $\Delta p \in (-1.0, +1.0)\text{ pp}$, true $p_{2022} = 63.55\%$ and true $p_{2023} = 64.45\%$ (`+0.90 pp` improvement) both display as `64%`, while unmatched electricity rises from `7,514,714.3` MWh to `8,525,174.4` MWh (`+1,010,460.2` MWh). Conversely, true `64.45% → 63.55%` (`-0.90 pp`) also displays as `64% → 64%`. Thus **whole-percent display precision directly determines whether `2022 → 2023` qualifies**.
4. **`2023 → 2024` — SOLE UNAMBIGUOUS QUALIFYING PAIR (CFE Up & Unmatched MWh Up; Non-Flippable)**:
   - **Point result (2026 restated)**: DC hourly CFE rose **`64% → 66%` (`+2 pp`)**, while total DC electricity grew `+27.76%` (`23,980,800 → 30,637,100` MWh) and unmatched DC electricity grew **`+1,783,526` MWh (`+20.66%`)** from `8,633,088` to `10,416,614` MWh.
   - **Adversarial rounding stress test**: Even at the worst-case boundary minimizing $\Delta U$ ($E_{2023}=23,980,850\text{ MWh}, p_{2023}=63.5\% \implies U_{2023,\max}=8,753,010.25\text{ MWh}$ vs. $E_{2024}=30,637,050\text{ MWh}, p_{2024}=66.5\% \implies U_{2024,\min}=10,263,411.75\text{ MWh}$), unmatched electricity still rises by at least **`+1,510,401.50` MWh (`+17.26%`)**, and true CFE still rises by at least **`+1.0 pp`** (`64.499% → 65.500%`).
   - **2025 vintage sensitivity check**: Using pre-reclassification 2025 Report figures (`24,294,900 → 30,825,600` MWh), unmatched electricity rises **`+1,734,540` MWh** (`8,746,164 → 10,480,704` MWh), with worst-case rounding floor **`+1,458,902.50` MWh**. Keeping unmatched MWh from rising in 2024 (from $p_{2023}=64\%$) would have required $p_{2024} \ge 71.82\%$.
5. **`2024 → 2025` — Does Not Qualify Under Official Metric (CFE Decreased; Unmatched Surged)**:
   - Official DC hourly CFE decreased **`66% → 65%` (`-1 pp`)** while DC electricity jumped `+38.45%` (`30,637,100 → 42,415,800` MWh), pushing unmatched DC electricity up **`+4,428,916` MWh (`+42.52%`)** to `14,845,530` MWh (rounding floor `+4,063,617.00` MWh). Under half-up rounding ($p_{2025} < 65.5\% \le p_{2024}$), a strict CFE increase cannot occur under the official 2025 definition.
   - *Methodology note (2026 Report, p. 72)*: Google excluded marketplace Granular Certificates (GCs) from official 2025 24/7 CFE (`65%`), noting that applying them would yield an estimated `69%` global CFE (which would still imply `~13.15 TWh` unmatched DC electricity vs. `10.42 TWh` in 2024), and plans to include marketplace GCs starting in 2026.

## 5. Interpretive Guardrails & Editorial Restraint
- **Unmatched MWh $\ne$ Fossil Generation or GHG Emissions**: Unmatched hourly electricity measures MWh in hours and grid regions not covered by Google's contracted regional CFE or the simultaneous regional grid CFE share; different grids have very different fossil intensities, curtailment, and cross-hour clean exports.
- **Unmatched MWh $\ne$ AI-Only Consumption**: Google's global data center fleet jointly serves Search, YouTube, Workspace, Google Cloud, and AI workloads; public disclosures do not isolate AI-specific electricity or AI-specific unmatched MWh.
- **No Priority Claims**: We make no "first-ever" claim regarding this arithmetic relationship.

## 6. Repository Deliverables & Offline Reproduction

| File | Description |
| :--- | :--- |
| `hourlymatch.csv` | Complete 2020–2025 dataset with original & restated values, boundaries, rounding intervals, YoY verdicts, and counterexamples |
| `sources.csv` | Primary source ledger (report title, section/table, URL, pages, publication & retrieval timestamps, units, boundaries, verbatim values) |
| `build_hourlymatch.py` | Pure Python 3 standard-library script that runs assertions and rebuilds all CSV, HTML, and ZIP outputs offline |
| `HourlyMatch.html` | Self-contained bilingual (`中文` / `English`) offline interactive SVG chart and vintage-toggleable (`2026` / `2025`) audit table |
| `README.md` / `README.zh-CN.md` | English and Simplified Chinese methodology and findings documentation |
| `HourlyMatch-evidence.zip` | Self-contained evidence bundle containing all deliverables, `evidence_notes.md`, `methodology_audit.json`, and `SHA256SUMS.txt` |

To rebuild and run all self-checks offline (requires only Python 3 standard library, zero internet access):
```bash
python3 build_hourlymatch.py
```
