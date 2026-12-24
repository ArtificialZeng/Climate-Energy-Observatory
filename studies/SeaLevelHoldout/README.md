# Which sea-level trend predicted the next eight years best?

[中文](README.zh-CN.md) · [Annual predictions and signed errors](holdout-mm.csv) · [Reported output](reported-output.txt) · [Climate index](../../README.md)

**The answer changed when the historical data were revised.** Using satellite measurements available in 2018, the 25-year straight line had the lowest reported mean absolute error for 2018–2025. The quadratic curve came last. When fitted to the same historical years in the 2026 release, the quadratic came narrowly first on the eight-year average. That advantage survived only two of eight omissions.

| Training data and reference years | 25-year line | 10-year line | Quadratic |
|---|---:|---:|---:|
| **2018 release, 2015–2017** | **2.971** | 4.169 | 4.978 |
| 2018 release, 2013–2017 | 4.621 | **3.278** | 3.817 |
| 2018 release, 2017 alone | 4.477 | **1.462** | 2.320 |
| 2026 release, 2015–2017 | 3.426 | 3.447 | **3.400** |

All entries are mean absolute errors in millimetres reported by Gemini. Independent replication is pending. The first row is the primary comparison. The remaining rows change one choice at a time.

## What was tested

Use the University of Colorado Sea Level Research Group’s [2018 release 1](https://sealevel.colorado.edu/data/2018rel1) for training and [2026 release 3](https://sealevel.colorado.edu/data/2026rel3) for scoring. The files describe global mean sea level with seasonal signals and glacial isostatic adjustment removed. Keep decimal years from 1993 up to, but excluding, 2018 for the old file and 2026 for the new file.

1. Group by integer year, average samples without interpolation and give each annual mean equal weight. Fit a line and quadratic for 1993–2017 and a second line for 2008–2017 by least squares with intercepts.
2. Subtract each model’s own fitted mean over 2015–2017 from its predictions. Subtract the corresponding observed mean in the newer release from the observations. This removes arbitrary level offsets while retaining sensitivity to unusual reference years.
3. Compare mean absolute errors for 2018–2025 and omit each test year once without refitting. The quadratic had to beat both lines in the full comparison and in every omission. It won **zero of eight** omissions with the original archive. Even after dropping 2025, the reported gap to the long line was 1.228 mm.

This retrospective test reconstructs forecasts. The archive authors did not issue these three forecasts. The eight years form a single correlated interval. Climate variability, changes of satellite and processing revisions can affect the ranking. The result cannot establish whether the ocean is physically accelerating or determine local coastal risk. See [Nerem et al.](https://doi.org/10.1073/pnas.1717312115) for the separate question of physical acceleration.

## A check for 2027

The original fits give **34.48 mm** for the long line, **47.85 mm** for the short line and **51.90 mm** for the quadratic. Once a complete 2027 release is available, compare those values with its 2027 mean minus its own 2015–2017 mean. A second analysis could use archived NASA products with equivalent adjustments. Both processing chains share satellite observations. The NASA check remains open.

## Reproduction notes

Use Python 3.8 or later from this directory. The [input builder](prepare.py) checks both original file digests. It recreated the supplied input byte for byte.

```sh
curl -fsSLO https://sealevel.colorado.edu/files/2018_rel1/sl_ns_global.txt
curl -fsSLO https://sealevel.colorado.edu/files/2026_rel3/gmsl_2026rel3_seasons_rmvd.txt
python3 prepare.py > sl01_input.txt && python3 sl01_eval.py sl01_input.txt
```

The [exported program](sl01_eval.py) passed a syntax check and matched the reported SHA-256, `5b064538a3a7c05051f44bfdc198886567b7ce52005ed5287579cb11c5c00550`. We did not rerun the analysis. The CSV transcribes the reported annual values, with errors defined as prediction minus observation.

Two labels in the original output require care. The failure message includes a fixed win count, so use the eight individual omission rows. The exploratory search stores the first passing reference length only. It cannot establish the printed claim that every longer reference period also passes. Neither label supplies evidence for a general forecasting rule.
