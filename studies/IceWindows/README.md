# Four low sea-ice years depend on the end month

<!-- study-navigation -->
[English](README.md) · [简体中文](README.zh-CN.md) · [Climate and energy](../../README.md)

**With November as the end month, the four latest 12-month periods ranked lowest for both combined sea-ice extent and area. None of the other ten tested end months gave that result.**

There were 47 complete extent windows and 46 area windows for November. A sensor transition and the choice of dates matter. The data do not establish a calendar-year or ice-volume record.

[Data](monthly_ranks.csv) · [SHA256SUMS](SHA256SUMS)

[Daily comparison](dual.csv) · [Source manifest](sources.csv)

## Check the result

Run from this folder with Python 3.10 or later and assertions enabled.

~~~sh
python3 check.py
~~~


---

# Do the four latest periods have the least combined sea ice?

Data are the [NOAA/NSIDC Sea Ice Index, Version 4](https://nsidc.org/data/g02135/versions/4) by F. Fetterer, K. Knowles, W. N. Meier, M. Savoie, A. K. Windnagel and T. Stafford (2025), National Snow and Ice Data Center, Boulder, Colorado, USA. [DOI 10.7265/a98x-0f50](https://doi.org/10.7265/a98x-0f50). Northern and Southern Hemisphere daily and monthly series accessed December 21, 2026 UTC. See the [version announcement](https://nsidc.org/data/user-resources/data-announcements/new-version-release-noaansidc-sea-ice-index-version-4) for changing satellite inputs. Input file URLs and SHA-256 values are in sources.csv. This project computed the global sums and ranks. The latest observations may change.

Run python3 check.py with the standard library to reproduce dual.csv and monthly_ranks.csv. Measurements use millions of square kilometres. We combine the two hemispheres and keep separate the published monthly extent and area series. Neither measures ice volume. The comparison is descriptive. We do not assume independence between months or years.

Each of 11 possible ending months with data available in 2026 defines one series of non-overlapping twelve-month windows. The first available windows end in 1979 or 1980. If either hemisphere is missing a month for the metric, drop that window. We average months by actual days, fixed non-leap days or equal weights. y1 through y5 are the five lowest end years and gap compares ranks four and five. Only November puts the four most recent periods in the four lowest places for both indicators. This holds under all three weight choices. The November series has 47 usable windows for extent and 46 for area. This is sensitive to the end month and cannot establish a calendar-year record. The January 2025 sensor transition also matters. For scale, adding 0.15436 million square kilometres to both the 2025 and 2026 annual combined extent averages would change the fourth-place comparison. The hypothetical change tests sensitivity. It does not estimate sensor bias.

The daily comparison uses 354 common dates from January 1 to December 20 without February 29 in 1989 through 2026. A date qualifies when each hemisphere independently ranks in the lowest five for that month and day. Ties use the number strictly below plus one. dual.csv gives annual counts and the mean of the daily sums. In 2026, 85 dates met this test, below 151 in 2025 and 123 in 2024.

## Does one month drive the result?

With the November boundary fixed, both sea-ice comparisons survived **all 12** single-month omissions.

For every December–November period starting with the one ending in 1979, omit the same calendar month and weight the remaining observations by days. For both global measures the periods ending in 2023–2026 still occupy the four lowest positions in every trial. The Northern Hemisphere alone never gives this result. Omitting a month keeps the endpoints fixed. Moving the entire window tests a different question.

Run from this folder [`python3 omit_month.py`](omit_month.py).
