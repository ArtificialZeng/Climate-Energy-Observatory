# Do the forecast numbers and the word “underprediction” agree?

[English](README.md) · [简体中文](README.zh-CN.md) · [Index / 索引](../../README.md)

The UK Met Office’s [2027 forecast](https://www.metoffice.gov.uk/research/climate/seasonal-to-decadal/seasonal-forecast/forecasts/co2-forecast-for-2027) describes the previous forecast of a 2.37 ppm increase as a likely “underprediction” just before Table 4. **On a common calendar-year baseline, the newer central figures point the other way.** The implied rise is about 1.66 ppm. This finding concerns the wording of a retrospective assessment. The numerical 2027 outlook can still be internally consistent.

## Reconstruct the baseline

| Quantity | CO₂ in parts per million |
|---|---:|
| Published 2027 mean and increase | 432.2 and 3.51 |
| Implied 2026 mean, by subtraction | 428.69 |
| Scripps 2025 mean from 12 monthly values | 427.0292 |
| Implied 2026 increase | 1.6608 |
| [Original 2026 forecast](https://www.metoffice.gov.uk/research/climate/seasonal-to-decadal/seasonal-forecast/forecasts/co2-forecast-for-2026) | 2.37 |

Allow half a unit in the final displayed digit of each input. Gemini reports the implied increase minus the original forecast lies between −0.7742 and −0.6442 ppm. The range describes rounding alone. The forecast uncertainty bands address a different question. Alternative baselines, observation revisions and the intended meaning of the text warrant separate checks.

## A test for December

With the January–November 2026 readings fixed, the December Scripps mean would have to **exceed 434.12 ppm** for the calendar-year increase to exceed 2.37 ppm. From November that would require more than 5.03 ppm. The largest of 68 historical changes in this extract was 1.85 ppm. These comparisons give no probability for December. If any earlier monthly reading changes, recompute the cutoff. Record a wording change separately from the observation.

## Source map

F27, F26 and O26 follow Tables 3 and 4 of the 2027 page. S and H use column 5 of the [Scripps monthly series](https://keelinglabsites.ucsd.edu/websitedataco2/monthly_in_situ_co2_mlo.csv), including November–December pairs dating to 1958. See the [station record](https://scrippsco2.ucsd.edu/data/primary-mauna-loa-co2-record/) for the temporary relocation. N uses the [NOAA monthly series](https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.csv) separately. This audit covers one site. Neither the final annual error nor a Met Office correction has been established.

## Check the result

The [input](data.txt) matches the bytes embedded in the [script](verify.py). Both SHA-256 digests match the Gemini delivery. The [reported output](reported-output.txt) comes from Gemini’s report. Independent numerical replication is pending. Run from this directory with Python 3.11 or later using the standard library.

```sh
shasum -a 256 -c SHA256SUMS
python3 verify.py
```
