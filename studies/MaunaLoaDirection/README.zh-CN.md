# 为什么预报中心值与“低估”一词指向相反方向？

[English](README.md) · [简体中文](README.zh-CN.md) · [Index / 索引](../../README.zh-CN.md)

英国气象局在[2027 年预报](https://www.metoffice.gov.uk/research/climate/seasonal-to-decadal/seasonal-forecast/forecasts/co2-forecast-for-2027)表四前写道，先前预测的增幅 2.37 ppm 可能偏低。**按同一自然年基准，新公布的中心值却指向约 1.66 ppm，低于原预测。** 这处疑点涉及回顾文字，2027 年的数值预报仍可自洽。

## 还原基准

| 数值来源 | CO₂ 浓度或增幅（ppm） |
|---|---:|
| 2027 年均值与增幅 | 432.2 和 3.51 |
| 两者相减所得的 2026 年均值 | 428.69 |
| 斯克里普斯 2025 年 12 个月均值的平均数 | 427.0292 |
| 隐含的 2026 年增幅 | 1.6608 |
| [2026 年原始增幅预报](https://www.metoffice.gov.uk/research/climate/seasonal-to-decadal/seasonal-forecast/forecasts/co2-forecast-for-2026) | 2.37 |

每个输入都容许显示末位半个单位的舍入。Gemini 报告的隐含增幅减原预测结果在 −0.7742 至 −0.6442 ppm 之间。这个范围只描述舍入。统计预测区间、观测修订、基准选择及原文真实含义需要分别考察。

## 十二月如何检验

若 2026 年前 11 个月的读数维持不变，斯克里普斯十二月月均值必须**超过 434.12 ppm**，实际年增幅才会超过 2.37 ppm。这要求比十一月上升超过 5.03 ppm。68 个历史年末月差的最高值为 1.85 ppm，不能据此计算本年发生概率。若既有月值修订，须重算门槛。文字修订和最终实测应分开记录。

## 数据说明

F27、F26、O26 来自新预报的表三和表四。S、H 取自[斯克里普斯月表](https://keelinglabsites.ucsd.edu/websitedataco2/monthly_in_situ_co2_mlo.csv)第 5 列，含 1958 年起的年末配对。临时换站见[观测记录说明](https://scrippsco2.ucsd.edu/data/primary-mauna-loa-co2-record/)。N 来自独立的 [NOAA 月表](https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.csv)，两套数据分开计算。结论限于该站，全年实际误差与官方是否修订均待确认。

## 如何复查

[输入表](data.txt)与[脚本](verify.py)内嵌数据逐字节相同。脚本和数据的 SHA-256 均与 Gemini 交付记录一致。[输出](reported-output.txt)摘自 Gemini 报告，尚未独立复算。可在本目录用 Python 3.11 或更新版本复查，无第三方依赖。

```sh
shasum -a 256 -c SHA256SUMS
python3 verify.py
```
