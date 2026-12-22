# 气候、海洋与能源

[English](README.md) · [简体中文](README.zh-CN.md) · [AI4Science](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/README.zh-CN.md)

## 数据中心用电与企业排放

**本仓库共 15 个专题** · 小时匹配率描述数据中心用电，范围二排放披露覆盖整个公司。

| 研究 | 主要发现 | 证据 |
| --- | --- | --- |
| [无碳能源匹配率提高，缺口却变大了](studies/HourlyMatch/README.zh-CN.md) | 2023 至 2024 年，谷歌全球数据中心按小时匹配的无碳能源占比从 **64% 升至 66%**，估算的未匹配电量从 **8.63 增至 10.42 太瓦时**。 | [CSV](studies/HourlyMatch/evidence/hourlymatch.csv) · [离线报告](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/HourlyMatch/evidence/HourlyMatch.html) · [证据包 ZIP](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/HourlyMatch/HourlyMatch-evidence.zip) |
| [同一家公司的购电排放为何一升一降？](studies/ScopeCompare/README.zh-CN.md) | 2023 至 2025 年，Alphabet 的范围二排放按所在地法增长 **66.73%**，按市场法下降 **14.39%**。把起点改为 2022 年，两种口径都上升。 | [CSV](studies/ScopeCompare/evidence/comparison_windows.csv) · [证据包 ZIP](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/ScopeCompare/ScopeCompare-evidence.zip) |

## 换一个比较口径，全球趋势还成立吗？

核查电力数据修订、甲烷重复观测、两极海冰与高温站点。高温假设未通过主要检验，相关样本和门槛一并保留。

![气候与能源](overview.zh-CN.svg)

**15 个专题** · 可按主题阅读。多项碳核算研究使用同一份工作簿，结果相互关联。

### 碳核算

| 专题 | 主要发现 | 证据 |
| --- | --- | --- |
| [同版碳收支](studies/BalanceCheck/README.zh-CN.md) | 按两种方式读取同一份 2026 年工作簿，2023 至 2024 年有 **7 个经济体与年份组合**得出相反方向。 | [数据](studies/BalanceCheck/opposite.csv) · [离线报告](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/BalanceCheck/BalanceCheck.html) |
| [方向复核](studies/OriginTest/README.zh-CN.md) | 在 240 次比较中，燃料调整法识别出全部 **7 次方向冲突**。规则是在查看结果后设计的，仍待独立数据检验。 | [数据](studies/OriginTest/direction.csv) · [离线报告](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/OriginTest/OriginTest.html) |
| [燃料用量复算](studies/FuelTrace/README.zh-CN.md) | 按能源增速重建 2024 年碳账差额，67 个入选经济体中 **58 个**误差不超过 10 吨二氧化碳，同时列出全部 9 个偏差较大的结果。 | [数据](studies/FuelTrace/replay.csv) · [离线报告](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/FuelTrace/FuelTrace.html) |
| [隐含碳修订](studies/CarbonRevisions/README.zh-CN.md) | 对齐 2024 与 2026 版档案后，3,828 条贸易隐含碳净额估计中有 **312 条**改变方向，涉及 62 个经济体。 | [数据](studies/CarbonRevisions/revisions.csv) |

### 电力与甲烷

| 专题 | 主要发现 | 证据 |
| --- | --- | --- |
| [风光与水电](studies/HydroLine/README.zh-CN.md) | Ember 全球序列中，2025 年 11 月至 2026 年 10 月，风光合计日均发电量**连续 12 个月**超过 2019 年 1 月以来水电最高月的日均值。 | [数据](studies/HydroLine/months.csv) · [离线报告](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/HydroLine/HydroLine.html) |
| [风光发电增量跨过 100% 的结论有多稳](studies/PowerShift/README.zh-CN.md) | 两次发布中，2025 年全球风光发电增量与需求增量之比从 98.99% 变为 100.29%。 | [数据](studies/PowerShift/bridge.csv) · [离线报告](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/PowerShift/PowerShift.html) |
| [甲烷预警的两个指标](studies/MethaneSignals/README.zh-CN.md) | 有无反馈两组的“可能已停止”占比相差 38.6 个百分点，检出频率记为零的比例相差 1.8 个百分点。无法据此判定反馈的效果。 | [计数](studies/MethaneSignals/cells.csv) · [离线报告](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/MethaneSignals/MethaneSignals.html) |
| [卫星何时会再看到同一甲烷来源](studies/MethaneReturn/README.zh-CN.md) | 2025 年高频组的 50 个来源中，40 个在次年观察期再次出现。只用 Sentinel-2 选点，再用其他平台复核，有 36 个中的 29 个再次出现。 | [数据](studies/MethaneReturn/standardization.csv) · [离线报告](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/MethaneReturn/MethaneReturn.html) |

### 海温、珊瑚礁与潮位

