# Wind, solar and the 100% line

<!-- study-navigation -->
[English](README.md) · [简体中文](README.zh-CN.md) · [Climate and energy](../../README.md)

**The estimate of how much 2025 global electricity demand growth was covered by wind and solar growth moved from 98.99% to 100.29% across releases.**

The revised annual surplus is 2.464 TWh. Adjust for the extra day in 2024 and the comparison flips. Monthly emissions intensity fell year over year for 40 months through October 2026, yet emissions rose in 7 of the last 10 months.

[Data](bridge.csv) · [Offline report](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/PowerShift/PowerShift.html) · [SHA256SUMS](SHA256SUMS)

[Calendar adjustment](calendar_levels.csv) · [Rolling comparisons](rolling_check.csv) · [Monthly scope](monthly_scope.csv)

## Energy sources and geographic coverage

Across 94 months from January 2019, solar exceeded wind in 21 and nuclear in 14, and never exceeded hydro, gas or coal. Its largest ratio to hydro was 85.98%. Total renewables exceeded coal in the last 14 of 83 rolling years through October 2026. Subtract China from both series and the count is 83 of 83. Replacing each month of hydro by its previous three same-month mean leaves a final run of 13 overlapping years in the world series. These are energy totals.

A separate fixed panel of 51 economies has observations in each month from July 2022 through October 2026. Emissions intensity fell year over year in 40 of 40 comparisons when weighted by generation, in 30 with equal weights, and in 32 with generation weights after excluding China. Use the original Ember monthly release as an optional argument to breadth.py to validate panel.csv. Both tables are adapted from Ember under CC BY 4.0.

[panel.csv](panel.csv) · `python3 crossings.py && python3 breadth.py`

## Check the result

Run from this folder with Python 3.10 or later and assertions enabled.

~~~sh
python3 check.py
python3 revisions.py
python3 calendar_check.py
python3 windows.py
~~~

Save the HTML file and open it in a browser. Use the language control to switch to Chinese.


---

# Wind and solar versus global electricity demand

Open PowerShift.html offline and switch languages in the header. To reproduce the comparisons, use Python 3.10+ and run **python3 check.py** from a clean extraction. No third-party modules are needed. Whole-file checks cover the two frozen extracts and all analysis files. To compare the extracts to the current downloads, **python3 check.py --fetch** also downloads both full public tables and checks their original SHA-256 digests. The URLs are mutable. A later release should be assessed as a new snapshot. It must not be substituted silently.

## Comparisons

