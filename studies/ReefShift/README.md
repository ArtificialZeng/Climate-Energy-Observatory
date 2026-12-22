# Reef Shift

[简体中文](README.zh-CN.md) · [Interactive maps](ReefShift.html) · [Two-season results](pairs.csv) · [23 seasons](seasons.csv) · [Data sources](#sources)

**Of the 1,310 Great Barrier Reef reference cells that reached 8 °C-weeks in 2023–24 or 2024–25, only 47 reached it in both.** That is 3.59% of the union. The median latitude of cells reaching the threshold was 21.025°S in the first season and 11.525°S in the second. The 9.5° difference is about 1,056 km along a meridian. It measures the separation of two distributions. It cannot establish the path of a heatwave.

Open `ReefShift.html` locally in a browser. Use the buttons to change the threshold, the sample menu to change the reef boundary, and the language button to switch to Chinese. Point to or tap a cell for both peak readings. The report works offline.

## Two summers, three ways of counting

There were 831 qualifying cells in the first season, 526 in the next and 47 in both. The overlap is 47 / (831 + 526 − 47). Divide by the second season alone and the share is 8.94%. Extend the lookback for those same 526 cells to five seasons and **325** had already reached 8. A ten-season lookback gives **477**. This last observation helps explain why the two-season comparison cannot identify enduring refuges. [Return history](repeat_history.csv)

| Selection on 2,317 valid reference cells | First | Second | Both | Either |
|---|---:|---:|---:|---:|
| Peak ≥4 °C-weeks | 2,002 | 1,157 | 908 | 2,251 |
| Peak ≥8 °C-weeks | 831 | 526 | 47 | 1,310 |
| Peak ≥10 °C-weeks | 232 | 170 | 0 | 402 |
| Highest tenth by peak across the reef | 232 | 233 | 0 | 465 |
| Highest tenth within one-degree latitude bands | 238 | 241 | 69 | 410 |
| ≥8 on at least 28 available days | 762 | 394 | 13 | 1,143 |

March alone gives precisely the same sets at 8 as the full two seasons. Rank comparisons select the ceiling of one tenth of each sample and retain all ties. The regional ranking highlights the north–south contrast. Ranking inside each one-degree band shows substantial local persistence. In alternative reef samples the regional top tenth overlaps in two cells among intersecting cells and four among center-inside cells. [Monthly and rank checks](extra_checks.csv)

At 8, taking all valid cells intersecting mapped reefs gives 120 repeats among 2,216 qualifying cells. Requiring the cell center inside gives 20 of 400. Keeping reference points only inside their own polygons gives 43 of 1,218. Group adjacent cells into 8 × 8 blocks and count a block whenever any qualifying cell falls inside it. Across all 64 grid alignments the overlap ranges from 10.14% to 16.54%. These blocks can hold different qualifying cells in the two seasons. [Spatial checks](block_checks.csv)

## A longer record

The original [exploratory design](design.md) compared the last three July–June seasons with the preceding twenty. It was written during local analysis. The two-season map was chosen after examining the weekly record. No priority, significance or independent field validation is claimed.

* At **665 of 2,317 cells**, the number of observed days at or above 8 in July 2023–June 2026 exceeded the total for July 2003–June 2023. Of these, 450 had no earlier crossing and 215 had at least one. Among the 1,107 cells with no earlier crossing, 450 subsequently reached 8, but zero reached 12. The figures count days in overlapping 84-day windows. They do not count independent events.
* Across all cells the recent period contributed 67,454 cell-days versus 82,819 earlier. There were 657 cells with zero in both periods and 24 other ties. None reached 8 in the final season. Shifting the three-season window a year earlier also gives 665 when compared with the other twenty. [All 21 windows](three_vs_twenty.csv) · [Earlier exposure](history_groups.csv)
* Using just 52 maps per season yields 607 cells, including 449 with no earlier crossing. Weekly sampling starts on 3 July and advances seven available records at a time. It misses nine of the recent pair’s qualifying cells. Every one of the 1,196 weekly maps matched the daily extraction on its date across all 4,055 positions.
* For comparison, the 2015–16 and 2016–17 seasons shared 195 of 837 qualifying cells using the daily record. The small number of years with substantial exposure makes generalization difficult.

## Methods and limits

NOAA’s [Degree Heating Week method](https://coralreefwatch.noaa.gov/product/5km/methodology.php) accumulates qualifying daily thermal anomalies over 84 days in °C-weeks. Only HotSpot values of at least 1°C enter the sum. High DHW indicates bleaching risk. The calculation uses satellite sea surface temperatures. It does not measure coral condition, mortality, area, causation, recovery or a global trend. Local conditions and depth can affect what corals experience. The [AIMS field summary](https://www.aims.gov.au/monitoring-great-barrier-reef/gbr-condition-summary-2025-26) provides separate context.

The archive has 8,395 maps for 8,401 days. Missing dates are 30 January 2024, 4–6 and 25 July 2024, and 25 April 2026. The main pair has 365 of 366 and 361 of 365 maps. Matching both seasons on 360 month-day pairs preserves the sets at 8. All six gaps occur in the last three seasons. Treating each as wholly unconstrained gives 665 to 1,419 cells with more recent high-stress days than earlier.

A conditional check assumes nonnegative daily contributions, consistent processing and at most 0.02 °C-weeks of error per published field. For a missing day, two observed 84-day windows with end dates on either side and at most 84 days apart cover its full window. Minimize their summed readings plus 0.04 over valid pairs. Even assigning every possible extra threshold day leaves 665 unchanged. This check adds no new cell at 8 in the main pair. Revisions or inconsistent inputs could break the bound. [All six dates](gap_checks.csv) · [Pair bounds](missing_bounds.csv)

The 3,862 records with type Reef have 2,323 unique nearest grid centers at 0.05° spacing. Six centers are masked. Of the supplied coordinates, 3,504 fall in their own polygon. Five invalid geometries were repaired with Shapely. Neighboring cells are correlated. Cells get equal weight. [Sampling frame](frame.csv) · [Feature mapping](features.csv)

## Reproduce offline

Run these commands in the unpacked folder with Python 3 and NumPy. Use normal mode with assertions enabled. The second check reads the two compressed matrices directly using only the standard library.

~~~sh
python3 adjudicate.py
python3 recount.py
python3 horizon.py
python3 render.py
python3 verify.py
~~~

Each uncompressed matrix is date-major little-endian signed int16, in the order of `frame.csv`. Divide by 100 to obtain °C-weeks. The fill value is −32768. Dates are listed in the two text files. `peak_centi.csv` retains the scale factor. In `pairs.csv`, seasons use the ending year, cutoffs are in hundredths and a positive latitude difference points north. For `lookback.csv`, the top fifth by historical peak or count includes ties. The latitude-matched expectation preserves the number selected in each one-degree band. This is a descriptive backtest.

For a full optional rebuild, run `python3 geometry.py` with the included GBR.zip, then `python3 fetch.py`, `python3 daily.py` and `python3 extract.py --full`. The latter scripts require internet, curl and SciPy. All 23 weekly and 92 quarterly normalized grid hashes are checked against the manifests. The frozen time index is essential. The server may revise its records or availability. Recheck the CSV outputs and hashes after any regeneration. The map uses the included land.json. To rebuild it separately, download the Natural Earth land archive named in coast.py as land.zip. Tested with Python 3.13.5, NumPy 2.4.2, SciPy 1.15.3, Shapely 2.2.0 and pyshp 3.1.11.

## Sources

* Data courtesy of NOAA Coral Reef Watch. 2018, updated daily. Version 3.1 Daily Global 5km Satellite Coral Bleaching Degree Heating Week Product. College Park, Maryland. Subset from 1 July 2003 through 30 June 2026 via [PacIOOS ERDDAP](https://pae-paha.pacioos.hawaii.edu/erddap/info/dhw_5km/index.html), accessed 21 December 2026 UTC. See [product paper](https://doi.org/10.3390/rs12233856) and [credit recommendations](https://coralreefwatch.noaa.gov/satellite/docs/recommendations_crw_citation.php). Only the later open period is included. No pre-2003 heat fields are distributed.
* Great Barrier Reef Marine Park Authority, [Great Barrier Reef Features, 2018 v1.4](https://researchdata.edu.au/great-barrier-reef-features/1730196), via IMAS and Seamap Australia. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original archive accompanies derived point and grid tables. Source URL is in geometry.py.
* [Natural Earth land at 1:10 million](https://www.naturalearthdata.com/downloads/10m-physical-vectors/10m-land/) supplied the clipped coastline. No data provider endorses this independent analysis.
