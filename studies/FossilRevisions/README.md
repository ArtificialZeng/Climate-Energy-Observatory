# How close could the projected fall in fossil CO₂ come to zero?

[English](README.md) · [简体中文](README.zh-CN.md) · [Index / 索引](../../README.md) · [Python](verify.py) · [Reported output / 日志](reported-output.txt) · [SHA-256](SHA256SUMS)

**The 2024 revision pattern would erase nearly nine tenths of the projected decline.** In Gemini's calculation, the central estimate for 2026 moves from −0.4% to −0.043%. That leaves a very small decline. None of the four historical patterns reverses the sign at the published central values.

| Revisions taken together from | Change in growth, percentage points | Resulting growth in 2026 | Stress range, % |
|---|---:|---:|---:|
| 2022 | +0.0240 | −0.3760% | −0.5253 to −0.2267 |
| 2023 | +0.2652 | −0.1348% | −0.2841 to +0.0145 |
| 2024 | +0.3569 | −0.0431% | −0.1923 to +0.1062 |
| 2025 | +0.1387 | −0.2613% | −0.4106 to −0.1120 |

## Why the sign is fragile

Take the 2024 row. Coal and oil growth were revised up by 0.7 and 0.4 percentage points. Gas and cement growth were revised down by 0.1 and 1.1 points. A revision **1.12 times** as large across all four categories would bring the 2026 projection to zero under the same assumptions.

The last column lets the global baseline and every initial and updated category growth rate move independently by up to 0.05 percentage points. Two intervals include zero. This deliberate precision test uses a common width even where a source prints more digits. It gives no probability. The [2026 Global Carbon Budget preprint](https://essd.copernicus.org/preprints/essd-2026-895/) already reports a range from −1.5% to +0.6%.

## Rebuild the comparison

1. For each year, pair the growth projection in that year's budget with the estimate for the same year in the next edition. See the projection and final-year sections of the [2022](https://essd.copernicus.org/articles/14/4811/2022/), [2023](https://essd.copernicus.org/articles/15/5301/2023/), [2024](https://essd.copernicus.org/articles/17/965/2025/), [2025](https://essd.copernicus.org/articles/18/3211/2026/) and [2026](https://essd.copernicus.org/preprints/essd-2026-895/) editions. Keep the four revisions from each year together.
2. In the [2026 workbook](https://globalcarbonbudget.org/download/3700/?tmstv=1793961822), take 2025 coal, oil, gas and cement emissions from *Fossil Emissions by Category*. Divide each by 2025 global fossil emissions after deducting cement carbonation in *Global Carbon Budget*. Hold the other components fixed. The weights need not sum to one.
3. Add the weighted revisions to −0.4%. A single nonnegative central result would refute the claim. In 2027, compare the next estimate for 2026 with the projection and test whether the weighted revision reaches +0.4 points. The headline total can also change through other components and accounting revisions.

Run `python3 verify.py` with Python 3.9 or later. Inputs are embedded. The [log](reported-output.txt) includes checks using direct aggregate revisions and artificial combinations across years. Those combinations are excluded from the main test.

Gemini App supplied the code, output and self-check. We checked the program digest and matched the primary inputs to the frozen transcription. Independent replication and the 2027 update are pending.
