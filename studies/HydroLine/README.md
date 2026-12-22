# A year above hydro’s highest month

[中文](README.zh-CN.md) · [Open HydroLine offline](HydroLine.html) · [Monthly figures](months.csv) · [All rolling years](windows.csv)

From November 2025 through October 2026, wind and solar together averaged more electricity per day in **each month** than hydropower did in its strongest month in Ember’s World series starting in January 2019. Of 83 overlapping 12-month windows, only the last passed. The comparison is between monthly averages. It says nothing about hourly reliability.

| File modified in December 2026 | Lowest combined daily average | Highest hydro daily average | Margin | Monthly energy margin |
|---|---:|---:|---:|---:|
| 1 Dec | 14.889 TWh/day | 14.584 TWh/day | 2.09% | 105 GWh |
| 21 Dec | 14.955 TWh/day | 14.595 TWh/day | 2.47% | 229 GWh |

## Why December mattered

December 2025 was the weakest solar month, strongest wind month and weakest combined month of the twelve by daily average. Any pairing of those same monthly rates must include the weakest solar value, and even the strongest wind value can lift it only so far. The actual pairing reached that upper bound. It was the only one of 83 windows to maximize its lowest combined rate in both files. The [reordering experiment](alignment.csv) uses individual components and the main comparison uses the combined series. The two differ by at most 1 GWh in the original monthly rows.

In the newer file, 11,612,160 of the 479,001,600 possible assignments of wind months to solar months cleared the hydro benchmark throughout. Three of twelve [circular shifts](shifts.csv) did so. These descriptive rearrangements preserve each set of monthly daily averages. They do not model real weather, annual energy conserved under changes in month length, or likelihood. The comparisons were chosen after looking at the data.

## Checks that change the story

* February 2026 had just 28 days. By monthly total, its 452.667 TWh of wind and solar barely beat July 2024 hydro at 452.438 TWh. By daily rate, the limiting pair is December 2025 versus July 2024, both 31 days. No annual window passed the share test.
* [Yearly and monthly series](years.csv) disagree. Scaling each fuel’s monthly entries to the corresponding annual totals and carrying the 2025 factors forward for 2026 shrinks the newer daily edge to 0.73%. The monthly energy lead becomes a 7.643 TWh shortfall. This is a hypothetical allocation. [Further checks](controls.csv) cover different carry assumptions and equal additions.
* The two files agree on the direction. Yet changing just Spain’s matched figures back to the earlier file, while leaving all other changes in place, flips the newer monthly energy gap from +229 to −236 GWh. This [arithmetic stress test](counter.csv) is not an official release or a causal explanation.
* [Remove one market](exclusions.csv) from both series and recompute their extrema. Of the 51 markets with complete combined wind and solar, hydro and total generation in all 94 months in the new file, removing China, the US or Germany breaks the daily record test. All three variants still beat concurrent hydro every month of the year. Fixed panels differ from World. See [coverage](panels.csv), [timing by scope](geography.csv) and [changes between files](revisions.csv).

## Reproduction

In a clean copy with Python 3.10+ and its standard library, run these offline commands. Electricity values in the compressed input extracts are integer GWh. Daily figures in CSV tables use GWh per day. The display divides by 1,000 for TWh. The first row is the header when tracing the original CSV record numbers.

```sh
shasum -a 256 -c SHA256SUMS
python3 hydro.py
python3 changes.py
python3 robustness.py
python3 verify.py
python3 render.py
```

The verifier reconstructs 498 rolling comparisons with SQLite, computes counts and bounds with a separate assignment algorithm, and checks shifts, exclusions, annual adjustments and country substitutions. To check the extracts against complete downloads, run the following with the three uncompressed source files in order. File hashes are in [extract.py](extract.py). A hash mismatch indicates a different input.

```sh
python3 extract.py old.csv new.csv annual.csv
python3 verify.py --raw old.csv new.csv annual.csv
```

[Ember monthly data](https://ember-energy.org/data/monthly-electricity-data/) · [Direct CSV](https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_monthly_global.csv) · [Ember annual data](https://ember-energy.org/data/yearly-electricity-data/) · [Annual CSV](https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_yearly_global.csv) · [Methodology, pp. 11–12](https://files.ember-energy.org/public-downloads/ember_electricity_data_methodology.pdf) · [Independent archive of the older file](https://environmentdashboard.org/data/electricity/ember/monthly-mix-world)

File dates are last-modified dates, not separate studies. The older compressed archive was decompressed and matched the earlier download byte for byte. The annual file is dated 1 December. World values incorporate estimates. Later releases can revise past months. The excerpts, calculations, graphics and translations adapt data © Ember under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
