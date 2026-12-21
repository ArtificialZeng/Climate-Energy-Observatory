# 卫星何时会再看到同一甲烷来源

<!-- study-navigation -->
[English](README.md) · [简体中文](README.zh-CN.md) · [气候与能源](../../README.zh-CN.md)

**2025 年高频组的 50 个来源中，40 个在次年观察期再次出现。只用 Sentinel-2 选点，再用其他平台复核，有 36 个中的 29 个再次出现。**

从所有上年有标记的来源看，两轮再现率由 184/523 降至 280/975。卫星覆盖与记录条件会变化，再次观测到不等于持续排放。数据按原许可署名、非商业、相同方式共享。

[数据](standardization.csv) · [离线报告](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/MethaneReturn/MethaneReturn.html) · [SHA256SUMS](SHA256SUMS)

[方法、来源与数据许可](REPRODUCE.md)

## 固定复看 50 个来源的回测

只使用 2025 年底前已入库的数据，按累计观测天数选出 50 个来源，2026 年前十个月覆盖 637 个带标记源日。按最近观测日选择的期望值为 564.9，随机选择为 61.5。同分组等概率处理。回测仅比较已观测记录，不能据此推断干预效果。

[budget_inputs.csv](budget_inputs.csv) · `python3 budget.py`

## 复算

在本目录使用 Python 3.10 或以上版本运行，保留断言。英文页提供方法和来源。

~~~sh
python3 recount.py
python3 standardize.py
python3 thresholds.py
~~~

保存 HTML 文件后用浏览器打开，在页首切换到中文。
