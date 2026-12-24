# 上层回流抵消了多少佛罗里达海流增温带来的热输送？

[English](README.md) · [简体中文](README.zh-CN.md) · [Index / 索引](../../README.zh-CN.md) · [Inputs / 输入](extract.py) · [Python](analysis.py) · [Reported output / 日志](reported-output.txt) · [SHA-256](SHA256SUMS)

**在这套月均网格中约为四分之一。** Gemini 报告全期抵消率为 26.38%，逐一删除 20 个年度后为 23.48% 至 28.99%。全部低于立项时设定的 50%。

| 固定流速下的温度贡献 | Sv °C | 热输送当量（PW） |
|---|---:|---:|
| 佛罗里达海峡全深 | +17.1428 | +0.07014 |
| 其余断面上层 1100 米，去除埃克曼分量 | −4.5226 | −0.01851 |

[Petit 等](https://essd.copernicus.org/preprints/essd-2026-922/) 讨论了环流两支增温对热输送的影响。这里分母只用佛罗里达海峡的温度项。该比例不能说明翻转环流强度变化了多少。

## 方法与边界

以 2014 年 12 月为分界，把 2004 年 12 月至 2024 年 11 月分为两段。逐个日历月，以两期平均流速乘两期保守温度均值差，按有效网格面积积分，再对月份平均。向北为正，上层中洋温度项取负后除以海峡温度项。每次剔除一个从 12 月起算的年度，同时删除其流速行与温度列。

主检验包含西边界楔区。去掉楔区时，报告的抵消率升至 34.56%。月均网格重建的断面总热输送变化为 +0.044195 PW，官方序列为 +0.043766 PW。月内协变及翻转深度变化仍需单独检查，不能据此作气候归因。

## 核验方法

数据取自 [Moat 等 RAPID-MOCHA-WBTS v2024-2](https://doi.org/10.5285/5c39bf4e-5140-5546-e063-7086abc027bc)，另见[方法文件](https://rapid.ac.uk/sites/default/files/rapid_data/data/moc_transports_supporting_information_2026.pdf)。在此目录把[网格](https://rapid.ac.uk/sites/default/files/rapid_data/data/RAPID_gridded_v2024-2.nc)保存为 `grid.nc`，[输送序列](https://rapid.ac.uk/sites/default/files/rapid_data/data/RAPID_transports_v2024-2.nc)保存为 `v24.nc`。在装有 NumPy 和 h5py 的 Python 3 环境依次执行 `python3 extract.py` 和 `python3 analysis.py data.txt`。程序核对两份原始文件和矩阵摘要。

**待独立复现。** 日志节选来自 Gemini App。输入摘要相符，解码程序通过语法解析，但源码摘要不同。未独立复算。建议用原始十天场和可变翻转深度外验。

报告给出的源码 SHA-256 为 `674d6442f0fca41968df76691ae54860e42d22dc2ec5087cae8101c73ba03d93`，解码所得为 `f7f5b7c0fa483770e1aba974bb36d3f473f5649c1ad5c3679c1aec948ef91dba`。
