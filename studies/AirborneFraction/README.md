# Did the share of CO₂ left in the air set a record?

[English](README.md) · [简体中文](README.zh-CN.md) · [Index / 索引](../../README.md)

**None of the eight periods ending in 2025 set a record for the fraction of emissions remaining in the atmosphere. Excluding overlapping periods changes the answer in one eight-year scenario.**

Atmospheric carbon rose by 7.98624 billion tonnes of carbon in 2024 and by 4.37544 billion tonnes in 2025. To interpret that swing, compare the carbon added to the atmosphere with emissions over the same period.

## Matching periods of equal length

Divide cumulative atmospheric growth by cumulative emissions. The denominator uses fossil emissions minus cement carbonation, plus land-use emissions scaled by x. Apply the same x to every year. The middle column uses the published ledger. The other columns illustrate sensitivity to the scale factor.

| Years | Period | x = 0.7 | x = 1 | x = 1.3 |
| ---: | --- | ---: | ---: | ---: |
| 3 | 2023–2025 | 0.538532 | 0.521929 | 0.506320 |
| 4 | 2022–2025 | 0.513578 | 0.497659 | 0.482696 |
| 5 | 2021–2025 | 0.504658 | 0.488692 | 0.473706 |
| 6 | 2020–2025 | 0.500936 | 0.484845 | 0.469756 |
| 7 | 2019–2025 | 0.498185 | 0.481657 | 0.466192 |
| 8 | 2018–2025 | 0.493124 | 0.476146 | 0.460299 |
| 9 | 2017–2025 | 0.485697 | 0.468774 | 0.452991 |
| 10 | 2016–2025 | 0.493662 | 0.476195 | 0.459923 |

For example, the 2023–2025 fraction was 0.521929 at x = 1, below 0.589420 in 1987–1989. The primary test includes overlapping periods. For each length, compare the period ending in 2025 with all earlier-ending periods since 1959. The denominators stay positive, so each comparison reduces to a linear inequality in x. Intersecting the inequalities tests the entire range from 0.7 to 1.3. The reported intersection was empty for all eight lengths, refuting the prediction.

Restrict the comparison to disjoint historical periods and one result changes. For 2018–2025 the fraction beats every earlier disjoint eight-year period when x exceeds about 1.12971, up to 1.3. The limiting comparison is 1977–1984. This exception depends on the comparison rule and on the emissions scenario. The results cannot establish whether land or ocean sinks have weakened or why.

## Materials and verification

[Friedlingstein et al., Global Carbon Budget 2026](https://doi.org/10.5194/essd-2026-895) · [Global Carbon Project data hub](https://globalcarbonbudget.org/the-data-hub-2026/the-latest-gcb-data-2026/) · [SHA-256](SHA256SUMS)

Save the original 2026 global workbook as `gcb.xlsx` in this directory. Use Python 3 with openpyxl installed. The extractor checks the workbook digest and the transcript of 67 rows from cells A23:H89 of the Global Carbon Budget sheet.

~~~sh
shasum -a 256 -c SHA256SUMS
python3 extract.py
python3 audit.py
~~~

Values come from the [results summary supplied by Gemini](reported-output.txt). The input transcript matched the original workbook. Gemini exhausted its tool budget before checking the final standalone script. The archived version reads a local file in place of embedded data. Its syntax was checked. The analysis awaits independent replication with another emissions inventory and future revisions.
