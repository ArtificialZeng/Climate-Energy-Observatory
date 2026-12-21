# Two ways to read a methane alert

[English](README.md) · [简体中文](README.zh-CN.md) · [Interactive report](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/MethaneSignals/MethaneSignals.html) · [All counts](cells.csv) · [Climate and energy](../../README.md) · [Checksums](SHA256SUMS)

Of 2,000 oil and gas sources across 40 countries, 381 had a recorded government or operator reply. **The gap between groups was 38.6 percentage points for “Potentially ceased” and just 1.8 points for a recorded detection frequency of zero.** The two fields answer different questions. Neither establishes a repair or measures the effect of replying.

| Source measure | Reply recorded | No reply recorded | Difference in percentage points |
|---|---:|---:|---:|
| Potentially ceased | 218/381 (57.2%) | 302/1,619 (18.7%) | +38.6 |
| In review | 38/381 (10.0%) | 542/1,619 (33.5%) | −23.5 |
| Zero detected frequency, all sources | 203/381 (53.3%) | 834/1,619 (51.5%) | +1.8 |
| Zero detected frequency, known frequencies only | 203/332 (61.1%) | 834/1,301 (64.1%) | −3.0 |

We calculate gaps before rounding. The first zero-frequency calculation measures the share explicitly coded zero. It leaves unknowns in the denominator. Removing the 367 unknowns changes the direction. [Full breakdown](rates.csv)

## What the records measure

We joined 32,685 plume records to 4,445 unique sources in the [UNEP IMEO MARS public download](https://methanedata.unep.org/download-dataset). Among 2,397 sources with a notification, 397 were outside feedback tracking. Each remaining source counts once. “No” means no recorded feedback where tracking applies. It cannot establish inaction.

The final pages of `definitions_detected_plumes_sources.pdf` in the [official archive](https://unepazeconomyadlsstorage.blob.core.windows.net/public/unep_methanedata_detected_plumes_csv.zip) distinguish validated plume-free hyperspectral observations from observations pending validation over six months. The [frequency indicator](https://methanedata.unep.org/dict-mars-plumes) uses detections relative to high-quality observations. Different inputs or criteria can yield different classifications. No inference about administrative delays, fault or intent follows. [MARS describes confirmed mitigation separately](https://wedocs.unep.org/server/api/core/bitstreams/3f416788-e9e0-45a2-9ca1-5afe10d8960e/content).

## A comparison that shrinks

Of 1,037 sources with zero frequency, 393 were marked potentially ceased, 395 in review, 135 ongoing and 114 undetermined. Compare only the first two labels and the share marked potentially ceased is 155/172 versus 238/616. Conditioning on both labels and frequency selects a different population.

| Keep both reply groups within each stratum | Sources | Strata | Countries | Gap in points |
|---|---:|---:|---:|---:|
| No split | 788 | 1 | 30 | +51.5 |
| Country | 566 | 14 | 14 | +40.3 |
| Country and quarter of first flagged observation | 233 | 32 | 11 | +26.3 |
| Same, at least three per group | 53 | 3 | 2 | +5.3 |
| Same, at least five per group | 36 | 2 | 2 | −2.1 |
| Same, at least ten per group | 0 | 0 | 0 | No estimate |

[All 72 estimable comparisons](matched.csv) apply the same stratum weight a × b / (a + b) to both shares, where a and b are group sizes. Changing the cutoff changes the population. At five per group the two strata have opposite signs. For the country-only comparison dropping each country in turn gives +33.4 to +44.0 points. These are sensitivity checks. They do not estimate a causal effect.

## The time check

We took the earliest acquisition with a notification flag as day zero. The public file lacks dates for the reply and review, and observation dates do not establish dispatch dates. We restricted follow-up to sources with 365 calendar days by 31 October 2026, leaving a 51-day buffer to download. See the [publication timing FAQ](https://methanedata.unep.org/frequently-asked-questions). This cannot guarantee complete reporting.

In this cohort, even in the **180 days before day zero**, 68/207 sources with a reply on file at download had a plume versus 181/815 without a recorded reply. For days 181–365 the counts were 69/207 and 220/815. We count at least one detection in each window, using all satellites. Neither elapsed days nor absence of a recorded plume establishes equal observation opportunities. [Grouped window counts](window_groups.csv)

## Reproduce

Save the folder, open the HTML locally and run Python 3.10 or later with assertions on. The standard library suffices. The first three commands check the grouped data. The fourth rebuilds the offline report.

~~~sh
python3 audit.py
python3 sql_check.py
python3 windows.py
python3 publish.py
~~~

[Grouped data](groups.csv) use stable group codes without names, coordinates or source IDs. Each row carries its source count. The seven-month flag selects last detections before 21 May 2026. The earlier-cohort flag in the code selects first flagged observations before 2026. Neither implies continuous monitoring. A separate SQLite implementation checks the joins when given the archive and checks the tabulation and weighted gaps offline.

For full verification, save the official ZIP as `source.zip` outside this folder. The upstream URL changes over time. Scripts require SHA-256 `79df38b1481c02ba03f438fd6974ce09a3df4a3b2598747a2f49a29f76b9883a`. A changed download cannot verify this snapshot.

~~~sh
python3 audit.py --archive ../source.zip
python3 sql_check.py ../source.zip
python3 windows.py ../source.zip
~~~

Adapted from the UN Environment Programme, International Methane Emissions Observatory, Methane Alert and Response System, retrieved 21 December 2026 UTC. Grouped, compared and translated independently. This study is shared under [CC BY-NC-SA 4.0](LICENSE-CC-BY-NC-SA.txt). No endorsement implied.
