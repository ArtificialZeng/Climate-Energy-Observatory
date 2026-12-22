# 数据中心披露的取水、耗水与补水 · 明细表

[English](README.md) · [专题导读](README.zh-CN.md) · [资料来源](sources.csv)

表格摘自 Gemini 的研究记录。数值沿用原稿，未独立复算。各表的统计范围见相应说明。

<a id="r085"></a>

## 085 · 微软自有数据中心在哪些地方列出了补水量？

Gemini 依据微软 FY2025 表 15 将 29 个地点分为三组。7 处列出补水量，11 处已列为优先项目但尚未交付水量效益，另 11 处当时没有预期补水项目。

| 表中标记 | 对应含义 | 地点数 | 该组已报告的取水量（百万升） |
| --- | --- | ---: | ---: |
| 数字 | 当年列出补水效益量 | 7 | 3,179 |
| 星号 | 已列为优先地点，预计到 2030 财年产生效益 | 11 | 1,051 |
| 空白 | 披露时没有预期补水项目 | 11 | 487 |

| 地点 | 国家或地区 | 取水量 ML | 补水量 ML | 标记 |
| --- | --- | ---: | ---: | --- |
| Auckland | New Zealand | – |  | 空白 |
| Busan | South Korea | 7 |  | 空白 |
| Jakarta | Indonesia | 84 | * | 星号 |
| Kuala Lumpur | Malaysia | 23 |  | 空白 |
| Melbourne | Australia | 9 | * | 星号 |
| Singapore | Singapore | 423 |  | 空白 |
| Sydney | Australia | 8 | * | 星号 |
| Taipei | Taiwan | 4 |  | 空白 |
| Copenhagen | Denmark | 3 |  | 空白 |
| Dublin | Ireland | 18 | * | 星号 |
| Gävle – Sandviken | Sweden | 14 |  | 空白 |
| Hollands Kroon | Netherlands | 46 | * | 星号 |
| Madrid | Spain | 15 | 515 | 数值 |
| Malmo | Sweden | 1 |  | 空白 |
| Milan | Italy | 6 |  | 空白 |
| Vienna | Austria | 4 |  | 空白 |
| Warsaw | Poland | 2 |  | 空白 |
| Ashburn (VA) | United States of America | 239 | * | 星号 |
| Atlanta (GA) | United States of America | 19 | * | 星号 |
| Boydton (VA) | United States of America | 362 | * | 星号 |
| Cheyenne (WY) | United States of America | 188 | 61 | 数值 |
| Chicago (IL) | United States of America | 204 | * | 星号 |
| Des Moines (IA) | United States of America | 264 | 122 | 数值 |
| East Wenatchee (WA) | United States of America | 51 | * | 星号 |
| Manassas (VA) | United States of America | 11 | * | 星号 |
| Phoenix (AZ) | United States of America | 981 | 2675 | 数值 |
| Queretaro | Mexico | 19 | 1119 | 数值 |
| Quincy (WA) | United States of America | 1292 | 833 | 数值 |
| San Antonio (TX) | United States of America | 420 | 922 | 数值 |

地点可能包含多个机房。空白与星号含义不同。此表不能覆盖全部运营设施，也不能反映各流域水量变化。

