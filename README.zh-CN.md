# 气候与能源

[English](README.md) · [简体中文](README.zh-CN.md) · [AI4Science](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/README.zh-CN.md)

## 换一个比较口径，全球趋势还成立吗？

核查电力数据修订、甲烷重复观测、两极海冰与高温站点。高温假设未通过主要检验，相关样本和门槛一并保留。

![气候与能源](overview.zh-CN.svg)

## 研究结果

| 专题 | 主要发现 | 证据 |
| --- | --- | --- |
| [甲烷预警的两个指标](studies/MethaneSignals/README.zh-CN.md) | 有无反馈两组的“可能已停止”占比相差 38.6 个百分点，检出频率记为零的比例相差 1.8 个百分点。无法据此判定反馈的效果。 | [计数](studies/MethaneSignals/cells.csv) · [离线报告](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/MethaneSignals/MethaneSignals.html) |
| [风光发电增量跨过 100% 的结论有多稳](studies/PowerShift/README.zh-CN.md) | 两次发布中，2025 年全球风光发电增量与需求增量之比从 98.99% 变为 100.29%。 | [数据](studies/PowerShift/bridge.csv) · [离线报告](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/PowerShift/PowerShift.html) |
| [卫星何时会再看到同一甲烷来源](studies/MethaneReturn/README.zh-CN.md) | 2025 年高频组的 50 个来源中，40 个在次年观察期再次出现。只用 Sentinel-2 选点，再用其他平台复核，有 36 个中的 29 个再次出现。 | [数据](studies/MethaneReturn/standardization.csv) · [离线报告](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/MethaneReturn/MethaneReturn.html) |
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

独立分析使用截至 2026 年 12 月 21 日 UTC 采集的公开数据。署名与数据许可见各专题。结论由本项目负责。

[甲烷汇总](studies/MethaneReturn/REPRODUCE.md)来自 UNEP IMEO，遵循署名、非商业、相同方式共享许可。电力数据来自 Ember，遵循 CC BY 4.0。
