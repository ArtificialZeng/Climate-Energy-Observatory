# 风光发电连续一年超过水电最高月

[English](README.md) · [双语交互图](HydroLine.html#zh) · [逐月原数](months.csv) · [滚动全年](windows.csv)

2025 年 11 月至 2026 年 10 月，按各月天数折算，全球风电与太阳能合计的月内日均发电量，每月都高于 Ember 自 2019 年 1 月起的全球月表中水电最高月的日均值。83 个滚动年度中，仅最后一个满足。不能由月均值推断逐日、逐小时出力或供电可靠性。

| 2026 年文件修改日 | 风光最低月日均 | 水电最高月日均 | 领先幅度 | 按整月比较的差额 |
|---|---:|---:|---:|---:|
| 12 月 1 日 | 14.889 TWh | 14.584 TWh | 2.09% | 105 GWh |
| 12 月 21 日 | 14.955 TWh | 14.595 TWh | 2.47% | 229 GWh |

## 为什么关键是 12 月

以月内日均值比较，2025 年 12 月恰好是这一年太阳能最低、风电最高、合计也最低的月份。任意配对都必须用到太阳能最低月，即使配上最高风电也只能达到实际的这个数值。因此，实际配对已经把最低值抬到上限。两份文件中，只有最后一个滚动年度的实际配对达到了各自的最高可能下限。

[月份重排](alignment.csv)使用风电和太阳能两个单项，主比较采用直接发布的合计项。原表中单项之和与合计项最多相差 1 GWh。新版的 479,001,600 种月份配对中，11,612,160 种可使全年每月都超过水电峰值。仅做[循环移动](shifts.csv)时有 3 种通过。重排保留各月日均值，月份长短不同，重排不保证年总量守恒。数量仅用于描述，不能解释为概率。这些问题是在数据探索中选取的。

## 哪些对照会改变结果

- 2026 年 2 月只有 28 天，风光发电 452.667 TWh，比 2024 年 7 月水电峰值 452.438 TWh 仅多 0.229 TWh。改按日均值，关键两个月变成 2025 年 12 月、2024 年 7 月，均为 31 天。按发电份额比较没有全年通过的窗口。
- [年表与月表合计](years.csv)存在差异。若按能源分别将每年的月表同比例缩放到年表总量，并假设 2026 年沿用 2025 年因子，新版日均领先缩为 0.73%，整月电量落后 7.643 TWh。该分配为假设，另有[其他分配方式](controls.csv)。
- 同一份新版月表中，若仅将西班牙两版都有的数值换回旧版，其他项保持不变，整月差额会从正 229 GWh 变为负 236 GWh。该[算术情景](counter.csv)用于检验敏感程度，没有归因意义。
- 新版中 51 个市场有完整的 94 个月风光合计、水电和总发电数据。分别从全球两项中[逐个扣除市场](exclusions.csv)，重新寻找两项极值。扣除中国、美国或德国中任一市场，日均比较均不再全年超过水电峰值，但仍连续 12 个月超过同期水电。另见[固定样本](panels.csv)、[各组重排](geography.csv)与[版本变化](revisions.csv)。

## 离线复算

在新解压目录使用 Python 3.10 以上版本的标准库运行。输入为整数 GWh，逐日均值用 GWh/日，图中除以 1,000 转为 TWh。原表行号从标题行 1 开始。

```sh
shasum -a 256 -c SHA256SUMS
python3 hydro.py
python3 changes.py
python3 robustness.py
python3 verify.py
python3 render.py
```

独立核验程序用 SQLite 重算 498 组滚动比较，用另一种算法验证配对上限与数量，再检查循环移动、逐市场扣除、年表调整与单个市场替换。完整原表可按以下命令核验。文件校验值见 [extract.py](extract.py)，版本变化时需要分开处理。

```sh
python3 extract.py old.csv new.csv annual.csv
python3 verify.py --raw old.csv new.csv annual.csv
```

[Ember 月表](https://ember-energy.org/data/monthly-electricity-data/) · [月表 CSV](https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_monthly_global.csv) · [年表](https://ember-energy.org/data/yearly-electricity-data/) · [年表 CSV](https://files.ember-energy.org/public-downloads/generation/outputs/release_generation_yearly_global.csv) · [方法第 11 至 12 页](https://files.ember-energy.org/public-downloads/ember_electricity_data_methodology.pdf) · [旧版存档](https://environmentdashboard.org/data/electricity/ember/monthly-mix-world)

两个修改日期对应同一资料的不同版本，不能当作独立观测。旧版存档解压后已逐字节核对，年表修改日为 12 月 1 日。世界行使用估计值，后续版本可能修订。资料版权归 Ember，按照 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 节选、计算、绘图和翻译。