[返回本条说明](README.zh-CN.md#r085)

<a id="r086"></a>

## 086 · AWS 有多少取水发生在水资源压力较高的地区？

AWS 2025 年分区表中高及极高水压力区合占取水量的 22%。分区表覆盖租赁和自有机房，全年 94 亿升取水总量另含共享机房。

| 披露 | 设施范围 | 该数字可以回答的问题 |
| --- | --- | --- |
| 94 亿升 | 租赁、自有及共享数据中心 | 2025 年总取水量 |
| 高水压力 15%，极高水压力 7% | 租赁和自有数据中心 | 这些设施的取水量按水压力如何分布 |

22% 描述表内取水量占比，不能读作机房数量比例。不能直接乘以 94 亿升推算全体机房在这些地区的取水量。

[返回本条说明](README.zh-CN.md#r086)

<a id="r087"></a>

## 087 · Google 数据中心的耗水量集中在哪些地方？

2025 年耗水量最大的五个具名地点均在美国，合计 47.13 亿加仑，占全球数据中心耗水量的 44.79%。公司公布的 78% 补水率以全球淡水消耗量为分母。

| 2025 年地点 | 所在州 | 耗水量（百万加仑） | 占全球数据中心耗水量 |
| --- | --- | ---: | ---: |
| Council Bluffs | 爱荷华 | 1,346.0 | 12.79% |
| Mayes County | 俄克拉何马 | 1,081.4 | 10.28% |
| Berkeley County | 南卡罗来纳 | 901.7 | 8.57% |
| New Albany | 俄亥俄 | 835.7 | 7.94% |
| Papillion | 内布拉斯加 | 548.2 | 5.21% |
| 五地合计 | 美国 | 4,713.0 | 44.79% |

其余地点中有合并项。企业的全球淡水补水率无法说明每个社区的恢复情况。机房耗水也不能全部归为 AI。

[返回本条说明](README.zh-CN.md#r087)

<a id="r088"></a>

## 088 · Meta 犹他州数据中心所在地区的水效益，具体来自哪里？

Meta 2024 年大盆地章节列出的水效益中，99.13% 来自伊格尔山市外两项河道工程，0.87% 来自市内公园的污水回用。

| 项目 | 作用 | 2024 年报告的年度水效益（百万加仑） |
| --- | --- | ---: |
| Provo River | 河道留水 | 406.6 |
| Hobble Creek | 改善河流流量 | 314.0 |
| Eagle Mountain | 回用处理后的污水灌溉市内公园 | 6.3 |
| 章节合计 | 大盆地 | 726.9 |

市界与流域边界不同。这个比例无法衡量站点补水率、当地净用水损失或市内实际受益份额。

[返回本条说明](README.zh-CN.md#r088)

<a id="r089"></a>

## 089 · Google 数据中心的耗水量翻倍后，增长仍集中在原来的地点吗？

2022 至 2025 年全球年耗水量从 52.199 亿美制加仑增至 105.23 亿美制加仑。连续具名地点中四年累计耗水量最高的五地，占当年全球总量的份额从 54.16% 降至 39.58%。

耗水量以百万美制加仑计。分母包括合并披露的其他地点。另一路 Gemini 报告称，合并项的年耗水量在这段时间里增加了 52.46%，占比却从 11.55% 降至 8.74%。企业逐年单列的地点发生了变化，合并项不能被视为一组固定的设施。

| 地点或范围 | 2022 | 2023 | 2024 | 2025 |
| --- | ---: | ---: | ---: | ---: |
| Council Bluffs，爱荷华 | 896.1 | 980.1 | 1,010.2 | 1,346.0 |
| Mayes County，俄克拉何马 | 689.7 | 815.1 | 833.2 | 1,081.4 |
| Berkeley County，南卡罗来纳 | 662.1 | 763.4 | 776.5 | 901.7 |
| The Dalles，俄勒冈 | 274.2 | 302.4 | 361.4 | 469.0 |
| Douglas County，佐治亚 | 305.2 | 345.6 | 366.9 | 367.1 |
| 五地合计 | 2,827.3 | 3,206.6 | 3,348.2 | 4,165.2 |
| 全球数据中心合计 | 5,219.9 | 6,100.6 | 7,787 | 10,523 |
| 五地占全球的份额 | 54.16% | 52.56% | 43.00% | 39.58% |

此处固定四年累计前五，与第 87 项按 2025 年排名选出的五地不同。披露范围可能变化，无法单独推算 AI 工作量的影响。

[返回本条说明](README.zh-CN.md#r089)

<a id="r090"></a>

## 090 · Google 全球数据中心一年新增的耗水量，哪些地点增长最多？

2024 至 2025 年，能按名称配对的地点中，增量最大的五地都在美国，合计增加 14.664 亿美制加仑，相当于全球数据中心同期耗水净增量的 53.60%。

单位为百万美制加仑。Hanau 一行用 Gemini 在交付中明确给出的更正值替换。

| 具名地点 | 2024 至 2025 年耗水增量（百万美制加仑） |
| --- | ---: |
| New Albany，俄亥俄 | 483.0 |
| Council Bluffs，爱荷华 | 335.8 |
| Mayes County，俄克拉何马 | 248.2 |
| Lockbourne，俄亥俄 | 216.2 |
| Bristow，弗吉尼亚 | 183.2 |
| 五地合计 | 1,466.4 |
| 全球数据中心净增量 | 2,736 |

| 地点 | 2024 | 2025 | 增减 |
| --- | ---: | ---: | ---: |
| Ashburn, VA | 56.0 | 53.2 | -2.8 |
| Berkeley County, SC | 776.5 | 901.7 | 125.2 |
| Bristow, VA | 84.4 | 267.6 | 183.2 |
| Council Bluffs, IA | 1010.2 | 1346.0 | 335.8 |
| The Dalles, OR | 361.4 | 469.0 | 107.6 |
| Douglas County, GA | 366.9 | 367.1 | 0.2 |
| Dublin, Ireland | 0.1 | 0.1 | 0.0 |
| Eemshaven, Netherlands | 330.0 | 405.7 | 75.7 |
| Frankfurt, Germany | 0.5 | 0.2 | -0.3 |
| Fredericia, Denmark | 37.8 | 71.8 | 34.0 |
| Hamina, Finland | 0.3 | 0.4 | 0.1 |
| Hanau, Germany | 0.6 | 1.9 | 1.3 |
| Henderson, NV | 207.4 | 239.4 | 32.0 |
| Inzai, Japan | 18.2 | 73.2 | 55.0 |
| Jackson County, AL | 182.8 | 173.6 | -9.2 |
| Lancaster, OH | 101.1 | 135.8 | 34.7 |
| Leesburg, VA | 191.6 | 190.7 | -0.9 |
| Lenoir, NC | 327.8 | 344.3 | 16.5 |
| Lockbourne, OH | 143.3 | 359.5 | 216.2 |
| Mayes County, OK | 833.2 | 1081.4 | 248.2 |
| Middenmeer, Netherlands | 6.5 | 9.3 | 2.8 |
| Midlothian, TX | 182.3 | 220.2 | 37.9 |
| Montgomery County, TN | 321.8 | 424.7 | 102.9 |
| Montreal, Canada | 0.1 | 0.1 | 0.0 |
| New Albany, OH | 352.7 | 835.7 | 483.0 |
| Omaha, NE | 32.1 | 183.9 | 151.8 |
| Papillion, NE | 416.9 | 548.2 | 131.3 |
| Pflugerville, TX | 0.01 | 0.1 | 0.09 |
| Phoenix, AZ | 0.03 | 0.1 | 0.07 |
| Quilicura, Chile | 121.8 | 143.0 | 21.2 |
| San Bernardo, Chile | 0.03 | 0.1 | 0.07 |
| St. Ghislain, Belgium | 393.3 | 450.8 | 57.5 |
| Sterling, VA | 158.2 | 199.8 | 41.6 |
| Storey County, NV | 1.5 | 6.7 | 5.2 |
| Sydney, Australia | 0.1 | 0.2 | 0.1 |
| Wilmer, TX | 0.2 | 0.3 | 0.1 |

分子是能按名称配对的五地增量，分母含全部地点的净变化。该比例与五地的年度耗水份额含义不同。

[返回本条说明](README.zh-CN.md#r090)
