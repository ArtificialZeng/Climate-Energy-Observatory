# One year versus two decades of extreme heat

<!-- study-navigation -->
[English](README.md) · [简体中文](README.zh-CN.md) · [Climate and energy](../../README.md)

**No qualifying station passed both tests. Of 705 candidates, 121 met the completeness criteria. None had at least 20 days with a minimum of 25°C in one recent year and more than the entire historical baseline.**

The comparison covers 1981–2000 versus 2006–2025. The other 584 stations cannot be classified. This negative result is specific to the sampled stations and the chosen threshold.

[Data](sites.csv) · [SHA256SUMS](SHA256SUMS)

[Protocol](protocol.md) · [Yearly observations](annual.csv)

## Seven consecutive days above the threshold

Among 92 eligible stations with no baseline seven-day run of daily minimum temperature at or above 25°C, seven had such a run in at least one recent year. None reached five years. Pairing calendar days across periods gives 6 of 86. Matching the source flag as well gives 1 of 37. The sample changes with the rule. Runs use a 365-day calendar omitting February 29 and do not cross January 1. For a source rebuild, run sequence.py --scan against the matching station files in raw/.

[streaks.csv](streaks.csv) · `python3 sequence.py`

## Check the result

Run from this folder with Python 3.10 or later and assertions enabled.

~~~sh
python3 verify.py
~~~


---

# Could one year have more hot days than two decades?

**The primary comparison returned zero cases.** Among 121 qualifying stations, none had a valid year in 2006–2025 with at least 20 days whose daily minimum reached 25°C and more such days than in all valid years of 1981–2000 combined. Of 705 candidates, 584 fell short of the completeness rules. A single network cannot rule out cases elsewhere. We kept the initial test and the negative result.

For the annualized frequency of days with a minimum of at least 25°C, 68 stations rose, three fell and 50 were unchanged. The median change was +0.073 days per year, versus an arithmetic mean of +9.315. Extreme values strongly affect the mean. Sixty-one of the 121 stations have the US prefix. Equal station weights here cannot represent the global population, cities, land area or country averages.

## One notable sensitivity with a serious limitation

At the alternative threshold of **28°C**, one station passed the one-year comparison. The Majuro daily record (RMW00040710) has zero such days in the earlier 7,300 non-leap-day records, then 58 in 2024. Both periods have complete daily coverage under the stated calendar. The parallel NOAA hourly files for WMO 91376 give different station identifiers and coordinates in sampled years on either side of the comparison. The primary daily source flag also changed. First-record metadata can reflect catalog revisions as well as moves. We did not establish whether the site moved or whether these time series are homogeneous. This is a descriptive lead at an alternative threshold. It cannot establish a climate trend at an unchanged observing site. The 30°C comparison returned zero cases.

## Reproduce

Run **python3 verify.py** in the extracted folder with Python 3.10 or later. No external modules are required. This offline path uses the complete annual tabulations, including rejected station-years. The original run also checked a separate implementation against all 705 daily archives. The two implementations agreed on primary station membership, counts of qualifying years, hot-day totals, recent maximum counts and annualized differences to displayed precision.

* protocol.md records the exploratory choices made before counting the panel. The station universe consists of GHCN-Daily IDs carrying the GSN flag in columns 73–75 of [station metadata](https://noaa-ghcn-pds.s3.amazonaws.com/ghcnd-stations.txt) with [inventory](https://noaa-ghcn-pds.s3.amazonaws.com/ghcnd-inventory.txt) TMIN start ≤ 1981 and end ≥ 2025. Frame selection by date endpoints alone offers no guarantee of complete records.
* frame.csv identifies all candidates. manifest.csv records the SHA-256 digest and byte count of each original station CSV. annual.csv contains 705 × 40 × 3 records. The pair column is 0 for unpaired observation days, 1 for days observed on the same month and day 25 years apart, and 2 for pairs with matching nonempty source flags as well. Reapply completeness separately to each panel. Removing days or stations can change the composition of the sample. The 43-station same-source panel had 17 increases, one decrease and 25 ties. Source consistency alone cannot ensure homogeneity.
* The daily element TMIN is recorded in tenths of °C. Drop February 29, missing values, nonblank quality flags and conflicting dates. There were no conflicting dates among retained observations. A valid year needs 350 days and at least 27 in each month. Each period needs 18 valid years. Annualize the count by multiplying the valid-day fraction by 365, then average across valid years in each period. Counts for the one-year comparison remain unscaled. sites.csv lists all 121 included stations. results.json retains all sensitivities. National-code weighting gives each two-character GHCN prefix equal weight. This coarse sensitivity is not geographic weighting by area.
* Daily minima can occur in daylight. Station histories, instruments, observation times, reporting networks, missingness and urbanization are potential confounders. No trend attribution or forecast is intended.
* **Optional source verification** in a clean extraction uses python3 verify.py --fetch. This requires curl and roughly 3.2 GB of downloads from mutable NOAA archives. A changed checksum stops verification. The included frozen tabulations remain available without network access. Full-archive annual tabulation is implemented in aggregate.py, with a separate Gemini-assisted implementation in independent.py exercised by parallel_check.py. hours.py checks the first record of each of eleven NOAA hourly files. The corresponding URLs are in hourly_metadata.csv.

Data from Menne et al. (2012), [GHCN-Daily, Version 3](https://doi.org/10.7289/V5D21VHZ), NOAA National Climatic Data Center, accessed 2026-12-21 UTC. [NOAA documentation](https://www.ncei.noaa.gov/products/land-based-station/global-historical-climatology-network-daily), [GHCN-Daily readme](https://noaa-ghcn-pds.s3.amazonaws.com/readme.txt), [NOAA Integrated Surface Database](https://registry.opendata.aws/noaa-isd/). Analysis and aggregation are our own.

## What if every missing day favored the opposite result?

Across the original 121 qualifying stations, **63** had more days with a daily minimum of at least 25°C in 2006–2025 than in 1981–2000 even if every missing earlier day met the threshold and every missing recent day fell below it. Two stations show a decrease even under the reverse assumption. Twelve have a complete tie and 44 remain unresolved.

Each period has 7,300 possible days after dropping 29 February. We use all available days, including years that miss the annual completeness cutoff. Requiring paired calendar dates 25 years apart reduces the guaranteed increases to 59. Also requiring a common nonempty source code reduces the count to 15, as excluded days become unknown. The three rows of rules use codes 0, 1 and 2, respectively. The test addresses missing days only. Station moves, measurement changes and uneven geographic coverage remain relevant.

[CSV](missing_days.csv) · [`python3 missing_days.py`](missing_days.py)
