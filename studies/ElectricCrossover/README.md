# Would battery electric cars still lead petrol without Germany?

[English](README.md) · [简体中文](README.zh-CN.md) · [Reported output / 报告日志](reported-output.txt) · [Checksums / 校验](SHA256SUMS)

**Yes if Germany is left out. No if Germany keeps its current market size and returns to its previous shares.** Germany alone passed both tests in both overlapping years. The comparison covers EU27 new passenger car registrations. The ACEA petrol column excludes hybrids.

| 12 months ending | EU27 electric minus petrol | Exclude Germany | Restore German mix |
|---|---:|---:|---:|
| October 2026 | +232,152 | +40,887 | −272,228 |
| November 2026 | +402,701 | +146,081 | −128,727 |

**Replication pending.** Figures come from the Gemini App report. Its [exported script](audit_ev01.py) parses but has 15,449 bytes versus 15,480 reported and a different digest. The 14,294-byte input digest matches. The accompanying [log extract](reported-output.txt) records the reported checks and derived balances.

## Two different questions

[Ember](https://ember-energy.org/latest-updates/fully-electric-cars-outsell-petrol-in-the-eu-over-a-whole-year-for-the-first-time/) reported the rolling-year crossover. Removing a country measures its current contribution. Restoring its earlier mix measures how much its shares have changed while holding current registrations fixed. For each country subtract its own balance from the EU balance, then add current total registrations times its **previous** rolling-year electric share minus petrol share. The resulting hypothetical counts above are rounded to whole cars.

For November, restoring France’s mix still leaves a lead of about 22,140. Germany’s balance would reach the tipping point after undoing roughly 76% of its share change. The October figure is 46%. The two windows share eleven months. Neither comparison identifies a policy effect, displacement of individual petrol purchases or the composition of the whole fleet.

## Source and failure test

Combine the ACEA year-to-date column for each month with the previous December and, for October, November. Use comparison columns for the prior year, then repeat with first releases. The test fails without a common country that leaves a positive balance on removal and a nonpositive one after reweighting. Both vintages and a sensitivity check using differences in cumulative releases identify Germany. National registers and the next release can test this independently.

Download the seven releases from ACEA. Save them under the month and year labels below. [The extractor](transcribe.py) reads 11 tables from the local layout text. Verify the digest before running the comparison. No publisher tables or PDFs are bundled.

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
