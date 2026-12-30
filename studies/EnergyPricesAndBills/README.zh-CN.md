# 批发价回落后的欧洲电价、气价与能源账单

[English](README.md) · [简体中文](README.zh-CN.md) · [气候、海洋与能源](../../README.zh-CN.md) · [双语清单 CSV](records.csv)

> 这些记录由 Gemini（Carbon，High）依据公开资料整理，发布时未独立复算。部分记录使用同一批数据，或转述所引文献的研究结果。

- [273 · 批发气价回落数年后，2026 上半年欧盟工业与居民电价为何仍高出危机前五成且税费差距拉大？](#r273)
- [301 · 批发气价回落三年后欧洲能源贫困为何仍卡在 8.8%：温暖南欧与法国居高不下、严寒北欧垫底的建筑能效悖论？](#r301)
- [371 · 欧盟 2026 上半年居民含税气价仍高出疫前 63.6%，真是政府“税楔翻倍”所致吗？Eurostat `nrg_pc_202` 拆解补贴复位与税前刚性、管网分摊效应及 2027 断俄 LNG 与 2028 ETS2 双波段冲击？](#r371)
- [382 · Eurostat `nrg_pc_203` 最新 2026-S1 显示欧洲工厂实际气价仍高疫前 83.9%，统一热值对标美国 EIA 究竟贵几倍？为何荷兰税前最低却到厂第三贵，而波兰低成本避风港被证伪？](#r382)
- [463 · Eurostat `nrg_pc_204_c`（2025 全 27 国）显示过网费与税费合计占居民电费 56.8%、PPS 下东欧三国反超德国且爱卢荷现负税费，为何批发气电回落后欧洲家庭账单依旧易涨难跌？](#r463)
- [473 · Eurostat `nrg_pc_203_c`（2025 25 国）显示欧盟中型工厂气价仍为 2019 年 2.0 倍且荷兰（0.0772 €）比一墙之隔比利时（0.0496 €）贵 56%，欧洲制造业的燃料成本铁锁究竟由谁铸成？](#r473)
- [484 · Eurostat `nrg_pc_205_c`（2025 全 27 国）显示欧盟中型工厂电价较 2019 涨逾五成、跨国相差 3.5 倍且匈牙利民低工高，2026H1 最新洗牌与“大厂免税、中厂硬扛”真相如何？](#r484)

<a id="r273"></a>

## 273 · 批发气价回落数年后，2026 上半年欧盟工业与居民电价为何仍高出危机前五成且税费差距拉大？

Gemini 报告，核对 Eurostat 截至 2026 年上半年的工业与居民电价全表显示，欧盟中大型工业（2,000–19,999 MWh）与高耗能大工业（20,000–69,999 MWh）净电价（X_VAT）分别达 0.1559 与 0.1346 欧元/千瓦时，仍较 2019 年上半年高 49.2% 与 59.1%（高耗能档较 2025 下半年止跌微升），主因不含税能源与电网费（X_TAX）仍高出 74.8% 与 76.9%。欧盟典型居民含税电价（I_TAX）达 0.2832 欧元/千瓦时，较 2023 上半年峰值仅跌 1.9%，因各国补贴退出令税费反弹 60.4%（+0.0303 欧元/千瓦时），吞噬了同期税前降幅的 84.6%。欧盟内部中大工业五大高成本国对四大低成本国均值价差较 2019 上半年扩大 99.4% 至 0.0934 欧元/千瓦时；高耗能档德国对西班牙价差扩大至 10.4 倍，波兰与捷克工业净电价反超德国。

### 证据与报道范围

X_TAX 未拆能源与网费，部分 2026-S1 数据为临时值 p；扣累计通胀后居民实际涨幅基本抹平但工业实际溢价与区内价差仍显着。未独立复算，待外部核验。

Eurostat SDMX/TSV 原表 [nrg_pc_205](https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/nrg_pc_205?format=TSV) 与 [nrg_pc_204](https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/nrg_pc_204?format=TSV)（2019-S1 至 2026-S1）；Eurostat 2026-10-30 与 2026-11-04 官方新闻稿（DDN-20261030-2、DDN-20261104-1）。

---

<a id="r301"></a>

## 301 · 批发气价回落三年后欧洲能源贫困为何仍卡在 8.8%：温暖南欧与法国居高不下、严寒北欧垫底的建筑能效悖论？

Gemini 报告，交叉审计 Eurostat 2025 年 EU-SILC 无法保持住宅温暖（ilc_mdes01，含 B_60/A_60 分层）与严重物质社会剥夺率（ilc_mdsd11，2015–2025 年）发现：批发气价回落三年后，2025 年欧盟仍有 8.8% 居民主观取暖无力（滞留 2021→2023 危机涨幅的 51.4%），27 国中 19 国高于 2021 年危机前（法国 +5.5 pp 至 11.5%、荷兰 +4.2 pp、瑞典 +3.0 pp、德国 +2.4 pp），且罗马尼亚（+1.1 pp）、瑞典（+0.6 pp）、斯洛文尼亚（+0.3 pp）、丹麦（+0.1 pp）4 国在 2024→2025 年逆势反弹。贫困层（B_60）欧盟均值由 2021 年 16.4% 升至 2025 年 19.6%（非贫困 A_60 6.7% 的 2.93 倍），11 国超 20%、5 国破 30%（希腊 36.1%、塞浦路斯 34.6%、保加利亚 33.1%、立陶宛 31.6% p、葡萄牙 30.6%），荷兰贫困层激增 +13.7 pp 居首，且 7 国向非贫困层外溢超 9%。在欧盟整体 SMSD 2021→2025 完全持平于 6.3% 的背景下，取暖无力率较 SMSD 净高 +2.5 pp，其中葡萄牙（+11.3 pp）、立陶宛（+11.2 pp p）、塞浦路斯（+9.1 pp）、西班牙（+7.8 pp）、法国（+4.5 pp）、荷兰（+4.0 pp）凸显老旧建筑保温短板与关税盾牌/补贴退坡叠加的“纯取暖溢价”，而严寒的芬兰（-0.7 pp）、爱沙尼亚（-0.4 pp）、拉脱维亚（-0.5 pp）依托集中供热与建筑保温反低于一般物质剥夺率，直接呼应 2026-07 欧盟对全部 27 国启动 EPBD 转化侵权程序与 867 亿欧元社会气候基金（SCF）靶向分配争议。

### 证据与报道范围

主观问卷≠客观能耗或能源供应短缺，十年基线 16 国实为改善，缺 HBS 客观支出、HDD 气温修正与夏季制冷维度，含多国 b/p 断代标记。未独立复算，待外部核验。

Eurostat [ilc_mdes01](https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/ilc_mdes01?format=TSV) 与 [ilc_mdsd11](https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/ilc_mdsd11?format=TSV)（2015–2025）；Eurostat [ddn-20261202-1](https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20261202-1)（2026-12-02）；RICS [EPBD Implementation 2026](https://www.rics.org/content/dam/ricsglobal/documents/reports/EPBD-implementation-2026-corrected-v4.pdf)（2026-11-11）与 EC [Social Climate Fund](https://employment-social-affairs.ec.europa.eu/policies-and-activities/funding/social-climate-fund_en)。

---

<a id="r371"></a>

## 371 · 欧盟 2026 上半年居民含税气价仍高出疫前 63.6%，真是政府“税楔翻倍”所致吗？Eurostat `nrg_pc_202` 拆解补贴复位与税前刚性、管网分摊效应及 2027 断俄 LNG 与 2028 ETS2 双波段冲击？

Gemini 报告，核对 Eurostat 2026 年 10 月 30 日发布的居民天然气价格最新半年表（`nrg_pc_202`，更新至 2026-S1，`ddn-20261030-3`）并交叉 2026 年正式生效的两部欧盟法规《(EU) 2026/261 号俄气禁运条例》与《(EU) 2026/667 号 ETS2 延期条例》及 RAP/Agora（2026-12）、BEUC（2026）研究发现：首先纠偏初始线索“税楔翻倍”的基线错觉——2026-S1 居民含税气价（0.1103 欧元/kWh）虽较 2019-S1（0.0674）高出 63.6%，且 2022-S2→2026-S1 间税费绝对额回升（+0.0200 欧元）确实吞噬了税前降价（-0.0222 欧元）的 90.1%，但所谓税楔占比由 13.7%“翻倍”至 32.1% 仅是对比 2022 年危机紧急补贴谷底（卢/拉/意一度出现负税楔）；相对 2019-S1 常态税楔（31.6%），2026-S1 仅微升 0.5 个百分点，真正贡献长期账单涨幅 67.1% 的是税前气源与管网费用（`X_TAX` 较疫前高 62.5%）。报告同时完成四项排雷：指出主表 2 实为 23 个已披露国（燃气大国波兰在 2026-S1 属统计保密 `c`）；点破 S2 淡季固定费分摊导致 2025-S2（0.1228）而非 2022-S2（0.1125）才是含税峰值，同季节对比 2026-S1 同比降 3.5%；纠正 `nrg_pc_202_c` 为年度表（仅至 2025）且瑞典（0.2201 欧元，覆盖不足 1% 住户）系小众城网特例、荷兰 55.2% 最高税楔未计入电费表每年 628.96 欧元定额退税；而匈牙利（0.0330 欧元，2026 预算拨款 5,670 亿福林+12 月追加 426 亿）、克罗地亚（5% 优惠税率延至 2027-03）与罗马尼亚（限价延至 2027-03）全靠财政与国企承压。结构趋势上，2021–2025 年欧盟居民用气量已降 24%，固定管网折旧分摊至递减用户群的早期“管网死亡螺旋”已在法、丹等国显现（BEUC 模拟 2030 年仅管网费或令部分国年账单增逾 300 欧元）；而政策层面未来两年将迎两步接力冲击——第一波为 2027 年 1 月 1 日（《(EU) 2026/261》三天后生效）全面禁止长协俄罗斯 LNG 进口（9 月 30 日禁绝俄管道气），直接支撑 `X_TAX` 底部；第二波为经《(EU) 2026/667》法定推迟一年至 2028 年正式开征的 ETS2 建筑取暖碳价（按 ECB 46 欧元/吨基线预计再推高终端气价约 10%，无本土碳税的中东欧与南欧承压最剧）。

### 证据与报道范围

波兰 2026-S1 保密缺席国别表，`nrg_pc_202_c` 分项仅至 2025 年度，且不含发票外补贴与荷兰电表退税。未独立复算，待外部核验。

Eurostat [`nrg_pc_202`](https://ec.europa.eu/eurostat/databrowser/product/view/NRG_PC_202) & 新闻稿 [ddn-20261030-3](https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20261030-3)（2026-10-30）；EUR-Lex [Regulation (EU) 2026/261](https://eur-lex.europa.eu/eli/reg/2026/261/oj/eng)（俄气禁运）& [Regulation (EU) 2026/667](https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=OJ:L_202600667)（ETS2 延至 2028）；RAP & Agora Energiewende [Gas Networks Decommissioning Handbook](https://www.raponline.org/wp-content/uploads/2026/12/rap-agora-yovchev-kraus-limiting-liabilities-decommissioning-handbook-dec-2026.pdf)（2026-12）；BEUC [2026-039](https://www.beuc.eu/sites/default/files/publications/BEUC-X-2026-039_How_to%20ensure_consumers_are_protected_during_the_gas_phase-out.pdf)；MNB Hungary 2026 Budget。

---

<a id="r382"></a>

## 382 · Eurostat `nrg_pc_203` 最新 2026-S1 显示欧洲工厂实际气价仍高疫前 83.9%，统一热值对标美国 EIA 究竟贵几倍？为何荷兰税前最低却到厂第三贵，而波兰低成本避风港被证伪？

Gemini 报告，全量核对 Eurostat 2026 年 10 月发布的非居民/工业天然气全表（`nrg_pc_203`，截至 2026-S1，覆盖 25 个有管网成员国）并统一高热值（GCV/HHV）与 2026-S1 欧美元均值汇率（1.167）交叉美国 EIA 月度工业气价（`n3035us3m`）、覆盖率（`n3035us4a`）、2026-11《短期能源展望》及《(EU) 2026/261 号俄气禁运条例》发现：第一，工业用气成本底座永久性抬升且 2026-S1 环比逆势反弹—— 标准中型厂（I3 档 `GJ10000-99999`）实际到厂价（`X_VAT`）为 0.0616 欧元/kWh（61.6 欧元/MWh），仍高于 2019-S1 达 +83.9%（11 国涨超 80%，荷/德/奥/瑞/丹五国翻倍）；补入主表未列的 2025-S2（0.0605）后更暴露 2026-S1 实为环比回升 +1.8%，主因多国年初上调国内碳税、消费税与配网费将不可抵扣税费推高至 0.0108 欧元/kWh（占 17.5%，绝对额较疫前涨 +116%）。第二，跨大西洋硬对标锁定 3.3–4.4 倍刚性鸿沟：同期美国 EIA 管网工业均价（含 1–2 月极寒脉冲）折合 15.62 欧元/MWh（二季度常态仅 12.1 欧元），欧洲 I3 均值高达其 **3.94 倍**（德国 4.37 倍、荷兰 5.37 倍）；即便剔除 EIA 零售仅覆盖 13.4% 工业量的局限、将欧洲享税费豁免的 I5 大工业档（ 46.8 欧元/MWh、德 45.8 欧元/MWh，较疫前暴涨 +91.8% 甚至甚于 I3）对标美国 86.6% 大工业直购价（~13.45 欧元/MWh），美欧仍存 **3.3–3.6 倍**（计入账外 EU ETS1 购碳成本后 4.0–4.5 倍）的物理液化船运刚性裂谷。第三，精准破译欧盟内部“20 MW ETS1 门槛夹层”并证伪波兰优势：I3 中型厂（Mittelstand）热功率多低于 20 MW 门槛，既无 EU ETS1 免费配额又惨遭西北欧非 ETS 重税——荷兰税前 0.0416 全欧最低，却因累退能源税第 2–4 档高达 50.4%（0.0423 欧元）沦为全欧第三贵（0.0839）；德（22.4%，BEHG 碳价+取消退税+配网费涨 11%）、法（20.3%，消费税翻倍至 16.39 欧元/MWh）、瑞（30.8%）、丹（28.9%）、奥（24.9%）紧随其后；而原线索假设的“波兰低气价避风港”被原表证伪（波兰税前 0.0621 全欧第三贵致到厂 0.0632 高于欧盟均值与法意捷），真正内部低价锚点实为比利时（0.0439，泽布吕赫枢纽）与西班牙（0.0493）。同时排清五雷（区分 I3 vs I5/I6 低 24%–35% 但不含 ETS 账外购碳、区分居民相对涨幅与绝对增量基数差、瑞典 +6.1% 含约 3 pp 克朗升值幻觉、德国 `b` 断点与 2024 需求毁灭消费权重幸存者偏差、S1 税费重置季节性），并指出在 2026 下半年中东航运冲击与 2027-01-01《(EU) 2026/261》长协俄 LNG 禁运生效前，2026-S1 恐已是本轮成本谷底。

### 证据与报道范围

发票口径不含账外 ETS 购碳与事后补贴，德国存 `(b)` 断点，2026-S1 尚未映出下半年地缘气价跳涨，且美方 EIA 零售样本覆盖率有限。未独立复算，待外部核验。

Eurostat [`nrg_pc_203`](https://ec.europa.eu/eurostat/databrowser/product/view/NRG_PC_203) & [Natural Gas Price Statistics 2026-S1](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Natural_gas_price_statistics)（2026-10）；EIA [U.S. Natural Gas Industrial Price `n3035us3m`](https://www.eia.gov/dnav/ng/hist/n3035us3m.htm)、[Coverage `n3035us4a`](https://www.eia.gov/dnav/ng/hist/n3035us4a.htm) & [STEO Nov 2026](https://www.eia.gov/outlooks/steo/)；EUR-Lex [`Regulation (EU) 2026/261`](https://eur-lex.europa.eu/eli/reg/2026/261/oj/eng)（2027-01-01 俄 LNG 禁令）；Belastingdienst [Energiebelasting 2026](https://www.belastingdienst.nl/)；EDF Accise Gaz 2026。

---

<a id="r463"></a>

## 463 · Eurostat `nrg_pc_204_c`（2025 全 27 国）显示过网费与税费合计占居民电费 56.8%、PPS 下东欧三国反超德国且爱卢荷现负税费，为何批发气电回落后欧洲家庭账单依旧易涨难跌？

Gemini 报告，全量复算 Eurostat 2026 年 10 月 19 日更新的居民电价组件库（`nrg_pc_204_c` 2025 全 27 国），并抢先交叉 10 月 30 日最新半年度电价公报（`ddn-20261030-2`, `nrg_pc_204` **2026H1**）、ACER-CEER《2026 零售市场监测报告》（09-30/12-02 勘误）、德国联邦政府与议院 BNetzA 拥堵成本通报（09-07/12-07）、荷兰 ACM、卢森堡政府公报（07-14）及欧委会《2026 匈牙利国别报告》（`SWD(2026) 217`, 06-03）发现：第一，先纠偏“网+税占比 56.8% 创纪录”的误读，精准拆出**退潮期 `92.9%` 棘轮回吞机制**：2019–2020 年欧盟居民电费网+税占比原本高达 `68.9%–69.5%`；2019–2025 六年总涨 `+0.0737 €/kWh` 中 `78.4%` 来自电能供应本身，但在 **2023–2025 批发退潮期**，电能成本回落 `-0.0410 €/kWh`（`-24.8%`），而**过网费连续六年单边上涨（`+0.0091 €`）叠加临时税补退坡（`+0.0290 €`）合计回吞 `+0.0381 €/kWh`，吞噬了 `92.9%` 的电价降幅**，致总账单仅微跌 `-1.0%`！第二，抢先用 **2026H1 最新半年度数据（`nrg_pc_204`）** 揭开 2025–2026 政策剧变引发的格局大洗牌：① **名义电价榜首易主**：爱尔兰 2026 预算案终止全民 `€250` 账单抵扣（`Scheme IV`）后，含税电价在 2026H1 同比跳涨 **`+19.8%` 至 `0.3871 €/kWh`，一举反超德国（因 2026 动用 `65 亿欧` 联邦预算补贴输电网费降至 `0.3618 €`）登顶全欧最贵**；② **东欧 PPS 休克**：罗马尼亚 2025-07-01 取消限价后 2026H1 同比飙涨 **`+51.6%` 至 `0.469 PPS`** 稳居全欧第一，波兰升至第二（`0.411 PPS`），捷克则在 2026-01-01 由国家财政接盘 `410 亿克朗` POZE 光伏附加费后回落至 `0.343 PPS`；③ **重税与补贴分化**：**丹麦议会《第 1775/2025 号法案》将 2026–2027 电力税狂砍 `99%` 至欧盟底线 `0.8 øre/kWh`**；荷兰保留常态化 `€628.96/年` 能源税定额退税并“抑气促电”，同时电网拥堵迫使 2020–2030 投资预测翻倍至 `700 亿欧`（家庭年网费预计 2030 再涨 `50%–70%`）；卢森堡 2026 拨款 `1.5 亿欧` 直补网费令其 PPS 跌进全欧最低前三（`0.155`）；而匈牙利行政限价（`0.108 €`）遭欧委会 `SWD(2026) 217` 警示拖累财政赤字扩至 `6.2%` GDP。第三，揭示“电气化税负倒挂”与四大方法学排雷：ACER 指出高网费与电税将多数国家终端电/气比价推过 `2.0` 红线（单位能量电税约为气税 `1.4 倍`），直接阻滞热泵与电车普及，且全欧仅 `7%` 家庭签动态电价；欧盟《电网一揽子法案》将“前瞻性投资”入账 RAB 令未来 3–5 年过网费刚性承压。排清 `nrg_pc_204_c` 年均平摊掩盖年中突变、`Band DC` 对北欧高耗电与匈牙利 `2,523 kWh` 阶梯断崖的代表性偏差、`ALLOW` 记账通道扭曲过网费百分比及 `` 聚合断点。

### 证据与报道范围

2026 全年三元组件拆分待 2027-10 出炉，各国补贴依赖年度财政拨款，批发向零售长约传导滞后 6–18 个月。未独立复算，待外部核验。

Eurostat [`nrg_pc_204_c`](https://ec.europa.eu/eurostat/databrowser/product/view/NRG_PC_204_C)（10-19）、[`nrg_pc_204`](https://ec.europa.eu/eurostat/databrowser/view/nrg_pc_204/default/table?lang=en) & [`ddn-20261030-2` 2026H1](https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20261030-2)（10-30）；ACER-CEER [2026 Retail Monitoring](https://www.acer.europa.eu/sites/default/files/documents/Publications/ACER-CEER-2026-Retail-Monitoring.pdf)（09-30/12-02）；Bundesregierung [Netzentgelte](https://www.bundesregierung.de/breg-de/aktuelles/niedrigere-netzentgelte-2382396)（12-07）& Bundestag [`hib 1210750`](https://www.bundestag.de/presse/hib/kurzmeldungen-1210750)（09-07）；ACM NL [Netkosten tot 2050](https://www.acm.nl/system/files/documents/ontwikkeling-netkosten-tot-en-met-2050-en-de-kostenverdeling-via-nettarieven.pdf)；DG ENER [European Grids](https://energy.ec.europa.eu/topics/infrastructure/european-grids_en) & [Czechia POZE](https://energy.ec.europa.eu/topics/markets-and-consumers/energy-consumers-and-prosumers/unlock-your-power/unlock-your-power-czechia_en)；EC [Hungary `SWD(2026) 217`](https://economy-finance.ec.europa.eu/document/download/5d1d6502-7eb9-4f3a-a6e5-59a4037cea6d_en?filename=HU_SWD_2026_217_1_EN_autre_document_travail_service_part1_v3.pdf)（06-03）；Gouvernement LU [Subventions 2026](https://gouvernement.lu/en/gouvernement/delles-lex/actualites.gouvernement2024%2Ben%2Bactualites%2Btoutes_actualites%2Bcommuniques%2B2026%2B07-juillet%2B14-delles-subventions-prix-gaz-electricite.html)（07-14）。

---

<a id="r473"></a>

## 473 · Eurostat `nrg_pc_203_c`（2025 25 国）显示欧盟中型工厂气价仍为 2019 年 2.0 倍且荷兰（0.0772 €）比一墙之隔比利时（0.0496 €）贵 56%，欧洲制造业的燃料成本铁锁究竟由谁铸成？

Gemini 报告，全量复算 Eurostat `nrg_pc_203_c`（2025 完整 25 国），并抢先联立 **2026 年 11 月 4 日最新半年度工业气价公报（`ddn-20261104-2`, `nrg_pc_203` 2026H1）**、荷兰财政部《2026 税率关键表》、德国联邦政府废除储气附加费法案、BNetzA `KANU 2.0` 加速折旧新规与 DEHSt 碳价拍卖、ACER 2026 冬季/脱碳报告、IEA《Q3-2026 天然气市场报告》及美国 EIA `N3035US3` 发现：第一，**一举纠偏原线索两大硬伤**：① **彻底翻案“荷兰高网费”误判**——荷兰工业输气过网费（`NETC 0.0019 €/kWh`）反而是**全欧洲最低之一**！荷兰工厂税前气价（`0.0421 €`）甚至比比利时（`0.0478 €`）**便宜 `11.9%`**；荷兰对邻国高达 **`+55.6%`** 的总价溢价 **`100%` 由单边能源税（`0.0351 €/kWh`，为比利时 `0.0018 €` 的 `19.5 倍`！）制造**，系荷兰政府将工业第 3 档气税狂提 `3.5 倍`（`0.0902 → 0.3157 €/m³`，2026 年进一步升至 `0.33085 €/m³`）所致；② **纠偏欧盟气价峰值年份**：由于工业长约开票传导滞后，欧盟中型工厂气价真正峰值在 **2023 年（`0.0756 €`）** 而非 2022 年（`0.0742 €`）。第二，解剖**德国 2026 政策“左袋减、右袋加”与 2026 下半年气价二次警报**：① **德国减负反被网费与碳价吞噬**：德国于 2026 年 1 月 1 日废除备受争议的 `Gasspeicherumlage` 储气附加费（原 `0.289 ct/kWh`，由联邦预算兜底 `30–34 亿欧` 累计亏空），但与此同时德国国家碳排放交易（`nEHS`）于 2026 切入 **`€55–65/吨`** 拍卖区间，且高达 **`86%`** 的德国地方配气网（DSO）启动 BNetzA **`KANU 2.0` 加速折旧新规**（要求 2045 退气前提前收回管网资产），推动 2026 德国配气网费逆势上涨 **`+10%–12%`**！在欧盟总用气量较疫前永久萎缩 **`-16%`** 背景下，“用气越少→单位网费越高→更多工厂退气”的死亡螺旋初现；② **抢先接入 2026H1 官数与 2026 冬新危机**：Eurostat `ddn-20261104-2` 显示 **2026H1 欧盟工业气价环比反涨 `+1.8%` 至 `~0.06 €/kWh`**；叠加 **2026 年 3 月霍尔木兹海峡封锁与欧洲储气跌破 `30%`** 的新冲击，TTF 批发气价至 2026 年 11 月重返 **`€70–90/MWh`** 高位（全欧入冬储气仅 `72%` 远低于五年均值 `89%`），将沿长约滞后砸向 2026H2–2027 企业账单！第三，精准校准跨大西洋成本差与“大厂豁免、中厂硬扛”断层：对照 EIA 美国工业气价确认 **欧洲工厂气价实为美国的 `4.2–5.4 倍`**（荷兰 `5.1–5.4 倍`、德国 `4.8–5.0 倍`）；同时严明 **`Band I3`（中型隐形冠军 Mittelstand）vs `Band I5/I6`（巴斯夫等大型化工）** 口径红线——超级大厂纳入 EU ETS 并享石化原料免税，本表核心受创者恰是被卡在碳税与高气税夹缝里的欧洲中小制造脊梁！同步排清缺保/芬及塞/马无管网、事后退税开票界限及 `` 聚合提示。

### 证据与报道范围

缺保/芬 2025 详表，2026 全年三元拆解待 2027 秋，Band I3 不可外推至免税化工巨头 I5/I6。未独立复算，待外部核验。

Eurostat [`nrg_pc_203_c`](https://ec.europa.eu/eurostat/databrowser/view/nrg_pc_203_c/default/table)、[`nrg_pc_203`](https://ec.europa.eu/eurostat/databrowser/product/view/nrg_pc_203)、[`ddn-20261104-2` 2026H1](https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20261104-2)（11-04）& [`2-17072026-ap` ](https://ec.europa.eu/eurostat/web/products-euro-indicators/w/2-17072026-ap)；Bundesregierung [Abschaffung Gasspeicherumlage](https://www.bundesregierung.de/breg-de/aktuelles/abschaffung-gasspeicherumlage-2375074)；BNetzA [`KANU 2.0`](http://www.bundesnetzagentur.de/SharedDocs/Pressemitteilungen/DE/2024/20240925_KANU.html)；Rijksoverheid [Fiscale Sleuteltabel 2026](https://www.rijksoverheid.nl/site/binaries/site-content/collections/documents/2025/09/16/fiscale-sleuteltabel-2026/Fiscale-sleuteltabel-2026.pdf)；ACER [2026 Winter Gas](https://www.acer.europa.eu/sites/default/files/documents/Publications/2026-ACER-Gas-Key-Developments-winter.pdf) & [Gas Decarbonisation 2026](https://www.acer.europa.eu/sites/default/files/documents/Publications/ACER-2026-Gas-Decarbonisation.pdf)；IEA [Gas Market Report Q3-2026](https://www.iea.org/reports/gas-market-report-q3-2026/executive-summary)。

---

<a id="r484"></a>

## 484 · Eurostat `nrg_pc_205_c`（2025 全 27 国）显示欧盟中型工厂电价较 2019 涨逾五成、跨国相差 3.5 倍且匈牙利民低工高，2026H1 最新洗牌与“大厂免税、中厂硬扛”真相如何？

Gemini 报告，全量复算 Eurostat 2026 年 10 月 16 日更新的工业电价组件库（`nrg_pc_205_c` 2025 全 27 国），并抢先对接 **2026-11-04 发布的 `2026H1` 半年度公报（`ddn-20261104-1`, `nrg_pc_205`）**、欧委会《清洁工业国家援助框架 CISAF》、德国联邦政府/BDI、匈牙利 MEKH 高压费率、保加利亚 NSI 及 **美国 EIA 2026-12-22 电力月报** 发现：第一，**抢先用 2026H1 官数刷新全欧格局并修正四大偏差**：① **德国跌出前三、匈牙利反超德国**——2026H1 德国凭 `65 亿欧` KTF 输电网直补，中型厂（`Band IC`）实付价降 `-10.4%` 至 **`0.2058 € (p)`**，匈牙利（`0.2183 €`）反超德国，前三变为爱尔兰（`~0.27 €`）、塞浦路斯与意大利（`~0.23 €`）；而**瑞典与芬兰逆势双双跳涨 `+18.8%`/`+18.7%`**（收窄德芬倍差至 `2.3 倍`）；② 波兰（`0.0710 €`, 网+税 `57.5%` 全欧第一）非 VAT 税甚至高于意大利（`0.0624 €`）；③ **德国 `38 亿欧` CISAF 工业电价上限（2026-05-07 生效）采取次年事后清算（2027 兑付），在 2026H1 账单降幅为零**，且仅补贴碳泄漏大厂 `50%` 电量！第二，**撕开“匈牙利大厂免伤”与欧洲内部“大厂免税、中厂硬扛”双层撕裂**：① **打破匈牙利电动车/电池厂恐慌错觉**：匈牙利确靠中低压过网费（`0.0645 €` 全欧第三）与罗宾汉税把全欧最低民电（`0.1139 €`）转嫁给企业，但宝马、宁德时代、比亚迪等超级工厂直连 **`132 kV` 高压网（NF 档仅 `5.37 HUF/kWh ≈ 0.014 €`，不到 Band IC 过网费的 1/4！）**，真正被交叉补贴压垮的是围绕链主配套的**匈牙利本土中小模具/注塑供应商**！② **保加利亚 `-0.0085 €` 负税真相**：系国有核电超额收益注入 `SESF` 基金直接冲抵企业电费发票（2026H1 退补已令保工电反弹 `+14.2%`）；③ **欧洲真正最残酷的是“大厂 vs 中厂”内部鸿沟**：德国 `Band IF` 高耗能巨头实付 `0.1440 €`（享尽 `§19 StromNEV` 与退税模型值仅 `0.1073 €`，比中厂 `0.2298 €` 低 **`37.3%`**！），而德国企业绿电 PPA 签约 2025 腰斩（`51 → 27 笔`），数十万中小制造厂在市场波动前近乎裸奔；④ **绿电反例**：瑞典国家电网暂停新大型负荷并网审批至 **2027 年 6 月 30 日**，坐拥 `0.03 €` 廉价水电的 `Northvolt` 仍于 2025-03 破产，证伪“唯电价决定论”。第三，精准校准中美欧同口径（剔除中国 `13%` 可抵扣增值税）与 **法国 2026 后 ARENH 断层**：美国工业均价 `0.074–0.083 €/kWh`（EIA 2026-10 涨至 `9.16 美分`），中国主流除税工业价 `0.060–0.082 €`，德意中厂仍为美中的 **`2.5–3.2 倍`**（爱尔兰 `3.3–3.8 倍`；EPIC 审计证 DG ENER 对德拉吉建议落实率仅 `2.7%`）；法国 2026-01-01 废除 ARENH 切换 `VNU` 核电返还机制，因预估均价 `65.90 €` 未触及 `78 €` 起征线，**2026 年法国企业 VNU 核电返还预计为零**！同步警示 2026-10 末 TTF 气价破 `100 €/MWh`、意大利 Q4 参考电价单季跳涨 `37.3%` 的反弹风险及 `` 排雷。

### 证据与报道范围

2026H1 无三元拆解且德/马为暂定值 `(p)`，2026 秋气价破百滞后传导至 2026H2，存在汇率与企业个体 PPA 差异。未独立复算，待外部核验。

Eurostat [`nrg_pc_205_c`](https://ec.europa.eu/eurostat/databrowser/product/page/nrg_pc_205_c)（10-16）、[`nrg_pc_205`](https://ec.europa.eu/eurostat/databrowser/view/nrg_pc_205/default/table)（10-19）、[`ddn-20261104-1` 2026H1](https://ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20261104-1)（11-04）& [`nrg_pc_204_sims`](https://ec.europa.eu/eurostat/cache/metadata/en/nrg_pc_204_sims.htm)；DG COMP [CISAF](https://competition-policy.ec.europa.eu/about/contribution-clean-just-and-competitive-transition/clean-industrial-deal-state-aid-framework-cisaf_en)；EC [Draghi Report Part B](https://commission.europa.eu/document/download/ec1409c1-d4b4-4882-8bdd-3519f86bbb92_en?filename=The%20future%20of%20European%20competitiveness_%20In-depth%20analysis%20and%20recommendations_0.pdf)；Bundesregierung [Energy Prices Relief 2026](https://www.bundesregierung.de/breg-en/federal-government/reduction-in-energy-prices-2358994)（02-17）& BDI [2026 Relief](https://bdi.eu/en/articles/energy-transport-and-environment/support-for-energy-intensive-industries-relief-starting-at-the-beginning-of-2026)；NSI Bulgaria [Methodology](https://www.nsi.bg/en/statistical-data/80/292)；U.S. EIA [Electricity Monthly Oct 2026](https://www.eia.gov/electricity/monthly/update/end-use.php)（12-22）。
