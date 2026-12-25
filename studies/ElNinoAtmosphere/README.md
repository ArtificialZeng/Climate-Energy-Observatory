# The 2026 El Niño in the atmosphere, season by season

[简体中文](README.zh-CN.md) · [Climate index](../../README.md) · [Figure data](comparison.csv) · [Reported output](reported-output.txt)

**September–November 2026 led every previous September–November since 1979 on this four-indicator atmospheric score.** Against three-month periods from any season, the result changed. Six earlier periods scored higher with equal weights. All six came from just two El Niño episodes, 1982–83 and 1997–98.

![The eight historical periods that can outscore September–November 2026 under allowed weights, plus the nearest comparison for the same months. The largest deficit is against December 1982 through February 1983.](seasons.svg)

## What would count as a record?

The primary test required September–November 2026 to beat every three-month period wholly within 1979–2025 under **every** allowed weighting. The four weights are positive, sum to one and differ by at most a factor of two. A tie or loss defeats the claim. Restricting the comparison to September–November was a separate, planned check.

| Periods compared | Closest challenger | 2026 margin at equal weights | Lowest 2026 margin | Verdict |
| --- | --- | ---: | ---: | --- |
| All 562 periods | Dec 1982–Feb 1983 | −0.337 | −0.520 | Failed |
| 47 September–November periods | Sep–Nov 1997 | +0.125 | +0.067 | Passed |

Eight overlapping periods can outscore the target for at least one allowed weighting. The minimizing weights can differ by row. These periods share months and do not represent eight independent events. The margins are differences between weighted averages of standardized indicators. They have no direct interpretation as probabilities or standard deviations of the composite.

**Why did the winter of 1982–83 lead?** The 2026 low-level trade-wind signal was stronger, but the upper-level wind signal was weaker. The largest deficit occurred when the 200 hPa wind carried 40% of the weight and each other indicator carried 20%. Even omitting any one indicator leaves a counterexample in the all-season test.

## Data and method

[NOAA CPC monthly indices](https://www.cpc.ncep.noaa.gov/data/indices/) provide 575 months from January 1979 through November 2026. Each line after the header of [EN01.txt](EN01.txt) is one month in order. Divide the stored integers by the scale below to recover the published values.

| Column | CPC source | Scale |
| --- | --- | ---: |
| EQ10 | [Equatorial Southern Oscillation Index](https://www.cpc.ncep.noaa.gov/data/indices/reqsoi.for) | 10 |
| C8510 | [Central Pacific 850 hPa trade-wind index](https://www.cpc.ncep.noaa.gov/data/indices/cpac850), ANOMALY block | 10 |
| Z2010 | [Equatorial 200 hPa zonal wind](https://www.cpc.ncep.noaa.gov/data/indices/zwnd200), ANOMALY block | 10 |
| OLR100 | [Central Pacific outgoing longwave radiation](https://www.cpc.ncep.noaa.gov/data/indices/cpolr.mth.91-20.ascii) | 100 |

Average three adjacent months, including across years. For each column, subtract its mean and divide by its population standard deviation over the 358 three-month periods inside 1991–2020, pooling all seasons. Reverse the sign to align the El Niño signals. The low-level trade-wind and upper-level zonal-wind indices use different wind conventions. The scoring baseline does not imply that CPC originally calculated all anomalies against the same years.

For each comparison, divide the weights by the smallest weight. This gives four numbers in [1, 2]. The normalized difference is a ratio of two linear functions with a positive denominator. Holding three coordinates fixed, it is monotone or constant in the fourth. Checking the 16 endpoint choices therefore covers the full range of permitted weights.

## Audit trail and limits

With Python 3.12, run `python3 verify_en01.py` beside the supplied input. Check that the input digest matches before interpreting the output. The [delivered script](verify_en01.py) includes labels and exploratory threshold calculations specific to this snapshot. Section 9(c) of the output concerns matching the best historical score, not a simultaneous tie with every period.

To rebuild the table, save the four linked CPC files under their original names in a separate directory, then run [pack_input.py](pack_input.py) there. Compare against the [source hashes](source-sha256.txt) and the frozen input. CPC updates its archives. [Package checksums](SHA256SUMS)

Gemini analysed the supplied table. We checked the four source hashes, rebuilt the table byte for byte and verified the delivered code digest. The [reported numbers](reported-output.txt) await independent replication. Display whitespace has been normalized.

These correlated indicators omit sea surface temperature, which the [NOAA MEI.v2](https://psl.noaa.gov/enso/mei/) includes. The score is specific to this study. It cannot determine the eventual peak, global impacts or cause of the event. An independent check would reconstruct the wind and pressure series using a different reanalysis and compare radiation products over their common coverage.
