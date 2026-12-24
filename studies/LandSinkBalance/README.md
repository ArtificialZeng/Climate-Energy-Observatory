# Did the 2025 rebound make up for the two preceding years?

[English](README.md) · [简体中文](README.zh-CN.md) · [Index / 索引](../../README.md) · [Inputs / 输入](extract.py) · [Python](analysis.py) · [Reported output / 日志](reported-output.txt) · [SHA-256](SHA256SUMS)

**The answer changes with the treatment of the carbon budget imbalance.** Against the 2015–2022 average, Gemini reported a cumulative surplus of 1.262 billion tonnes of carbon when none of the imbalance was attributed to land. Assigning all of it to land gave a deficit of 0.980 billion tonnes. The proposed minimum deficit of one billion tonnes fails.

| Baseline years | Deficit with no allocation (GtC) | Deficit with full allocation (GtC) | Share where the sign changes |
|---|---:|---:|---:|
| 2013–2022 | −1.069 | +1.221 | 46.7% |
| 2015–2022 | −1.262 | +0.980 | 56.3% |
| 2016–2022 | −0.773 | +1.493 | 34.1% |

Negative values mean more carbon was taken up than the baseline implies. These are accounting scenarios. The sign changes do not identify which share is physically correct. A rebound in annual uptake, as discussed by [Ciais et al.](https://arxiv.org/abs/2609.34226), can coexist with a cumulative shortfall.

## Test

For each year calculate net uptake as land sink minus land-use emissions plus a fixed share of the budget imbalance. Keep this share between zero and one and identical across the reference years and 2023–2025. Subtract the three-year total from three times the reference mean. The difference is linear in the share, so its extrema occur at the endpoints. Every reference window had to meet the 1 GtC minimum throughout the interval. One counterexample suffices.

The imbalance reflects uncertainty throughout the budget. The table gives no probability distribution and cannot establish permanent carbon losses. A comparable atmospheric inversion could test the inferred net land flux. That comparison should document any shared atmospheric observations.

## Source and replication

Use [Friedlingstein et al., Global Carbon Budget 2026](https://doi.org/10.5194/essd-2026-895) and its [data hub](https://globalcarbonbudget.org/the-data-hub-2026/the-latest-gcb-data-2026/). Save the [workbook](https://globalcarbonbudget.org/download/3700/?tmstv=1793961822) as `gcb.xlsx` in this folder. See the Summary sheet and the source credits for columns A–H of Global Carbon Budget, including Lan et al. for atmospheric growth. With Python 3 and openpyxl, run `python3 extract.py` and then `python3 analysis.py`. A later workbook with a different digest requires a separate analysis.

**Replication pending.** The 2005–2025 input matched the workbook transcript byte for byte. The decoded Gemini App program passed a syntax check, but its source digest differed from the reported value. This copy reads the same transcript locally in place of embedded data. The selected log comes from the original report. We have not independently recomputed the results.

The report gave the source SHA-256 as `dbcc537765f15e5e38263b2aaff4c16c0a257bd3bc4d1e9c614a09d923269e7c`. The decoded source gave `1abb5055faf27cb82a88759a0a2ada9b5aa1b0c6c499ee4f3ce833ba8901ec63`.
