# Reconstructing carbon-accounting discrepancies from fuel use

[中文版](README.zh-CN.md) · [Interactive report](FuelTrace.html) · [67 results](replay.csv) · [Controls](controls.csv) · [Technical questions](Questions.md)

In the Global Carbon Budget 2026 national fossil workbook, 67 of 120 matched economies have a discrepancy exceeding 2,000 tonnes of CO₂ for 2023. Using 2022–23 accounts and energy growth factors from the 2026 Statistical Review of World Energy, we reconstruct the **size of the 2024 discrepancy within ten tonnes in 58 of 67 economies**. All nine failures remain visible. This is a retrospective numerical check of related data products. It establishes neither the cause nor the correct trade balance.

## What is being measured?

The consumption sheet names territorial emissions as its reference. Treat positive values as net imports of emissions embodied in trade. Compare consumption minus territorial emissions with the negative of the reported transfer. This sign convention agrees within 2,000 tonnes for all 8,012 matched national rows in the 2024 and 2025 workbook editions. In the original 2026 workbook, the gap in million tonnes of CO₂ is

```
d = (Consumption Emissions + Emissions Transfers − Territorial Emissions) × 3.664
```

The rows are matched by economy and observation year. Aggregates are excluded. The official workbook uses million tonnes of carbon. [Raw cell values and addresses](cells.csv) and [the four-release comparison](balance.csv) are included.

## A selection rule that does not use the 2024 answer

The procedure was developed after inspecting examples. [The specification](design68.txt) and [checksums](precheck68.sha) capture the method used for the full comparison. This is not a preregistered forecast. The two-fuel cases are fitted to both historical years.

1. Use national coal, oil and gas emissions F from version 2026v11. Use annual growth multipliers g from the Energy Institute's exajoule series. Where a national series is missing use the stated regional proxy. See [mapping and ratios](energy_ratios.csv) and [code](energy.py). These assignments are analytical approximations.
2. For each fuel add the whole 2022 gap to F22. The implied 2023 term is (F22 + d22) × g23 − F23. Prefer the closest single-fuel fit if the error is at most 0.00001 MtCO₂. That is ten tonnes.
3. Otherwise choose two fuels. Require their 2022 offsets to sum to d22 and their propagated 2023 terms to sum to d23. Reject nonpositive implied amounts. Minimize the sum of absolute 2022 offsets. [The choices](selection.csv) stay identical when the code runs with every 2024 and later row and all g24 values removed.
4. Multiply each resulting 2023 term by g24 and add. Compare with d24 only after selection. The estimation uses contemporary 2024 energy data. No reported 2024 fossil emissions or national balances enter the selection.

| Group or control | Within 1 tonne | Within 10 tonnes | Total |
|---|---:|---:|---:|
| Main reconstruction | 52 | 58 | 67 |
| Direct national factors | 18 | 20 | 26 |
| Includes regional proxy | 34 | 38 | 41 |
| Single fuel | 37 | 37 | 37 |
| Two fuels | 15 | 21 | 30 |
| Unchanged 2023 discrepancy | 0 | 0 | 67 |
| Repeat 2023 growth | 0 | 0 | 67 |
| Repeat 2022 growth | 0 | 0 | 67 |

An independent implementation in [excel68.py](excel68.py) reads the original Excel files and solves for implied fuel amounts directly. It shares the geography mapping. Both calculations give the same 67 fuel selections and the same 58 successes. In [5,558 substitutions](substitutions.csv) using disjoint area labels for corresponding fuels and unique multiplier vectors per target, 15 pass. These comparisons are dependent. The test does not supply a probability of chance agreement.

**China.** The 2023 difference is −85.343 MtCO₂. The selected coal and gas terms give −86.5802946 for 2024 against −86.5802951 in the workbook. **Bahrain.** The reconstructed value is −3.332 against −0.315. Large countervailing oil and gas terms produce a 3.017 MtCO₂ error. Errors below a tonne describe computational agreement with rounded inputs. They cannot establish real-world precision.

For 2024, both the fuel reconstruction and simply carrying forward d23 reproduce all four sign conflicts when combined with that year's subtraction estimate. The added information concerns magnitude. See [six period comparisons](trendcounts.csv) and [all 61 changes with opposite signs](trends.csv). Repeated periods overlap.

## [Input precision and cancellation](rounding.csv)

Rounding only the annual energy multipliers changes the result. At six decimal places, 58 of 67 cases come within ten tonnes. At four places, 32 do. At two places, only four do. At full precision, 12 of 14 two-fuel cases with the same sign match, compared with 9 of 16 with opposite signs. The groups differ in other ways, so this comparison cannot establish a cause.

## Reproduction

Unzip the archive. From its directory, use Python 3.10 or later with the standard library.

```sh
python3 fit68.py
python3 test68.py
python3 excel68.py
python3 validate68.py
python3 trends.py
python3 precision.py
python3 render_trace.py
```

For a source check install openpyxl separately. Download 2026.xlsx from [originals.csv](originals.csv), zen2026v11.csv from [refs.csv](refs.csv) and the three files in [trace_sources.csv](trace_sources.csv) using the specified filenames and hashes. Run `python3 energy.py`, `python3 excel68.py --raw` and then the offline commands again. The workbook values are checked separately from the CSV calculation. The raw data links are version-specific. Keep the original files if an upstream source changes.

## Sources and scope

Friedlingstein et al., [Global Carbon Budget 2026](https://globalcarbonbudget.org/the-data-hub-2026/the-latest-gcb-data-2026/) and [ICOS national fossil workbook v0.1](https://meta.icos-cp.eu/objects/Zwy3Vk45XdhwcM2gGmo2QuPw). Andrew and Peters, [Global Carbon Project fossil CO₂ dataset 2026v11](https://zenodo.org/records/23667912), including the methodology, printed page 4. Energy Institute, [Statistical Review of World Energy 2026](https://www.energyinst.org/statistical-review/resources-and-data-downloads), using the [OWID archived snapshot metadata](https://github.com/owid/etl/tree/master/snapshots/energy_institute/2026-06-30). Original terms apply. Ratios use coal_tes_ej, oil_tes_ej and gas_tes_ej. The carbon and energy products share underlying data. A close reconstruction is consistent with differences in baselines or updates. It does not establish which production process was used. The discrepancies cannot be added to global emissions.
