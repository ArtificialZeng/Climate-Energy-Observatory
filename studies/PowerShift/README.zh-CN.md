# 风光发电增量跨过 100% 的结论有多稳

<!-- study-navigation -->
[English](README.md) · [简体中文](README.zh-CN.md) · [气候与能源](../../README.zh-CN.md)

**两次发布中，2025 年全球风光发电增量与需求增量之比从 98.99% 变为 100.29%。**

修订后全年多出 2.464 TWh，按日均折算后反而少 69.693 TWh。到 2026 年 10 月，全球发电排放强度连续 40 个月同比下降，但最近十个月有七个月总排放同比上升。增量比不能说明逐时供需匹配。

[数据](bridge.csv) · [离线报告](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/PowerShift/PowerShift.html) · [SHA256SUMS](SHA256SUMS)

## 电源比较与地区覆盖

2019 年 1 月至 2026 年 10 月共 94 个月，太阳能发电有 21 个月超过风电、14 个月超过核电，未超过水电、气电或煤电。总可再生能源在最近 14 个滚动年度高于煤电。两者同时扣除中国后，83 个滚动年度都高于煤电。把水电替换成各月此前三年的同月均值，全球连续领先期变为 13 个窗口。

固定 51 个经济体，从 2022 年 7 月到 2026 年 10 月有完整资料。按发电量加权，40 次年度同比中强度全部下降。按经济体等权为 30 次，扣除中国后按发电量加权为 32 次。

[panel.csv](panel.csv) · `python3 crossings.py && python3 breadth.py`

## 复算

在本目录使用 Python 3.10 或以上版本运行，保留断言。英文页提供方法和来源。

~~~sh
python3 check.py
python3 revisions.py
python3 calendar_check.py
python3 windows.py
~~~

保存 HTML 文件后用浏览器打开，在页首切换到中文。
