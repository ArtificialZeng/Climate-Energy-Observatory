# Seven conflicting carbon trade balances in one release

[中文版](README.zh-CN.md) · [Interactive report](BalanceCheck.html) · [Seven cases](opposite.csv) · [All matches](balance.csv) · [Land-use test](land.csv)

The 2026 national fossil workbook gives opposite directions for Argentina, Jamaica and Malaysia in both 2023 and 2024, and Oman in 2024. The consumption sheet names the territorial sheet as its reference. With imports positive, compare consumption minus territorial emissions against the negative of the transfers sheet. The sign convention is empirical. Both calculations agree within 0.002 MtCO₂ throughout 8,012 matching rows in the 2024 and 2025 releases.

## Trace one row

For Malaysia in 2024, look up DO187 on *Territorial Emissions*, DO44 on *Consumption Emissions* and DO44 on *Emissions Transfers*. Multiply MtC by 3.664 as directed in the workbook. Subtraction gives −8.087 MtCO₂ and negating transfers gives +5.271. The gap is 13.358 MtCO₂. Four of the seven cases exceed 1 MtCO₂ in absolute value on both sides.

| Data year in the 2026 release | Matched | Gap > 0.002 Mt | Gap > 1 Mt | Opposite signs |
|---|---:|---:|---:|---:|
| 1990–2021 | 3,827 | 0 | 0 | 0 |
| 2022 | 120 | 50 | 2 | 0 |
| 2023 | 120 | 67 | 25 | 3 |
| 2024 | 120 | 67 | 26 | 4 |

The tolerance of 2,000 tonnes tests numerical agreement only. The largest discrepancy in 2024 is China at 86.58 MtCO₂, with net exports under both calculations. The 2023 release has 94 discrepancies above tolerance and no opposite signs. The [four-release panel](editions.csv) also holds 118 economies fixed from 1990 through 2021. Matching uses economy and observation year. Regional groups, aviation, shipping, world totals and missing triples are excluded. A strict sign change requires a negative product before rounding.

All 360 rows in [the outside comparison](against_sources.csv) match the 2026v11 Zenodo territorial totals and the subtraction result matches both OWID extracts within tolerance. These sources share upstream data. Nothing here establishes a correct balance, a cause, missing global emissions or a physical trade reversal. Confirmation would require knowing which territorial baselines and allocation rules the producers used.

A separate [revision check](overlap.csv) holds 116 economies and 1990–2022 fixed. Comparing the 2024 and 2026 releases yields the same 312 switches in 3,828 cells via OWID trade, workbook subtraction and negated transfers. Agreement on switches does not imply numeric equality.

[Matched subtotals](subtotals.csv) point in opposite directions in 2023 and 2024. The latter year gives −64.742 and +47.779 MtCO₂. Removing one economy at a time preserves the conflict in [98 out of 120 tests](omissions.csv). These are sample subtotals. The workbook’s World row balances.

For 53 national gaps exceeding 1 MtCO₂ in the 2026 release, [no single available fossil category](nearest.csv) matches the absolute gap within 0.1 MtCO₂. This rules out only an exact one-category numerical match at that tolerance. Test it with `python3 component.py` after `audit.py`.

## Land-use change

The [documented reporting change](https://github.com/owid/co2-data/blob/e830f0992c29d9d587330ac6c076a149315bc5a1/README.md#changelog) from BLUE to the mean of BLUE, OSCAR and LUCE reproduces every annual OWID observation within 0.001 MtCO₂ for 197 economies over 1990–2022 in each of three editions. Of nine cumulative sign switches between 2024 and 2026 editions, only Sweden and North Korea switch under either fixed rule. Kazakhstan and Uzbekistan show a switch in the published comparison and none under either fixed rule in all [four windows](windows.csv). This concerns the land-use component alone. The windows were explored after seeing the data.

## Reproduce

Run from this directory with Python 3.10 or newer. No packages are needed.

```sh
python3 audit.py
python3 verify.py
python3 render.py
```

The spreadsheets are described in [originals.csv](originals.csv) and the outside sources in [refs.csv](refs.csv), with URLs and SHA-256 fingerprints. To validate from originals, place all referenced files here using their listed filenames and run `python3 verify.py --raw`. It checks all seven Excel packages directly in XML, validates 129,912 cells by label, year, value and address using [the name mapping](names.csv) and rebuilds both outside extracts. A changed live catalog will fail the fingerprint check. The frozen extracts allow offline replication. Values in [cells.csv](cells.csv) are in MtC, all analytical outputs in MtCO₂. Published OWID values retain their source precision. Decimal arithmetic precedes display rounding.

Data credits include Friedlingstein et al., [Global Carbon Budget 2026](https://globalcarbonbudget.org/the-data-hub-2026/the-latest-gcb-data-2026/), [ICOS national fossil workbook v0.1](https://meta.icos-cp.eu/objects/Zwy3Vk45XdhwcM2gGmo2QuPw), [earlier releases](https://globalcarbonbudget.org/archive/), Andrew and Peters [2026v11](https://zenodo.org/records/23667912), [Our World in Data](https://github.com/owid/co2-data) and [Peters et al.](https://doi.org/10.5194/bg-9-3247-2012). Original source terms apply.
