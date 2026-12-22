# Two Hokkaido ports, 384 months above their old seasonal highs

[中文](README.zh-CN.md) · [Open the interactive calendar offline](TideCalendar.html) · [All comparisons](months.csv) · [Change the test](paired.csv)

From **December 1994 through November 2026**, every published monthly mean at both Kushiro and Hanasaki exceeded every available mean for that **same calendar month at the same station** in 1961–1990. Each January faces a fixed January threshold. The monthly values can fall from one year to the next.

This is an exploratory analysis of the [Japan Meteorological Agency archive](https://www.data.jma.go.jp/kaiyou/db/tide/sea_lev_var/station_history.php) and [monthly bulletins](https://www.data.jma.go.jp/kaiyou/db/tide/gaikyo/index.php?year=2026&month=11&koumoku=kencho). The 2026 data may be revised. Readings are millimetres above each gauge's local datum. Relative sea level reflects both water and land motion. These comparisons cannot identify a cause, establish a global record or measure flooding.

| Gauge | Available old months | Closest later month | Old high → later mean | Nov 2026 margin |
|---|---:|---|---:|---:|
| [Kushiro](https://www.data.jma.go.jp/kaiyou/db/tide/sea_lev_var/sea_lev_var_his.php?stn=KR) | 357/360 | Aug 1996 | 1,838 → 1,856 mm | +192 mm |
| [Hanasaki](https://www.data.jma.go.jp/kaiyou/db/tide/sea_lev_var/sea_lev_var_his.php?stn=HN) | 352/360 | Dec 1996 | 1,994 → 2,006 mm | +416 mm |

Kushiro missed in November 1994 by 10 mm. Hanasaki's run began that September. The intersection covers exactly 32 years.

## How much does the result depend on the rule?

| Rule applied at both sites | Months passing together out of 384 | Longest run | Run ending Nov 2026 |
|---|---:|---:|---:|
| Old high for the same month | 384 | 384 | 384 |
| Raise each threshold by 20 mm | 382 | 359 | 359 |
| Highest mean across all old months | 330 | 35 | 31 |
| Exclude later months with any coverage flag | 355 | 36 | 1 |
| Shift the reference to 1964–1993 | 355 | 46 | 31 |

The last two rules retain the same count for different reasons. Under the coverage rule, 12 months at Kushiro and 21 at Hanasaki had gaps, with four in common. Under the shifted reference, Kushiro failed 29 comparisons, most recently in April 2024. The 41 reference windows per site in [baselines.csv](baselines.csv) use only months after each window ends and from December 1994 onward.

* **Missing old months.** No imputation. [Eleven missing months](absent.csv) have explicit breakpoints. For example, a December 1972 mean at Hanasaki of 2,006 mm or more would erase the December 1996 win. That missing value is unknown.
* **Station changes.** JMA documents a reading datum change in January 1977 and relocation in July at Hanasaki. [PSMSL separates the sites](https://psmsl.org/data/obtaining/stations/1442.php). We use JMA's published series as supplied. Restricting Hanasaki's reference to July 1977–December 1990 leaves 162 months and a minimum clearance of 88 mm. This shorter test has fewer opportunities for a high value.
* **Selection.** We screened 90 files and retained 32 stations with at least 27 observations per calendar month in the reference period. Ties and missing months break a run. Hanasaki and Kushiro led the [1991–2025 screen](jmahigh.csv) at 376 and 373 months. Only those leaders were extended with 2026 bulletins. Just four of 32 stations had all 780 months from 1961 through 2025. Kobe led that subset at 244 months.
* **Agreement across releases.** [PSMSL](https://psmsl.org/data/obtaining/complete.php) metric values matched JMA for all 737 usable overlapping later station-months. At Kushiro, 381 full months reconstructed from [UHSLC](https://uhslc.soest.hawaii.edu/datainfo/) fast daily data cleared that series' own historical thresholds. These releases may share observations. [Coverage by source](archives.csv).

## Reproduce offline

Run in this folder with Python 3.10 or later and its standard library.

```sh
python3 national.py
python3 compare.py
python3 paired.py
python3 verify.py
python3 render.py
```

The package contains extracted observations, a separate SQL check, and hashes of inputs. [JMA's format](https://www.data.jma.go.jp/kaiyou/db/tide/sea_lev_var/format_his.html) uses 9999 for missing monthly means. The extract omits those rows. [Bulletins](bulletins.csv) are converted from centimetres and preserve asterisks. December 2025 is an overlap check. In [the lower-tail scan](jmalow.csv), the column named `above` counts strict crossings below the old minimum. The optional extraction scripts require the original files listed in [japan.csv](japan.csv), [continuation.csv](continuation.csv) and [sources.csv](sources.csv). The offline commands need no downloads. Analysis and transformations are our own.