* Ember's [April 2026 review](https://ember-energy.org/latest-insights/global-electricity-review-2026/2025-in-review/) and [report pages 9, 13 and 51](https://ember-energy.org/app/uploads/2026/04/Global-Electricity-Review-2026.pdf) are the historical benchmark. Wind growth of 205 TWh and solar growth of 636 TWh total 841 TWh against 849 TWh additional demand. These are rounded figures transcribed from the report. Rounding either individual component to the nearest whole TWh cannot account for an 8 TWh deficit. The April report already found that the broader group including other clean sources outgrew demand.
* Ember [annual release](https://ember-energy.org/data/yearly-electricity-data/), December 1, 2026. [Source CSV](https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_yearly_global.csv). Global annual levels span 2000–2025, so the first comparison is 2001. Evaluate only years in which global demand increased. Demand declined in 2009 and 2020. A first within this series is not an all-time historical claim.
* Ember [monthly release](https://ember-energy.org/data/monthly-electricity-data/), December 7, 2026. [Source CSV](https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_monthly_global.csv). The global series in this file ends in October 2026. Compare equal calendar months or consecutive twelve-month windows. Annual and monthly data share an upstream provider. They have different release dates, estimates and precision. They are not independent surveys. The two margins are smaller than the observed revision since April.
* The CSV records in this bundle are selections from the unmodified releases retrieved December 21, 2026. Headers retain the original single-based record number counting the header as 1, area, period (annual year or monthly YYYY-MM), series, level and published change. The source column used for the Demand series is also called Generation (TWh) in the original long-format CSV. Net demand is represented by Demand rows alone. Aggregate series are never added to their components.
* Recompute each change from the two levels. Subtract the demand change from the wind-plus-solar change. The code checks both aggregate and component routes with decimal arithmetic and a separate SQL query. The difference in TWh tracks net electricity growth across the world. This comparison says nothing about hourly balancing, firm capacity, peak supply, avoided emissions or a causal substitution between fuels. The headline is a point estimate, sensitive to revisions. No statistical significance or error bar is inferred.
* Published World rows are the primary series. Annual panel sensitivity uses economies with wind-plus-solar aggregate, demand and total generation rows for both 2024 and 2025. Two economies lack a standalone wind figure in 2025. They have the published combined value, so no missing value is forced to zero. National imports and coverage complicate comparisons with the world total. See [Ember methods](https://ember-energy.org/latest-insights/global-electricity-review-2026/supporting-materials/).
* results.json uses integer GWh. Annual arrays are year, wind change, solar change, joint change, demand change, joint minus demand, clean change, fossil change. Rolling arrays give end month then joint change, demand change, difference, clean change and fossil change. The partial-year row has the same five numeric fields. Fixed sample totals are joint, demand and generation changes. geo_shift counts sample economies whose joint minus demand change is larger than the world margin. This is a descriptive sensitivity only.

Source data © Ember, adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include extraction, comparison, translation and visualization. No endorsement is implied.

## How the comparison changed between releases

Run **python3 revisions.py** from the unzipped directory to reproduce the attribution table using only the included extracts. **python3 revisions.py --fetch** checks both source files and the IEA chart against these extracts. The download check uses curl when installed and Python otherwise. The workbook and report use the two-decimal levels from the [Ember report dataset](https://ember-energy.org/app/uploads/2026/04/Global-Electricity-Review-2026-%E2%80%93-Report-dataset.csv) listed in [Supporting materials](https://ember-energy.org/latest-insights/global-electricity-review-2026/supporting-materials/). The ratio of the two growth figures rounds to 98.99%. The higher precision of the December release does not establish greater accuracy.

* vintages.csv contains original record numbers including the header, release, country code, display name, year, variable and TWh. WORLD labels the published World row. The table excludes regional totals, non-TWh units and blank values. Match economies by their supplied codes. Recompute 2025 minus 2024 from levels within each release. Every included economy has both years for the combined wind and solar series, total generation and demand in that release. An incomplete set of records stays out of that release's panel. Leave missing values blank.
* bridge.csv gives the two vintages and signed contributions in integer GWh. Let the gap be the change in combined generation less the change in demand. For the 90 common economies use the December gap minus the April gap. Add December gaps for five entering (ALB, ARE, IDN, ISL, SAU) and subtract the April gap for QAT, which leaves this sample. Entering and leaving refer to complete records only. For each release subtract the sum over complete economies from the world gap. The change of this remainder is the unallocated term. Adding the four terms gives 23.235 − 26.419 − 0.500 + 14.758 = 11.074 TWh. Including coverage and the remainder together gives −12.161 TWh. The complete-case sum alone would misstate the global shift.
* Repeat with total generation as a comparator. Both versions have identical world demand and generation. The signed contributions change by country and the global sum is unchanged. In revisions.json the columns are changes in wind and solar, demand, generation, gap against demand and gap against generation. Substitute the April gap for just one common economy while keeping the rest of the accounting fixed, including the remainder. Eight such substitutions turn the demand result negative. Nine turn the generation comparison negative. A release rebuilt upstream could change other terms too. These are sensitivities, without a probability interpretation.
* Independently, in the December panel the 67 economies with positive demand growth account for 825.200 TWh of wind and solar growth and 908.829 TWh of demand growth. This conditional sample selects on the comparison variable. The difference cannot be projected to World.
* iea.csv adapts the data embedded in the IEA chart, recorded on December 21. The April 20 chart separates solar PV from concentrating solar power, which it groups with other renewables. Its eight categories sum to 872.1 TWh. They are electricity generation changes, distinct from the national demand series. Data vintage, treatment of small-scale solar and the grouping of sources limit comparisons. This is a separate publisher with potentially overlapping national inputs. Do not average the series or treat them as independent measurements of the same quantity.

IEA (2026), [Annual change in global electricity generation by source, 2024–2025](https://www.iea.org/data-and-statistics/charts/annual-change-in-global-electricity-generation-by-source-2024-2025), IEA, Paris. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Chart values converted to CSV and aggregated here. No endorsement is implied.

## Calendar sensitivity

Run **python3 calendar_check.py** to check the revision files and the additional time-normalized comparison. Add --fetch to validate all three Ember source files and the IEA chart. The April report [already identifies a calendar effect](https://ember-energy.org/app/uploads/2026/04/Global-Electricity-Review-2026.pdf#page=53). We test the revised wind-and-solar threshold. In calendar_results.json arrays list wind-plus-solar growth, demand growth, their gap, fossil generation growth (all TWh) and change in total power emissions (MtCO2e). Each historical pair shows raw totals then the change in daily averages multiplied by days in the later year. The February-only sensitivity replaces February 2024 by 28/29 of that month’s value. It is an estimate, not observed leap-day output. Components and differences are rounded separately.

In the December annual series, fossil generation fell by 48.210 TWh and power emissions by 22.245 MtCO2e. Their changes at a common 365 days were +2.190 TWh and +17.924 MtCO2e. Both normalized signs differ in the monthly file (−16.607 TWh and −0.454 MtCO2e). Avoid claiming a robust reversal of fossil generation or emissions. April power sector emissions are reconstructed by adding the clean and fossil categories. Aggregation and revisions affect the last digits.

## What happened to total emissions?

Global power emissions rose in **27 of 40 months** with lower emissions intensity year over year.

From July 2023 to October 2026 generation rose and emissions per unit fell year over year every month. Comparing daily averages to account for leap years changes the total-emissions count from 27 to 28. In a fixed 51-economy panel the count is 22 either way. The panel and the World series cover different populations.

Run from this folder [`python3 total_change.py`](total_change.py).

## Does a three-year improvement hold every year?

Compare the first and last of four consecutive 12-month periods ending in October 2026. Of 51 economies, **22 generated more electricity with lower total emissions**. None did both in all three year-over-year comparisons. Czechia and Germany met both criteria across the full span but never in a single step. The count meeting both at every step changes from three to two to one to zero to zero as the end month moves from June through October 2026. This measures production in this panel and window only.

[`python3 endpoints.py`](endpoints.py)
