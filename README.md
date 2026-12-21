# Climate and energy

[English](README.md) · [简体中文](README.zh-CN.md) · [AI4Science](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/README.md)

## Where do global trends change with the comparison?

Compare revised electricity data, repeated satellite detections and two temperature and ice tests. The collection includes the heat hypothesis that failed its primary test.

![Climate and energy](overview.svg)

## Explore the results

| Study | Finding | Evidence |
| --- | --- | --- |
| [Two ways to read a methane alert](studies/MethaneSignals/README.md) | The gap by recorded reply was 38.6 percentage points for “Potentially ceased” and 1.8 for a recorded frequency of zero. Neither measures the effect of a reply. | [Counts](studies/MethaneSignals/cells.csv) · [Offline report](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/MethaneSignals/MethaneSignals.html) |
| [Wind, solar and the 100% line](studies/PowerShift/README.md) | The estimate of how much 2025 global electricity demand growth was covered by wind and solar growth moved from 98.99% to 100.29% across releases. | [Data](studies/PowerShift/bridge.csv) · [Offline report](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/PowerShift/PowerShift.html) |
| [When satellite detections recur](studies/MethaneReturn/README.md) | Of 50 sources in the high-frequency 2025 group, 40 were observed again in the 2026 follow-up. With a Sentinel-2 baseline and other instruments at follow-up the count was 29 of 36. | [Data](studies/MethaneReturn/standardization.csv) · [Offline report](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/MethaneReturn/MethaneReturn.html) |
| [Four low sea-ice years depend on the end month](studies/IceWindows/README.md) | With November as the end month, the four latest 12-month periods ranked lowest for both combined sea-ice extent and area. None of the other ten tested end months gave that result. | [Data](studies/IceWindows/monthly_ranks.csv) |
| [One year versus two decades of extreme heat](studies/HeatCheck/README.md) | No qualifying station passed both tests. Of 705 candidates, 121 met the completeness criteria. None had at least 20 days with a minimum of 25°C in one recent year and more than the entire historical baseline. | [Data](studies/HeatCheck/sites.csv) |

## What to keep in mind

* **PowerShift**　The revised annual surplus is 2.464 TWh. Adjust for the extra day in 2024 and the comparison flips. Monthly emissions intensity fell year over year for 40 months through October 2026, yet emissions rose in 7 of the last 10 months.
* **MethaneReturn**　Among all previously flagged sources the rate fell from 184/523 to 280/975 across annual comparisons. Observation opportunities and reporting change. Repeated detections cannot establish uninterrupted emissions.
* **IceWindows**　There were 47 complete extent windows and 46 area windows for November. A sensor transition and the choice of dates matter. The data do not establish a calendar-year or ice-volume record.
* **HeatCheck**　The comparison covers 1981–2000 versus 2006–2025. The other 584 stations cannot be classified. This negative result is specific to the sampled stations and the chosen threshold.

## Additional checks

* [Energy sources and geographic coverage](studies/PowerShift/README.md) · [CSV](studies/PowerShift/panel.csv)
* [What could a fixed list of 50 sources cover?](studies/MethaneReturn/README.md) · [CSV](studies/MethaneReturn/budget_inputs.csv)
* [Seven consecutive days above the threshold](studies/HeatCheck/README.md) · [CSV](studies/HeatCheck/streaks.csv)

* [Does one month drive the result?](studies/IceWindows/README.md)　With the November boundary fixed, both sea-ice comparisons survived **all 12** single-month omissions.

* [What happened to total emissions?](studies/PowerShift/README.md)　Global power emissions rose in **27 of 40 months** with lower emissions intensity year over year.

* [Does a three-year improvement hold every year?](studies/PowerShift/README.md)　Only comparing endpoints gives 22 of 51. Requiring all three annual steps gives zero through October 2026.

* [What if every missing day favored the opposite result?](studies/HeatCheck/README.md) · [CSV](studies/HeatCheck/missing_days.csv)

## Reproduce offline

Download the [complete repository](https://github.com/ArtificialZeng/Climate-Energy-Observatory/archive/refs/heads/main.zip) and open the HTML files locally. The following commands run from the repository root with Python 3.10 or later. Each study lists its source versions, optional retrieval steps and checksums.

~~~sh
(cd studies/MethaneSignals && python3 audit.py && python3 sql_check.py && python3 windows.py)
(cd studies/PowerShift && python3 check.py && python3 revisions.py && python3 calendar_check.py && python3 windows.py && python3 total_change.py && python3 endpoints.py)
(cd studies/MethaneReturn && python3 recount.py && python3 standardize.py && python3 thresholds.py)
(cd studies/IceWindows && python3 check.py && python3 omit_month.py)
(cd studies/HeatCheck && python3 verify.py && python3 missing_days.py)
~~~

Independent analysis of public data, collected by 21 December 2026 UTC. Source credits and data terms appear in the individual studies. The original providers have not endorsed these interpretations.

The [methane aggregates](studies/MethaneReturn/REPRODUCE.md) are adapted from UNEP IMEO under CC BY-NC-SA. Ember electricity data are adapted under CC BY 4.0.
