# 数据中心披露的取水、耗水与补水

[English](README.md) · [简体中文](README.zh-CN.md) · [气候、海洋与能源](../../README.zh-CN.md) · [全部 103 条记录](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/research/README.zh-CN.md)

取水量描述从水源取出的水，耗水量沿用各公司披露的消耗定义，补水量描述项目带来的效益。比较前先看各表覆盖哪些设施。

**证据状态** · 数值和资料链接取自 Gemini 研究记录，归档时未独立复算或逐项核验引文。

**按编号跳转**　[085](#r085) · [086](#r086) · [087](#r087) · [088](#r088) · [089](#r089) · [090](#r090)

### 文件与数据

[google-sites.csv](google-sites.csv) · [microsoft-water.csv](microsoft-water.csv)

[逐条资料链接](sources.csv) · [中文明细表](tables.zh-CN.md)

## 去掉增量最大的五处，其余园区还在增长吗？

**仍在增长。** 从 2024 到 2025 年，其余 31 个可配对园区的合计耗水量增长 **22.22%**。全部 36 个匹配园区里，30 个增加，2 个持平，4 个下降。增量最大的五处是 New Albany、Council Bluffs、Mayes County、Lockbourne 和 Bristow。俄亥俄州的两处增量占全球净增量的 25.56%。

全球数据中心合计耗水量由 77.87 亿增至 105.23 亿美制加仑。该合计包含未分配的耗水量及 2025 年才单列的四个园区。单列不代表新建。耗水与取水的定义不同，园区总数也无法单独识别 AI 用水。

[逐园区变化](WaterLedger/changes.csv) · [年度记录](WaterLedger/water_sites.csv) · [来源](WaterLedger/sources.csv) · [离线交互报告](WaterLedger/WaterLedger.html) · [数据与脚本包](WaterLedger-evidence.zip)

这是[第 090 条记录](#r090)的补充。[方法说明](WaterLedger/README.zh-CN.md)解释两种分母。下载网页后可在本地打开。已核对研究包校验值，未独立复算。

## 发现与边界

<a id="r085"></a>

### 085 · 微软自有数据中心在哪些地方列出了补水量？

Gemini 依据微软 FY2025 表 15 将 29 个地点分为三组。7 处列出补水量，11 处已列为优先项目但尚未交付水量效益，另 11 处当时没有预期补水项目。

**适用范围**　地点可能包含多个机房。空白与星号含义不同。此表不能覆盖全部运营设施，也不能反映各流域水量变化。

[查看表格](tables.zh-CN.md#r085) · [greyhoundresearch.com](https://greyhoundresearch.com/microsoft-community-commitments-a-global-promise-kept-a-local-one-still-owed/) · [cdn-dynmedia-1.microsoft.com](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/msc/documents/presentations/CSR/2026-Microsoft-Environmental-Data-Fact-Sheet-PDF.pdf#page=25)

<a id="r086"></a>

### 086 · AWS 有多少取水发生在水资源压力较高的地区？

AWS 2025 年分区表中高及极高水压力区合占取水量的 22%。分区表覆盖租赁和自有机房，全年 94 亿升取水总量另含共享机房。

**适用范围**　22% 描述表内取水量占比，不能读作机房数量比例。不能直接乘以 94 亿升推算全体机房在这些地区的取水量。

[查看表格](tables.zh-CN.md#r086) · [sustainability.aboutamazon.com](https://sustainability.aboutamazon.com/2025-sustainability-report-accessible-tables.pdf#page=6) · [sustainability.aboutamazon.com 2](https://sustainability.aboutamazon.com/2025-amazon-sustainability-report.pdf#page=14) · [sustainability.aboutamazon.com 3](https://sustainability.aboutamazon.com/2025-aws-summary.pdf)

<a id="r087"></a>

### 087 · Google 数据中心的耗水量集中在哪些地方？

2025 年耗水量最大的五个具名地点均在美国，合计 47.13 亿加仑，占全球数据中心耗水量的 44.79%。公司公布的 78% 补水率以全球淡水消耗量为分母。

**适用范围**　其余地点中有合并项。企业的全球淡水补水率无法说明每个社区的恢复情况。机房耗水也不能全部归为 AI。

[查看表格](tables.zh-CN.md#r087) · [sustainability.google](https://sustainability.google/files/google-2026-environmental-report.pdf#page=96) · [sustainability.google 2](https://sustainability.google/files/water-stewardship-project-portfolio.pdf#page=29)

<a id="r088"></a>

### 088 · Meta 犹他州数据中心所在地区的水效益，具体来自哪里？

Meta 2024 年大盆地章节列出的水效益中，99.13% 来自伊格尔山市外两项河道工程，0.87% 来自市内公园的污水回用。

**适用范围**　市界与流域边界不同。这个比例无法衡量站点补水率、当地净用水损失或市内实际受益份额。

[查看表格](tables.zh-CN.md#r088) · [sustainability.atmeta.com](https://sustainability.atmeta.com/wp-content/uploads/2025/08/REVISED_FINAL_Meta_2024_Volumetric_Water_Benefit_Report_08.21.2025.pdf#page=11) · [sustainability.atmeta.com 2](https://sustainability.atmeta.com/wp-content/uploads/2026/08/Meta-2026-Sustainability-Report.pdf#page=75)

<a id="r089"></a>

### 089 · Google 数据中心的耗水量翻倍后，增长仍集中在原来的地点吗？

2022 至 2025 年全球年耗水量从 52.199 亿美制加仑增至 105.23 亿美制加仑。连续具名地点中四年累计耗水量最高的五地，占当年全球总量的份额从 54.16% 降至 39.58%。

**适用范围**　此处固定四年累计前五，与第 87 项按 2025 年排名选出的五地不同。披露范围可能变化，无法单独推算 AI 工作量的影响。

[查看表格](tables.zh-CN.md#r089) · [gstatic.com](https://www.gstatic.com/gumdrop/sustainability/google-2023-environmental-report.pdf#page=95) · [gstatic.com 2](https://www.gstatic.com/gumdrop/sustainability/google-2024-environmental-report.pdf#page=80) · [gstatic.com 3](https://www.gstatic.com/gumdrop/sustainability/google-2025-environmental-report.pdf#page=110) · [sustainability.google](https://sustainability.google/files/google-2026-environmental-report.pdf#page=97)

<a id="r090"></a>

### 090 · Google 全球数据中心一年新增的耗水量，哪些地点增长最多？

2024 至 2025 年，能按名称配对的地点中，增量最大的五地都在美国，合计增加 14.664 亿美制加仑，相当于全球数据中心同期耗水净增量的 53.60%。

**适用范围**　分子是能按名称配对的五地增量，分母含全部地点的净变化。该比例与五地的年度耗水份额含义不同。

[查看表格](tables.zh-CN.md#r090) · [gstatic.com](https://www.gstatic.com/gumdrop/sustainability/google-2025-environmental-report.pdf#page=110) · [sustainability.google](https://sustainability.google/files/google-2026-environmental-report.pdf#page=97)

---

[English](README.md) · [简体中文](README.zh-CN.md) · [气候、海洋与能源](../../README.zh-CN.md) · [全部 103 条记录](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/research/README.zh-CN.md)
