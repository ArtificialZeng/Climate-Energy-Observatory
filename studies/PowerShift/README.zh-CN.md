# 风光发电增量跨过 100% 的结论有多稳

<!-- study-navigation -->
[English](README.md) · [简体中文](README.zh-CN.md) · [气候与能源](../../README.zh-CN.md)

**两次发布中，2025 年全球风光发电增量与需求增量之比从 98.99% 变为 100.29%。**

修订后全年多出 2.464 TWh，按日均折算后反而少 69.693 TWh。到 2026 年 10 月，全球发电排放强度连续 40 个月同比下降，但最近十个月有七个月总排放同比上升。增量比不能说明逐时供需匹配。

[数据](bridge.csv) · [离线报告](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/PowerShift/PowerShift.html) · [SHA256SUMS](SHA256SUMS)

## 复算

在本目录使用 Python 3.10 或以上版本运行，保留断言。英文页提供方法和来源。

~~~sh
python3 check.py
python3 revisions.py
python3 calendar_check.py
python3 windows.py
~~~

保存 HTML 文件后用浏览器打开，在页首切换到中文。
