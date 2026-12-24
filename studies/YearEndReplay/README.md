# Which hemisphere could miss the 2026 temperature record?

[English](README.md) · [简体中文](README.zh-CN.md) · [Index / 索引](../../README.md)

**The Southern Hemisphere cleared its record in all 146 historical scenarios. The Northern Hemisphere fell short or tied in 14.** That reverses the expectation we tested. We had proposed that a global record would come with a northern record only. December 2026 was still missing in the snapshot, so this is a forecast check awaiting observations.

## A test fixed before December data

Using NASA GISTEMP v4 through November, take the monthly anomalies relative to 1951–1980. Average the 12 displayed months with equal weights and no further rounding. To exceed the highest published January–December value through 2025, the December anomaly must strictly exceed the number in the second column.

| Series | Required December anomaly | Record scenarios |
|---|---:|---:|
| Global | +0.96 °C | 146 / 146 |
| Northern Hemisphere | +1.93 °C | 132 / 146 |
| Southern Hemisphere | −0.02 °C | 146 / 146 |

For each year from 1880 through 2025, take its November-to-December change in all three series and add each change to November 2026. Preserve each year's three changes together. In the 1938 scenario the north lands exactly on the threshold. In the 1899 scenario it misses by 0.40 °C in December. Even allowing ±0.005 °C per printed input, with the same perturbation for repeated values, the global and southern results survive all 146 scenarios. The frequency of historical changes is not a forecast probability.

## How to score the release

The original northern-only hypothesis fails in the replay. The resulting forecast calls for a global record and, conditional on that, a southern record. The north remains uncertain. Check the first December release against the frozen cutoffs above. If the globe fails, the unconditional forecast fails and the conditional call is untested. Record any subsequent data revisions and official annual ranks separately. NASA’s published annual values can differ from this displayed-month calculation.

[Global](https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv), [northern](https://data.giss.nasa.gov/gistemp/tabledata_v4/NH.Ts+dSST.csv) and [southern](https://data.giss.nasa.gov/gistemp/tabledata_v4/SH.Ts+dSST.csv) data come from [NASA GISS](https://data.giss.nasa.gov/gistemp/). Each historical row lists year, then November, December and annual values in that regional order. The 2026 row holds January through November in three blocks. These calculations do not attribute warming to a particular cause.

## Check the result

The [input](data.txt) matches the bytes embedded in the [script](verify.py). Both SHA-256 digests match the Gemini delivery. The [reported output](reported-output.txt) comes from Gemini’s report. Independent numerical replication is pending. Run from this directory with Python 3.11 or later using the standard library.

```sh
shasum -a 256 -c SHA256SUMS
python3 verify.py
```
