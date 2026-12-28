# Water, power and emissions from computing

[English](README.md) · [简体中文](README.zh-CN.md) · [Climate, oceans and energy](../../README.md) · [Bilingual CSV](records.csv)

> Gemini (Carbon, High) analysed public sources for these notes. The figures have not been independently recalculated for publication. Some records revisit the same data or report results from the cited authors.

- [123 · Construction accounted for most of Meta’s increase](#r123)
- [156 · One type of data centre accounts for more than the net reduction](#r156)
- [178 · Generating training examples left a footprint close to final training in Olmo 3](#r178)
- [217 · In the IEA’s 2030 High Efficiency Case, only enterprise data centres use less electricity than in the Base Case](#r217)

<a id="r123"></a>

## 123 · Construction accounted for most of Meta’s increase

Construction accounted for about 85% of the increase in combined construction and operating water withdrawals at Meta data centres from 2024 to 2025.

**Scope**

Meta reports construction separately in a note. Contractor reporting coverage may differ between years.

**Sources**

Meta’s 2025 environmental data index and 2026 sustainability report. The unit is a million US gallons.

[Source 1 · sustainability.atmeta.com](https://sustainability.atmeta.com/wp-content/uploads/2025/10/Meta_2025-Environmental-Data-Index.pdf#page=9) · [Source 2 · sustainability.atmeta.com](https://sustainability.atmeta.com/wp-content/uploads/2026/08/Meta-2026-Sustainability-Report.pdf#page=75)

---

<a id="r156"></a>

## 156 · One type of data centre accounts for more than the net reduction

In the IEA’s higher-efficiency scenario for 2030, enterprise data centres saved more than the worldwide net reduction from 945 to 868 TWh. The other two categories used more electricity combined.

**Scope**

Both figures are scenario estimates for 2030. They do not measure savings already achieved.

**Sources**

IEA Key Questions on Energy and AI, annex table A.1.

[Source 1 · iea.blob.core.windows.net](https://iea.blob.core.windows.net/assets/3179f7f8-01f6-4dd6-bffa-c9f7b73f1dc9/KeyQuestionsonEnergyandAI.pdf)

---

<a id="r178"></a>

## 178 · Generating training examples left a footprint close to final training in Olmo 3

Before releasing Olmo 3, researchers used existing models to generate examples that would help train the new models. The team’s estimates put the emissions and water consumption of that work close to those of the final training runs for the entire model family.

| Stage | Estimated emissions (tonnes CO₂e) | Estimated water consumption (kL) |
|---|---:|---:|
| Generating synthetic training data | 675 | 2,621 |
| Final training runs | 647 | 2,512 |

**How close is the comparison?** The team used power measurements during training and an assumed average power draw for data generation. The stages ran on different hardware at different sites. The methods pages reviewed give one set of electricity and water factors and no uncertainty ranges for these rows. The estimates are close enough that differences in local power or cooling could change their order.

The largest item sits outside this table. Experiments with training settings and data mixtures, including unsuccessful runs, had a higher estimated footprint than either row. The researchers also accounted separately for hardware manufacturing. Answering users’ questions after release falls outside this comparison.

### Source · 数据定位

[Olmo 3 environmental impact study, arXiv:2605.01158v1](https://arxiv.org/pdf/2605.01158v1), 1 May 2026. Table 3 on PDF p. 6 gives both rows. See also Table 1 and sections 3.1, 4.1, 4.3 and 5.3 on pp. 3–8.

---

<a id="r217"></a>

## 217 · In the IEA’s 2030 High Efficiency Case, only enterprise data centres use less electricity than in the Base Case

The International Energy Agency puts global data centre electricity use in 2030 at **868 terawatt-hours in its High Efficiency Case**, 77 TWh below the Base Case. Both figures are well above the agency’s 2025 estimate of 485 TWh.

The difference comes from enterprise data centres, which use 106 TWh less in the High Efficiency Case. Hyperscale facilities and colocation and service providers together offset part of that difference.

| Data centres · 数据中心 | Base Case · 基准情景 (TWh) | High Efficiency · 高能效情景 (TWh) | Difference · 高能效减基准 (TWh) |
|---|---:|---:|---:|
| Enterprise · 企业自用 | 213 | 107 | −106 |
| Hyperscale · 超大规模 | 378 | 390 | +12 |
| Colocation and service provider · 托管及服务商 | 355 | 371 | +16 |
| World as reported · 全球表列总量 | 945 | 868 | −77 |

The scenarios differ in their assumptions about computing demand, equipment efficiency, cooling and the mix of facilities. For instance, the IEA models 16 GW of installed enterprise IT capacity in the High Efficiency Case, compared with 32 GW in the Base Case. The comparison cannot isolate the effect of a particular technology or show savings already achieved. The totals include non-AI workloads and supporting equipment. Rounding accounts for the 1 TWh difference between the sum of the changes and the reported global change.

### Sources · 来源

[IEA, *Key Questions on Energy and AI*, Table A.1 · 附表 A.1](https://iea.blob.core.windows.net/assets/3179f7f8-01f6-4dd6-bffa-c9f7b73f1dc9/KeyQuestionsonEnergyandAI.pdf#page=108) · [Methodology · 模型说明](https://iea.blob.core.windows.net/assets/3179f7f8-01f6-4dd6-bffa-c9f7b73f1dc9/KeyQuestionsonEnergyandAI.pdf#page=105)
