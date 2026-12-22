# ScopeCompare: Corporate Scope 2 Location-Based vs. Market-Based Direction Audit (2022–2025)

## 1. Research Question & Methodological Rules
Do corporate **Scope 2 absolute greenhouse gas emissions** move in **opposite directions** under GHG Protocol `location-based` versus `market-based` accounting between **2022 and 2025** for Google/Alphabet and Microsoft?

- **Strict Single-Entity & Single-Edition Comparability**:
  - **Alphabet Inc.** (*Google 2026 Environmental Report*, published June 30, 2026, pp. 82–95, & *EY FY2025 Independent Accountants' Review Report*, June 22, 2026): The `Environmental data` appendix explicitly defines the organizational boundary for GHG and energy metrics as **Alphabet Inc. and its subsidiaries globally** under operational control (`CY2022–CY2025`, Jan 1 – Dec 31). We never mix Alphabet-wide figures with Google-only sub-boundaries, never splice pre-restatement 2025 Report figures onto 2026 restated figures, and keep Google's custom `ambition-based` total (`Scope 1 + market-based Scope 2 + ambition-based Scope 3`) out of the standard columns.
  - **Microsoft Corporation** (*2026 Microsoft Environmental Data Fact Sheet*, Deloitte review July 9, 2026, Tables 1A, 2, 3, 5, 7, 13): Reported on Microsoft's **fiscal year (`FY22–FY25`, July 1 – June 30)** under global operational control. Cross-checking the 2024, 2025, and 2026 Data Fact Sheets confirms **zero restatement** to `FY22–FY24` Scope 2 or electricity figures.

## 2. Summary of Findings by Company

### A. Alphabet Inc. (`CY2022–CY2025`, unit: `tCO2e`, nearest 100)
- **Full `2022 → 2025` Window — Same Direction (Both Up)**:
  - `Location-based`: `7,963,700 → 15,148,700` tCO2e (**`+7,185,000` tCO2e**, `+90.22%`) **[UP]**
  - `Market-based`: `2,430,200 → 2,815,000` tCO2e (**`+384,800` tCO2e**, `+15.83%`) **[UP]**
- **Sustained Two-Year Divergence in `2023 → 2025` (Opposite Direction for 2 Consecutive Years)**:
  - `2023 → 2024`: `Location-based` **`+1,981,400`** (`9,085,700 → 11,067,100`, `+21.81%`) **UP** vs. `Market-based` **`-389,400`** (`3,288,000 → 2,898,600`, `-11.84%`) **DOWN**. *(Pre-restatement 2025 Report also showed `-11%` market-based reduction from `~3.4M` to `~3.1M` tCO2e; the 2026 reclassification of lessee colocation overhead electricity to Scope 3 Cat 8 did not flip the sign.)*
  - `2024 → 2025`: `Location-based` **`+4,081,600`** (`11,067,100 → 15,148,700`, `+36.88%`) **UP** vs. `Market-based` **`-83,600`** (`2,898,600 → 2,815,000`, `-2.88%`) **DOWN** (far outside the $\pm 100$ tCO2e rounding band).
  - `2023 → 2025` cumulative: `Location-based` **`+6,063,000` tCO2e (`+66.73%`) UP** vs. `Market-based` **`-473,000` tCO2e (`-14.39%`) DOWN**.
  - *Counterexample*: `2022 → 2023` moved in the same upward direction (`+1,122,000` location vs. `+857,800` market), keeping `2022 → 2024` (`+3,103,400` vs. `+468,400`) and `2022 → 2025` net positive on both methods.

### B. Microsoft Corporation (`FY22–FY25`, July 1 – June 30, unit: `mtCO2e` = `tCO2e`)
- **Full `FY22 → FY25` Window — Same Direction (Both Up, with FY25 Policy Discontinuity)**:
  - `Location-based`: `6,381,250 → 12,030,556` tCO2e (**`+5,649,306` tCO2e**, `+88.53%`) **[UP]**
  - `Market-based`: `288,029 → 2,707,428` tCO2e (**`+2,419,399` tCO2e**) **[UP]** *(Absolute tonnage emphasized due to small `FY22`/`FY24` market-based base.)*
- **Non-Sustained Divergence in `FY23 → FY24` and `FY22 → FY24` (Reversed in `FY25`)**:
  - `FY23 → FY24`: `Location-based` **`+1,877,965` tCO2e** (`8,077,403 → 9,955,368`, `+23.25%`) **UP** vs. `Market-based` **`-134,044` tCO2e** (`393,134 → 259,090`, `-34.10%`) **DOWN**.
  - `FY22 → FY24`: `Location-based` **`+3,574,118` tCO2e** (`+56.01%`) **UP** vs. `Market-based` **`-28,939` tCO2e** (`-10.05%`) **DOWN**.
  - *Counterexample & FY25 Accounting Break*: In `FY24 → FY25`, both rose (`Location-based +2,075,188` tCO2e; `Market-based +2,448,338` tCO2e, yielding `FY23 → FY25` `+3,953,153` vs. `+2,314,294` tCO2e). Per Section 1.8 (pp. 9–10) of the 2026 Data Fact Sheet, Microsoft **discontinued short-term unbundled spot EACs** in February 2025 (starting `FY25`) without recalculating `FY22–FY24`, and applied 2024 EU AIB residual mix factors (p. 11)—so `FY24 → FY25` and `FY22 → FY25` market-based jumps combine load growth with a procurement-instrument rule change. (`FY22 → FY23` also rose on both methods: `+1,696,153` vs. `+105,105` tCO2e.)

## 3. Interpretive Restraint
The spread between `location-based` and `market-based` Scope 2 reflects contractual clean-energy instrument allocation and grid/residual emission factor conventions under the GHG Protocol—**not** physical smokestack reductions, accounting fraud, or AI-only emissions (corporate inventories aggregate all cloud, search, productivity, consumer, and AI operations, and calendar years `CY` differ from Microsoft fiscal years `FY`).

## 4. Files & Offline Verification
- `scopecompare.csv` — 8-row primary dataset (`2022–2025` for Alphabet Inc. and Microsoft Corporation).
- `sources.csv` — Official report & assurance ledger with verbatim values and locators.
- `verify_scopecompare.py` — Pure Python 3 stdlib script verifying all transitions and packaging `ScopeCompare-evidence.zip`.
- `README.md` / `README.zh-CN.md` — English and Chinese documentation.
- `ScopeCompare-evidence.zip` — Clean evidence bundle (`comparison_windows.csv`, `audit_summary.json`, `SHA256SUMS.txt`, zero restricted PDFs or private paths).

Run offline verification:
```bash
python3 verify_scopecompare.py
```
