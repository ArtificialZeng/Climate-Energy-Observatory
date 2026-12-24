# 去掉德国，欧盟纯电新车还领先汽油车吗？

[English](README.md) · [简体中文](README.zh-CN.md) · [Reported output / 报告日志](reported-output.txt) · [Checksums / 校验](SHA256SUMS)

**直接去掉德国，仍领先。保留德国当前登记总量、把动力结构调回上年，领先就消失。** 德国是两期都符合这两个条件的唯一国家。仅计欧盟 27 国新乘用车登记，ACEA 汽油车一栏不含混动。

| 十二个月截至 | 全盟纯电减汽油 | 扣除德国 | 恢复德国上年结构 |
|---|---:|---:|---:|
| 2026 年十月 | +232,152 | +40,887 | −272,228 |
| 2026 年十一月 | +402,701 | +146,081 | −128,727 |

**待复现。** 数字取自 Gemini App 报告。[导出脚本](audit_ev01.py)语法可解析，实得 15,449 字节，报告为 15,480 字节，摘要不符。14,294 字节输入摘要相符。[日志摘录](reported-output.txt)含逐国派生差额及版本检验。

## 两个问题的差别

[Ember](https://ember-energy.org/latest-updates/fully-electric-cars-outsell-petrol-in-the-eu-over-a-whole-year-for-the-first-time/)报道了滚动年反超。扣除一国衡量该国当期净贡献。恢复上年结构衡量在当期市场规模下，该国两种动力份额的变化有多大。先从全盟差额减去该国差额，再加上该国当前总登记数乘以上一个滚动年纯电与汽油的份额差。假设情形在表中四舍五入到整辆。

十一月若只恢复法国的结构，全盟仍领先约 22,140 辆。德国的份额差变化需撤回约 76% 才到临界点，十月则约为 46%。两期重叠十一个月，不能据此判断政策效果、个人购车替代或车队存量。

## 来源与失败标准

用 ACEA 当年累计数补入上年十二月，十月窗口另补上年十一月。先用同期对照列，再用首发版计算上个滚动年。若找不到同一个国家在两期都满足扣除后仍领先、恢复后不领先，检验就失败。两种版本及累计差分检查均指向德国。国家登记机关和下期数据可独立复核。

从下表下载七份 ACEA 月报，以月份和年份命名。[提取程序](transcribe.py)读取保留版面的文本中十一张表，核对摘要后再运行比较。此处不分发原表或 PDF。

| ACEA · PDF | SHA-256 |
|---|---|
| [October_2026](https://www.acea.auto/files/Press_release_car_registrations_October_2026.pdf) | `96b520fd2a2051f7973bd62dc92e83be99c25133335ea143bf960cecb9c9c70f` |
| [November_2026](https://www.acea.auto/files/Press_release_car_registrations_November_2026.pdf) | `ec60b7eccff86b50496084f817f09044d9b9d5bc1e1016a04dda70a2784c4989` |
| [November_2025](https://www.acea.auto/files/Press_release_car_registrations_November_2025.pdf) | `751dec723dd2e2b7d3cc33b16729b4419fb139f423cf4463c27b40d4356914c5` |
| [December_2025](https://www.acea.auto/files/Press_release_car_registrations_December_2025.pdf) | `4de214af8ce560871f0cda4a1e52ca53931bfe5a2ccc5ed55264b3ca5b6f1bcc` |
| [October_2025](https://www.acea.auto/files/Press_release_car_registrations_October_2025.pdf) | `f3e2d38c2a51cbb0a9212030768c1fc430fd2a54c7f294467e47bd5ed386bda7` |
| [November_2024](https://www.acea.auto/files/Press_release_car_registrations_November_2024.pdf) | `5832d57fc8de6e3149c710da463b88bcb4cdf01a71de4db9cdd6681ccb440e1f` |
| [December_2024](https://www.acea.auto/files/Press_release_car_registrations_December_2024.pdf) | `8320e48b24084d79b7af190a23448f8d21a08e95244e014ac22aedabca80bd7a` |

```sh
# Place the seven linked files here under the names Month_YYYY.pdf
for f in October_202{5,6}.pdf November_202{4,5,6}.pdf December_202{4,5}.pdf
do
  pdftotext -layout "$f" "${f%.pdf}.txt"
done
python3 transcribe.py
shasum -a 256 extract.txt
# 54110d32ad85ca275abbb70efaea154195faa9f060a9278ab204951847a16ba8
python3 audit_ev01.py extract.txt
```


| audit_ev01.py | SHA-256 |
|---|---|
| Reported / 报告 | `5432d957734338dc26c84f56a7dad13cf7b41062996b4c52a35591761b1f2dee` |
| Export / 导出 | `fbab99aee844585efec51ae57aad4d770e4059a08faf70ee1a9d8b17ee3f6c54` |
