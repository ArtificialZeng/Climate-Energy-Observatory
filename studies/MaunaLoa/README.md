# Will the first-half CO₂ increase at Mauna Loa exceed 4 ppm?

[简体中文](README.zh-CN.md) · [Analysis](co27_audit.py) · [Reported output](reported-output.txt) · [Collection](../../README.md)

**The model gives 3.24 ppm for 2027, below the 4 ppm alert threshold.** The test concerns the difference between the January–June averages in 2027 and 2026. It was specified before the analysis, using observations through November 2026. The outcome remains unknown.

Adding the station’s recent CO₂ readings to the ocean temperature model reduced its reported mean absolute error by 29.3% over 37 historical forecasts. The combined model still failed the fourth condition, so this study issues no record alert.

| Condition | Gemini’s reported result | Decision |
| --- | --- | --- |
| Cut the ocean model’s error by at least 10% | 0.4223 to 0.2985 ppm | Pass |
| Beat the trailing ten-year baseline | 0.2985 vs 0.4810 ppm | Pass |
| No previous first-half increase above 4 ppm | Highest in 1960–2026 was 3.5983 ppm in 2016 | Pass |
| Combined model forecasts more than 4 ppm | 3.2431 ppm | Fail |

The 2026 autumn Niño 3.4 anomaly of 2.72 °C exceeds the training maximum of 2.32 °C. A conventional 95% prediction interval of 2.48–4.00 ppm reaches **4.0048** before rounding. A second interval based on past forecast errors spans 2.41–4.07 ppm. Both include outcomes above 4. The record could still fall. Neither interval guarantees coverage under these unusual conditions.

## How to score the forecast

When [NOAA GML](https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.txt) first reports June 2027, save the release and its date. Take the arithmetic mean of the six unadjusted monthly averages for January–June in each year, using the same release. Subtract the 2026 mean from the 2027 mean. Record the error relative to 3.2431 ppm and compare with 4 ppm and the largest earlier first-half increase. Mark any interpolated months. Keep later revisions separate and use [Scripps](https://scrippsco2.ucsd.edu/) as a cross-check, noting shared historical observations.

The [UK Met Office outlook](https://www.metoffice.gov.uk/research/climate/seasonal-to-decadal/seasonal-forecast/forecasts/co2-forecast-for-2027) gives an annual forecast using another series. The time windows differ. This station-level study cannot establish changes in worldwide emissions or carbon sinks.

## Historical test and inputs

For each target year from 1990 to 2027, the baseline is the average of the ten preceding first-half increments. Two linear regressions with intercepts predict the departure from that baseline. The first uses the preceding September–November Niño 3.4 mean. The second adds the year-over-year CO₂ change for those same autumn months minus the baseline. Each fit starts in 1970 and ends the year before the target. The 1990–2026 comparison uses revised historical data and does not reconstruct the releases available in each forecast year.

* [CO₂ data](gml.csv) contain six selected fields from the [NOAA monthly series](https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.txt), released December 16, 2026. Credit goes to Xin Lan, NOAA Global Monitoring Laboratory, and Ralph Keeling, Scripps Institution of Oceanography. The earliest readings came from C. David Keeling at Scripps. The volcanic interruption shifted measurements to Maunakea from December 2022 to early July 2023. See the [NOAA data notes](https://gml.noaa.gov/ccgg/trends/data.html).
* [Ocean data](psl.csv) contain the 1958–2026 rows of [NOAA PSL’s monthly Niño 3.4 index](https://psl.noaa.gov/data/correlation/nina34.anom.data). The archived series uses ERSST v6 anomalies relative to 1981–2010. The December 2026 value of −99.99 denotes missing data.

With Python 3.10 or later and NumPy, pandas and SciPy installed, run the following from this directory.

```sh
python3 co27_audit.py --gml gml.csv --psl psl.csv
```

Gemini provided the analysis, script and reported output. Publication checks covered input hashes, source formatting and syntax, and the stated decision rule. The numerical results have not been independently rerun.
