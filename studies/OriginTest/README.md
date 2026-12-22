# Seven carbon trade sign conflicts, reconstructed from fuel data

[中文版](README.zh-CN.md) · [Interactive comparison](OriginTest.html) · [240 comparisons](direction.csv) · [All model choices](variants.csv) · [Source addresses and hashes](origin_sources.csv)

In the 2026 Global Carbon Budget national fossil workbook, **seven of 240 economy-year records point to both net imports and net exports** depending on how the columns are combined. A fuel adjustment identifies all seven with no extra flags in this sample. It uses an earlier source label, reported fuel estimates, energy growth and the current transfer column. No historical workbook discrepancy is fitted. We inspected the outcomes before developing the rule. This is an exploratory reconstruction.

## A check readers can do by hand

For Malaysia in 2024, reverse the sign of the transfer in DO44 and convert MtC to Mt CO₂. Multiply the original MtC by 3.664. The result is +5.27095. Consumption DO44 minus territorial emissions DO187 in their respective worksheets gives −8.08687. The gas adjustment is −13.35621, giving −8.08526. The reconstructed value is still 1,608 tonnes away. Positive means net imports of emissions embodied in trade.

| Economy | Year | Transfer × −1 | Consumption − territory | Reconstructed | Absolute error (tonnes) |
| --- | --- | ---: | ---: | ---: | ---: |
| Argentina | 2023 | +6.68348 | -2.56706 | -2.56642 | 640 |
| Jamaica | 2023 | +0.83157 | -0.05881 | -0.19149 | 132,673 |
| Malaysia | 2023 | +9.16349 | -3.40782 | -3.40630 | 1,513 |
| Argentina | 2024 | +3.36784 | -5.95016 | -5.94937 | 793 |
| Jamaica | 2024 | +0.88736 | -0.01267 | -0.15477 | 142,099 |
| Malaysia | 2024 | +5.27095 | -8.08687 | -8.08526 | 1,608 |
| Oman | 2024 | +0.18867 | -0.60154 | -0.60280 | 1,258 |

All signed columns are in Mt CO₂. [The workbook extract](cells.csv) gives sheet addresses and the original MtC values. The convention for the transfer sign matches all 8,012 comparable rows within 2,000 tonnes in the 2024 and 2025 releases. The sign test uses a strictly negative product, with no magnitude cutoff.

## Two separate questions

1. **Which economies have a large discrepancy?** Flag any coal, oil or gas entry labelled exactly `UN energy` for 2022 in the GCB2025v15 source file. In each of 2023 and 2024, 66 of 69 flagged economies exceed 2,000 tonnes in absolute discrepancy. Only Togo among the other 51 exceeds it. Azerbaijan, Mozambique and Saudi Arabia fall below that cutoff despite the label. For the 2021 observation in the same workbook, none of the 120 exceeds it. [Years and releases](panels.csv) · [Alternative labels](labels_test.csv) · [Cutoffs](threshold.csv)
2. **Do the signs disagree?** Add the estimated adjustment to the current transfer after reversing its sign. Compare the resulting direction to that starting value. Evaluate the flag against the direction actually given by consumption minus territory. These operations use the 2026 workbook. The two tests have different inputs and different outcomes.

For each flagged fuel, let F22, F23 and F24 be national fossil CO₂ in GCB2026v11. Let P22 be the prior GCB2025v15 value. The Energy Institute ratios x and y divide 2023 energy by 2022, and 2024 by 2023. In 2023, use the 2022 base times x minus F23. In 2024, sum the fuel adjustments below. Economies with no flagged terms receive zero.

| Method | 2024 adjustment per term | Mean absolute error (Mt CO₂) | 2024 conflicts found | Extra flags |
| --- | --- | ---: | ---: | ---: |
| A | (F22 × x − F23) × y | 0.245 | 4 | 0 |
| B | F22 × x × y − F24 | 0.282 | 4 | 0 |
| C | P22 × x × y − F24 | 2.793 | 3 | 1 |
| D | (P22 × x − F23) × y | 2.783 | 3 | 1 |
| Zero | 0 | 1.924 | 0 | 0 |

We chose A for the main display because its mean error is smallest across the 120 rows. The [analysis plan](protocol71.txt) documents what was already known. The sign comparisons and sensitivity checks followed the magnitude tests. All 110 selected terms have inputs. Of these, 52 use national energy series and 58 use regional proxies. The [mapping](energy.py) carries over from FuelTrace. See [terms and Excel ranges](source_terms.csv), [component sources](vintage_sources.csv), [estimates](estimates.csv) and [error measures](accuracy.csv).

## What can fail

- The same four economies account for all seven cases. Holding the 2023 adjustment fixed also finds all seven. Restricting inputs to national energy series misses Jamaica twice. Solving backward from consumption minus territory adds a false flag for Tunisia in 2024. [Controls](variants.csv)
- For 2024, method A reduces mean absolute error by 87.25% relative to the zero baseline, or 79.75% after removing China. Its largest error is 9.23 Mt in Bangladesh. Among the 67 above the cutoff, 12 match within 2,000 tonnes and none within ten tonnes. Methods C and D have more near-exact matches and much larger average errors. [Every case](cases.csv) · [Excluding large gaps](trim.csv)
- Broader adjustments can lack valid ratios. [Sensitivity results](sensitivity.csv) report the omitted economies and the zero baseline for the same subset. This test uses shared upstream data, two correlated years and a proxy mapping developed with examples in view. It cannot identify the compiler's actual procedure, establish which series to use or show a change in global emissions.

## Reproduce offline

Run in the extracted folder using Python 3.10 or newer. The main checks use the standard library.

```sh
python3 scoring.py
python3 robustness.py
python3 variants.py
python3 rawtest.py
python3 verify.py
python3 generate.py
```

The verification regenerates the adjustments in an empty directory with the national balance workbook and its extract absent. For an additional raw workbook pass, obtain the nine files under the exact local names in [the manifest](origin_sources.csv), verify the hashes and run `python3 rawtest.py --raw` with openpyxl. This reads the two Excel workbooks independently of the main CSV calculation, checks the three label extracts, and compares all 240 rows within 20 tonnes. It shares the fuel grouping and geographic map. The underlying workbooks are excluded.

## Sources

Global Carbon Project, [National Fossil Carbon Emissions 2026 v0.1](https://meta.icos-cp.eu/objects/Zwy3Vk45XdhwcM2gGmo2QuPw). Andrew and Peters, [GCB2025v15](https://zenodo.org/records/17417124), [GCB2026v11](https://zenodo.org/records/23667912) and [GCB2024v18](https://zenodo.org/records/14106218), CC BY 4.0. Printed page 28 of the GCB2026v11 methods discusses the use of direct UN energy estimates. It does not attribute these discrepancies to a particular procedure. Energy Institute, [Statistical Review of World Energy 2026](https://www.energyinst.org/statistical-review/resources-and-data-downloads), via [OWID snapshot metadata](https://github.com/owid/etl/tree/master/snapshots/energy_institute/2026-06-30). Original terms apply. This package contains extracts, derived ratios, transformations and independent calculations.
