# Did households in early data center hubs see a bigger price increase than businesses?

[English](README.md) · [简体中文](README.zh-CN.md) · [Index / 索引](../../README.md)

**The residential price comparison changes sign when the benchmark changes.** In Gemini’s provisional analysis, the five states that hosted the largest US data center markets in 2019 had a larger acceleration in residential unit prices than the other 46 jurisdictions. Compare households with businesses within each state first, and the five states come out below the rest. The exported code differs from the declared file by seven bytes.

## What was measured

[Figure 1 of the 2019 market survey](https://netchoice.org/wp-content/uploads/2020/07/Maryland-Data-Center-Report-2020.pdf#page=21) identifies Northern Virginia, Dallas, Silicon Valley, Chicago and Phoenix. We assign those markets to VA, TX, CA, IL and AZ. [EIA annual sales data](https://www.eia.gov/electricity/data/state/) cover all 50 states and DC. The [workbook](https://www.eia.gov/electricity/data/state/xls/861/HS861%202010-.xlsx) lists average cents per kWh for residential, commercial and industrial users in columns F, J and N of *Total Electric Industry*. Each row of the extract gives these prices in that order for 2013, 2019 and 2025.

Take the natural log of residential price divided by the comparator price. Subtract the 2013–19 change from the 2019–25 change. Compare the equal-weight mean of those differences for the five states with the mean elsewhere. For the residential-only check, use the log of residential price alone. Units below are log differences.

| Benchmark | Five states minus rest | Range from rounding |
|---|---:|---:|
| Commercial | −0.01509 | −0.02189 to −0.00828 |
| Industrial | −0.03807 | −0.04642 to −0.02973 |
| Residential alone | +0.02563 | — |

The prespecified claim required both relative measures to be positive in the full sample and after removing any one jurisdiction. The industrial comparison remained negative in all 52 cases even at its upper rounding bound. The residential-only comparison changed to −0.00941 without California. The other five-state combinations in the log serve as descriptive comparisons.

## Limits

These averages can change as the mix of customers changes. They cannot establish who paid for new grid infrastructure. The analysis lacks site-specific contracts, individual bills and a measure of AI load. State regulators could compare actual tariffs and cost allocations. See the [Virginia sales analysis](https://www.eia.gov/TODAYinENERGY/detail.php?id=67664) and [MIT work on grid costs](https://ceepr.mit.edu/workingpaper/who-pays-for-growth-evidence-from-datacenters-and-the-grid/).

## Check the result

The [input](data.txt) matches the bytes embedded in the [script](verify.py). **The code digest differs.** The delivered report specifies 14,731 bytes with SHA-256 `0686a2e1adaa0159e6ef55b08c7910ec200655a1228829ef046b2de13dcff125`. The exported source parses but contains 14,724 bytes with SHA-256 `9e32813a1153099d843318d211337415b3e9020f3ebb5da2d6ac20a207a600bc`. The 2,704-byte input matches the original frozen extract. Treat the results as provisional. The [reported output](reported-output.txt) comes from Gemini’s report. Independent numerical replication is pending. Run from this directory with Python 3.11 or later using the standard library.

```sh
shasum -a 256 -c SHA256SUMS
python3 verify.py
```
