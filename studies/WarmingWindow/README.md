# How stable is a 2029 crossing of 1.5°C in the Copernicus trend chart?

[English](README.md) · [简体中文](README.zh-CN.md) · [Index / 索引](../../README.md)

**Leaving out July 2023 through June 2024 moves the fitted crossing from February 2029 to September 2030.** Gemini found 18 such moves into 2030 among 350 overlapping one-year omissions. Every fitted slope remained positive. The experiment measures sensitivity to the observations included in a linear fit. It gives no probability for a future crossing or verdict on the Paris Agreement.

![Counts of one-year omissions by fitted crossing month, with 2030 highlighted](months.svg)

## A test with a fixed end date

The [Copernicus monitor](https://apps.climate.copernicus.eu/global-temperature-trend-monitor/) lets a reader move a 30-year window. This test keeps both endpoints fixed, August 1996 to August 2026 inclusive. Treat the 361 mid-month observations as equally spaced. Fit a straight line with an intercept and take the first integer month at or above 1.5°C relative to 1850–1900. Remove each possible 12-month block in turn without closing the gap. A single result in 2030 or later would disprove the proposed stability.

| Observations removed | Reported crossing |
|---|---|
| None | February 2029 |
| September 1997 to August 1998 | May 2028, earliest |
| July 2023 to June 2024 | September 2030, latest |
| September 2023 to February 2024 | January 2030 |
| October 2023 to March 2024 | January 2030 |

## How much depends on the date convention?

The primary calculation gives April 2042 for the December 2015 slider and February 2029 for August 2026. Both are one month later than the [published graphic](https://climate.copernicus.eu/how-fast-world-has-moved-closer-15degc-global-warming-paris-agreement). Both pass the one-month tolerance chosen in advance. The shortest omission that pushes the date past 2029 lasts six months. Shifting the fitted date back one month to match the two public labels leaves 16 of 350 crossings in 2030 and changes the minimum omission to seven months. We cannot identify the original implementation from two labels alone.

## Data and outputs

The frozen [chart data](https://apps.climate.copernicus.eu/global-temperature-trend-monitor/gtt.json) end in August 2026. The online version can change. The input lists monthly anomalies to eight decimal places, starting in December 1985. Chart file SHA-256 `58fa566d598baf2355074c5db68fd0bd4dd9f2ded5f9655295e3f59caec2c43c`. The two shorter highlighted series match the corresponding observations in trace 2. Run the program in a fresh directory. It writes or replaces `window_table_12m.csv` and `scan_L1_to_60.csv`. The figure transcribes the delivered histogram. The 350-row CSV itself was not included in the report.

## Check the result

The [input](data.txt) matches the bytes embedded in the [script](verify.py). Both SHA-256 digests match the Gemini delivery. The [reported output](reported-output.txt) comes from Gemini’s report. Independent numerical replication is pending. Run from this directory with Python 3.11 or later using the standard library.

```sh
shasum -a 256 -c SHA256SUMS
python3 verify.py
```
