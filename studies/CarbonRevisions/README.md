# When historical carbon accounts change sign

[中文](README.zh-CN.md) · [312 trade comparisons](revisions.csv) · [Peak years](peak_years.csv) · [Land-use changes](land.csv) · [Source versions](sources.csv)

**Keeping the economies and years fixed, 312 of 3,828 estimates of net CO₂ embodied in trade switch sign between the 2024 and 2026 archives.** The 312 observations span 62 of 116 economies with complete data in 1990–2022. In 109 cases both absolute net values exceed 5% of the corresponding territorial estimate.

For Greece, all 13 years from 2010 to 2022 move from negative to positive. The three estimates for 2022 were −9.406, +13.726 and +15.148 million tonnes of CO₂ in the 2024, 2025 and 2026 archives. Across the 312 changes, 303 signs already agree with the later value in the 2025 archive, eight match the earlier one and one is zero at published precision.

The comparison uses the reported net trade field, equal within rounding to consumption-based emissions minus territorial emissions. Positive values indicate net imports of embodied CO₂. The units are million tonnes. Historical revisions describe changes in estimates. They do not show that historical trade itself changed. The [Global Carbon Budget 2025 supplement](https://essd.copernicus.org/articles/18/3211/2026/essd-18-3211-2026-supplement.pdf) describes supply-chain modelling. The exact cause of each change remains unresolved.

## Which estimate moved the balance?

We [substitute one component at a time](components.csv). Replace consumption with the newer estimate and leave the older territorial value in place, then do the reverse. In 262 cases only the consumption substitution produces the new sign. In 21 only the territorial substitution does. In 11 either substitution suffices. In 18 both values must change. One case is within 0.002 million tonnes of zero under at least one substitution.

**All 109 changes above the 5% threshold fall in the consumption-only category.** None is near zero under that test. This is accounting arithmetic. Both estimates may have changed and can depend on common inputs. The calculation cannot identify which underlying model updates were responsible.

## Two other checks

* In the same 116 economies, 17 consumption-based peak years shift at least five years. Eight territorial peak years do. Requiring each edition's peak to exceed its own estimate for the other edition's peak year by at least 5% leaves nine and zero respectively. With centred three-year means the corresponding numbers are seven and zero. Ties go to the earliest year. These peaks refer to the fixed historical window.
* For land-use change alone, 197 economies have complete coverage. Nine cumulative totals change sign. Two have absolute totals exceeding 100 million tonnes in both editions. This component cannot establish an economy's total net emissions.

## Replication

Run `python3 offline.py` with Python 3.10+ in the extracted folder. Decimal arithmetic regenerates all four result tables from [annual4.csv](annual4.csv). In revisions.csv the column `when` indicates the first sampled edition with the new sign, with a separate zero category. The 2023 snapshot is provided as an earlier comparison.

The [Our World in Data dataset](https://github.com/owid/co2-data) compiles Global Carbon Budget estimates. The [manifest](sources.csv) records all four sampled commits, data files, codebooks and original SHA-256 hashes. With internet access, `python3 rebuild.py --download` retrieves the eight original files and compares the combined extract byte for byte. The code and interpretation here are independent of the publishers.
