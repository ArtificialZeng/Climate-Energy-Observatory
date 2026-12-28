# 火灾、高温与甲烷监测

[English](README.md) · [简体中文](README.zh-CN.md) · [气候、海洋与能源](../../README.zh-CN.md) · [双语清单 CSV](records.csv)

> 这些记录由 Gemini（Carbon，High）依据公开资料整理，发布时未独立复算。部分记录使用同一批数据，或转述所引文献的研究结果。

- [181 · 全球火灾碳排放的历史估计，更新后有多少年从上升变为下降或反向变化？](#r181)
- [215 · 土库曼斯坦占卫星甲烷项目通知的近一半，按不同排放地点算呢？](#r215)
- [247 · 婴儿和老年人，哪一组的热浪暴露增长更快？](#r247)

<a id="r181"></a>

## 181 · 全球火灾碳排放的历史估计，更新后有多少年从上升变为下降或反向变化？

1998 年全球火灾释放的碳比 1997 年多吗？全球火灾排放数据库 GFED4s 对两年的估计分别为 2.89 和 3.03 拍克碳，1997 年更高。GFED5.1 分别估计为 4.44 和 3.95 拍克碳，1998 年更高。两年也因此交换了 1997 至 2016 年的首位。

两版共同列出 20 个自然年。Gemini 比较了相邻年度的 19 次变化，其中 7 次在一版中上升，在另一版中下降。更早的 GFED2 和 GFED3 也曾将 1998 年排在 1997 年之前。

### Year-to-year changes · 相邻年度变化

| Calendar years · 自然年 | GFED4s (Pg C) | GFED5.1 (Pg C) |
|---|---:|---:|
| 1997 → 1998 | −0.14 | +0.49 |
| 1999 → 2000 | −0.33 | +0.03 |
| 2000 → 2001 | +0.06 | −0.14 |
| 2001 → 2002 | +0.38 | −0.01 |
| 2002 → 2003 | −0.14 | +0.27 |
| 2004 → 2005 | +0.04 | −0.07 |
| 2006 → 2007 | −0.01 | +0.07 |

表中数值为后一年减前一年。1 Pg C 为 10 亿吨碳，计量的是碳元素质量。表中两处 −0.01 只相差原表显示精度的一个单位。2002 年以前的卫星资料分辨率较低。自然年与跨年火季的时间范围不同，仅凭这些估计无法判断哪个火季最严重或损失最大。

### Sources · 来源

[Chen et al., supplementary Table S1(b), PDF p. 4](https://essd.copernicus.org/articles/18/7535/2026/essd-18-7535-2026-supplement.pdf) · [State of Wildfires 2025–2026, PDF p. 8](https://essd.copernicus.org/articles/18/8037/2026/essd-18-8037-2026.pdf)

---

<a id="r215"></a>

## 215 · 土库曼斯坦占卫星甲烷项目通知的近一半，按不同排放地点算呢？

2024 年 1 月至 2026 年 2 月，MARS-S2L 卫星监测项目在 25 个国家的 **458 个不同油气排放地点**共记录 **2,776 次甲烷羽流通知**。其中，土库曼斯坦占通知的 49.50%，占不同地点的 24.02%。

卫星多次经过同一个地点时，都可能探测到羽流。每个地点保留一次通知后，余下的 2,318 次中有 1,264 次来自土库曼斯坦。按通知数排在前三位的土库曼斯坦、阿尔及利亚和伊朗合计占通知的 71.69%，按不同地点计仍占 54.15%。改按地点数排名，美国以 65 个地点列第三。

云量、日照、地表条件和卫星重访频率都会影响探测机会。仅凭重复观测无法判定发生了几次独立事件、某次通知是否误报，或一个国家排放了多少甲烷。

| Country or group · 国家或分组 | Notifications · 通知次数 | Share · 通知占比 | Distinct sites · 不同地点数 | Share · 地点占比 |
|---|---:|---:|---:|---:|
| Turkmenistan · 土库曼斯坦 | 1,374 | 49.50% | 110 | 24.02% |
| Turkmenistan, Algeria and Iran · 土库曼斯坦、阿尔及利亚和伊朗 | 1,990 | 71.69% | 248 | 54.15% |
| Turkmenistan, Algeria and the US · 土库曼斯坦、阿尔及利亚和美国 | 1,857 | 66.89% | 273 | 59.61% |
| All 25 countries · 全部 25 国 | 2,776 | 100% | 458 | 100% |

### Sources · 来源

[Mateo-García et al., operational deployment results · 项目运行结果](https://arxiv.org/pdf/2511.21777v3#page=6) · [Supplementary Table S8 · 附表 S8](https://arxiv.org/pdf/2511.21777v3#page=45)

---

<a id="r247"></a>

## 247 · 婴儿和老年人，哪一组的热浪暴露增长更快？

10 人各经历 3 天热浪，就计为 30 人日。即使每个人经历的天数不变，群体人数增加也会推高总人日。

比较 2006–2015 年与 2016–2025 年，未满一岁婴儿的人均热浪暴露天数从较低的基数起步，相对增幅更高。按每人每年增加的天数看，老年组增加 4.27 天，婴儿组增加 3.65 天。老年组的人口增长也更快，年均总暴露人日翻了一番有余。

Gemini 用每个十年的累计暴露人日除以对应的累计人年，得到年人均暴露天数。按两种分解顺序估算，人口增长占老年组总暴露人日增量的 31.05% 至 49.52%。两期分别去掉峰值年 2010 年和 2024 年后，两组的增幅排序不变。

婴儿人口序列在 2015 年有明显跳升。说明页对老年组是否包含恰好 65 岁的人表述不一。这项比较只涉及两个年龄组，不能用来推断发病、死亡或变化原因。

| Global measure 全球指标 | Group 人群 | 2006–2015 | 2016–2025 | Change 增幅 |
|---|---|---:|---:|---:|
| Days per person per year 年人均暴露天数 | Infants 婴儿 | 5.11 | 8.76 | 71.52% |
| Days per person per year 年人均暴露天数 | Older adults 老年组 | 7.18 | 11.45 | 59.48% |
| Annual person-days, billions 年均暴露总人日，十亿 | Infants 婴儿 | 0.665 | 1.178 | 77.02% |
| Annual person-days, billions 年均暴露总人日，十亿 | Older adults 老年组 | 3.870 | 8.429 | 117.82% |
| Average population, millions 年均人口，百万 | Infants 婴儿 | 130.26 | 134.43 | 3.21% |
| Average population, millions 年均人口，百万 | Older adults 老年组 | 538.83 | 735.95 | 36.58% |

### Sources and scope · 来源与范围

Romanello M et al., *The 2026 Report of the Lancet Countdown on Health and Climate Change*, indicator 1.1.1.2, Federico Tartarini and Ollie Jay. [Data workbook · 原始数据](https://data.lancetcountdown.org/downloads/2026/1.1.1/52081113e976/lancet-countdown-2026-1.1.1-vulnerable-populations.xlsx), Data Guidance rows 8, 11 and 26 and 2026 Report Data_Global rows 28–47 and 74–93.

Heat exposure data adapted under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The annual series was aggregated into two periods for this comparison. The adaptation carries the same licence. 数据按两个时期汇总，改编沿用相同许可。
