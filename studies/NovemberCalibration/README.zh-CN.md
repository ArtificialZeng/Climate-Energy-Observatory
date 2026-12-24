# 只换校准时段，2026 年 11 月会降到两度以下吗？

[English](README.md) · [57 个窗口](reported-windows.csv) · [报告日志](reported-output.txt) · [气候索引](../../README.zh-CN.md)

[哥白尼气候公报](https://climate.copernicus.eu/surface-air-temperature-november-2026)估计当月全球气温比 1850 至 1900 年的十一月均值高 **2.05 °C**。[世界气象组织](https://wmo.int/media/news/temperature-records-smashed-november)讨论了不同估计。本研究把历史序列固定，只改变现代产品与历史序列对齐的三十年，看同一产品能否给出相反判断。

**预设的翻转假说在报告中失败。** 按 Gemini 交付的结果，用同一套 HadCRUT5 校准时，两种产品在 57 个重叠窗口内均高于 2 °C。导出脚本与报告所列校验值不同，数值待独立复现。

|产品|最低估计|最高估计|计入输入舍入后的最低下界|
|---|---:|---:|---:|
|ERA5|1996 至 2025 年，2.101 °C|1940 至 1969 年，2.178 °C|2.1004 °C|
|GISTEMP|1959 至 1988 年，2.039 °C|1944 至 1973 年，2.056 °C|2.0293 °C|

表中给出替代方法下的单月估计，不能据此判断长期升温或巴黎协定目标。两套产品在海洋表面温度的定义也有差异。试验没有改变历史重建资料，无法消除不同重建之间的分歧。

## 如何判断翻转

只取十一月。对每个现代产品 P，将三十年窗口 W 的起始年从 1940 逐年移至 1996，计算

`P 当月值 − P 窗口均值 + HadCRUT5 窗口均值 − HadCRUT5 在 1850 至 1900 年的均值`。

两产品共用同一历史修正，不再叠加[官方逐月偏移量](https://climate.copernicus.eu/climate-bulletin-about-data-and-analysis)。每个 ERA5 与 HadCRUT5 输入各允许上下变动 0.00005 °C，GISTEMP 输入允许上下变动 0.005 °C。

同一产品若有一窗下界高于 2 °C，另一窗上界不超过 2 °C，才算翻转。最接近门槛的是 GISTEMP 的 1959 至 1988 年窗口。界限只表示小数舍入影响，不含观测和重建误差。各窗口共享观测，次数不能当概率。

## 数据与复现

- [C3S/ECMWF 的 ERA5](https://doi.org/10.24381/cds.f17050d7) 使用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 许可。取公报 CSV 的十一月 `anom_1991_2020` 列。
- [固定镜像的处理脚本](https://github.com/datasets/global-temp/blob/784072905a12e2185617d6a7dc37038239654a0d/scripts/process.py)在该版将 `GCAG` 指向[英国气象局 HadCRUT5 分析序列](https://www.metoffice.gov.uk/hadobs/hadcrut5/)，另导入 [NASA GISTEMP v4](https://data.giss.nasa.gov/gistemp/)。这两列使用定版镜像。2026 年的 HadCRUT5 不参与计算。

在当前目录使用 Python 3.8 或更新版本。[提取程序](prepare.py)会核对两份文件和输入段的摘要。遇到版本变化会停止。

```sh
curl -fLsS 'https://climate.copernicus.eu/sites/default/files/2026-12/C3S_Bulletin_temp_202611_Fig1_timeseries_anomalies_ref1991-2020_global_November_DATA.csv' -o C3S.csv
curl -fLsS 'https://raw.githubusercontent.com/datasets/global-temp/784072905a12e2185617d6a7dc37038239654a0d/data/monthly.csv' -o monthly.csv
python3 prepare.py C3S.csv monthly.csv > tb01_input.txt &&
python3 tb01_verify.py tb01_input.txt
```

从两份归档 CSV 重建的输入与报告摘要一致。[导出脚本](tb01_verify.py)通过语法检查，但其 SHA-256 与 Gemini 报告值不同，原因未知。保留导出原样，逐窗表从日志转录，未独立复算。报告中 1976 至 2005 年一行把上下界放在同一对方括号里，与脚本统一分栏的格式不同。CSV 将这两对端点分别拆列并去除多余空格。日志仅为报告摘录，无法确认是程序原样输出。

```text
Input       3087 bytes  993be43decfce67b47943a6338490194406bf8e11f2ae1a051d9ce4d3a4dae2a
Reported   10930 bytes  49b5d3042e9e0958b406288ce4b1fbb380e488b513ffa17b801251d63cc5ca64
Exported   10881 bytes  419996009a76c3abc8c5f0176b8741a8e7ba910e91b7c1251599c4f8e5f42416
```

独立核验应先用未舍入的官方原始序列重做，再单独换用 Berkeley Earth 检验历史资料选择的影响。
