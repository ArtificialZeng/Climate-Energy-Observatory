# When did purchased electricity emissions rise?

[English](README.md) · [简体中文](README.zh-CN.md) · [Climate / 气候](../../README.md)

**All four companies reported higher market-based Scope 2 emissions in 2025 than in 2022. Three recorded at least one annual drop.** The direction depends on whether we ask about the two endpoints or the steps between them.

| Company | 2022 | 2025 | What matters for interpretation |
|---|---:|---:|---|
| Alphabet | 2,430,200 | 2,815,000 | Starting in 2023 reverses the market-based direction. |
| Microsoft | 288,029 | 2,707,428 | Fiscal years end in June. Its treatment of energy certificates changed in FY2025. |
| Meta | 5,131 | 10,861 | Only the revised series rises every year. |
| Amazon | 3,060,000 | 3,740,000 | Comparable location-based endpoints were missing from the sources examined. |

The figures are tonnes of CO₂ equivalent in each company’s reporting year. Market-based accounting reflects electricity contracts. Location-based accounting uses the local grid mix. These company totals cannot isolate AI workloads or measure avoided emissions.

## What changed when Meta revised the same years?

For 2023 to 2024, Meta originally reported a fall from 1,658 to 1,358 tonnes. The revised figures rise from 5,912 to 7,876. Mixing editions would obscure the change. The [Meta and Amazon comparison](peers/README.md) gives the reporting boundaries and the missing data. See also the [two-company comparison](../ScopeCompare/README.md) and [earlier revision record](../MetaRevisions/README.md). These studies share sources.

## Check the records

Compare the [annual values](evidence/annual.csv), [six reporting windows](evidence/windows.csv), [revision cases](evidence/revisions.csv) and [source locations](evidence/sources.csv). The [interactive report](evidence/ScopeLens.html) opens locally after download. It includes English and Chinese.

Gemini produced these tables and offline scripts. The original package checksums and shared input files were checked for this release. Independent numerical replication is pending. For a separate copy, download the [four-company package](ScopeLens-evidence.zip) or [Meta and Amazon package](ScopePeers-evidence.zip). Each has its own instructions and checksums. Run the scripts only in a working copy because they can rewrite generated files.