| 专题 | 主要发现 | 证据 |
| --- | --- | --- |
| [海温比较](studies/OceanSeasons/README.zh-CN.md) | 从逐月常值换为当地暖季门槛后，全年持续偏暖的热带海域面积较大的一期从 **2023–24 年变为 2015–16 年**。 | [数据](studies/OceanSeasons/display.csv) · [离线报告](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/OceanSeasons/OceanSeasons.html) |
| [珊瑚礁热压力](studies/ReefShift/README.zh-CN.md) | 大堡礁有 1,310 个网格在两个季节中至少一次达到 8 °C·周，只有 **47 个**在 2023–24 和 2024–25 两季都达标。 | [数据](studies/ReefShift/pairs.csv) · [离线报告](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/ReefShift/ReefShift.html) |
| [港口潮位](studies/TideCalendar/README.zh-CN.md) | 北海道两处验潮站**连续 384 个月**的平均潮位均超过本站 1961 至 1990 年可用记录中的同月最高均值。这里比较当地相对海平面。 | [数据](studies/TideCalendar/months.csv) · [离线报告](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/TideCalendar/TideCalendar.html) |

### 海冰与高温

| 专题 | 主要发现 | 证据 |
| --- | --- | --- |
| [四个近期海冰低值为何取决于截止月份](studies/IceWindows/README.zh-CN.md) | 若以 11 月截止，最近四个十二个月窗口在两极合计海冰范围和面积上均为最低四期。其余十个可检验截止月均未复现。 | [数据](studies/IceWindows/monthly_ranks.csv) |
| [一年里的高温天数会超过过去二十年之和吗](studies/HeatCheck/README.zh-CN.md) | 705 个候选站中只有 121 个满足完整性要求，没有一个同时达到两项门槛。近年某一年日最低温达 25°C 的天数须至少 20 天，且超过基准期合计。 | [数据](studies/HeatCheck/sites.csv) |

## 结论边界

* **PowerShift**　修订后全年多出 2.464 TWh，按日均折算后反而少 69.693 TWh。到 2026 年 10 月，全球发电排放强度连续 40 个月同比下降，但最近十个月有七个月总排放同比上升。增量比不能说明逐时供需匹配。
* **MethaneReturn**　从所有上年有标记的来源看，两轮再现率由 184/523 降至 280/975。卫星覆盖与记录条件会变化，再次观测到不等于持续排放。数据按原许可署名、非商业、相同方式共享。
* **IceWindows**　11 月截止时范围有 47 期，面积有 46 期。每日核查中，2026 年两极同时落入历史最低五位的日期有 85 天，少于 2025 年的 151 天。注意传感器变化及月份选择。
* **HeatCheck**　比较 1981 至 2000 年和 2006 至 2025 年。其余 584 站无法据此判定。保留这一零结果，以便复查站点筛选与温度门槛。

## 延伸复核

* [电源比较与地区覆盖](studies/PowerShift/README.zh-CN.md) · [CSV](studies/PowerShift/panel.csv)
* [固定复看 50 个来源的回测](studies/MethaneReturn/README.zh-CN.md) · [CSV](studies/MethaneReturn/budget_inputs.csv)
* [连续七个日最低温达标日](studies/HeatCheck/README.zh-CN.md) · [CSV](studies/HeatCheck/streaks.csv)

* [是否由某一个月主导？](studies/IceWindows/README.zh-CN.md)　固定 11 月截止后，逐次剔除一个日历月，**12 次**两极合计范围和面积都保留原有排序结论。

* [发电总排放如何变化？](studies/PowerShift/README.zh-CN.md)　全球发电碳强度连续 40 个月同比下降，其中 **27 个月**总排放同比增加。

* [首尾改善，意味着每年都改善吗？](studies/PowerShift/README.zh-CN.md)　截至 2026 年 10 月，首尾对比有 51 个中的 22 个增发电且降排放，三次同比都做到的为零。

* [如果每个缺测日都不利于观察到增加呢？](studies/HeatCheck/README.zh-CN.md) · [CSV](studies/HeatCheck/missing_days.csv)

## 离线复算

下载[完整仓库](https://github.com/ArtificialZeng/Climate-Energy-Observatory/archive/refs/heads/main.zip)，解压后在浏览器中打开 HTML。在仓库根目录运行以下命令，需 Python 3.10 或以上版本。各专题列出来源、版本和校验值。

~~~sh
(cd studies/MethaneSignals && python3 audit.py && python3 sql_check.py && python3 windows.py)
(cd studies/PowerShift && python3 check.py && python3 revisions.py && python3 calendar_check.py && python3 windows.py && python3 total_change.py && python3 endpoints.py)
(cd studies/MethaneReturn && python3 recount.py && python3 standardize.py && python3 thresholds.py)
(cd studies/IceWindows && python3 check.py && python3 omit_month.py)
(cd studies/HeatCheck && python3 verify.py && python3 missing_days.py)
~~~

独立分析使用公开数据，采集日期见各专题。署名与数据许可见各专题。结论由本项目负责。

[甲烷汇总](studies/MethaneReturn/REPRODUCE.md)来自 UNEP IMEO，遵循署名、非商业、相同方式共享许可。电力数据来自 Ember，遵循 CC BY 4.0。
