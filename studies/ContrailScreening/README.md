# Which 115 flights would a warming forecast flag?

[简体中文](README.zh-CN.md) · [Climate studies](../../README.md) · [Reported output](reported-output.txt) · [Verification script](verify_ct02.py)

**The 115 highest warming forecasts accounted for 34.15% of a warming indicator across 1,148 control records.** Choosing the same number by forecast contrail length captured 29.55%. The advantage was 4.60 percentage points and survived the removal of any single record.

This is a screening test on an existing data set. The 34.15% measures how much of the indicator fell within the selected group. It says nothing about how much warming a change of route could prevent.

![Among 115 selections the warming forecast captured 34.15%, forecast length 29.55%, and random selection would average 10.02%.](coverage.svg)

## What would have overturned the finding?

Before analysis we fixed a budget of 115 records and two requirements. The warming forecast had to capture **at least 25%** of total `observed_warming` and **strictly beat each of three alternatives**. Both requirements had to hold in the complete sample and after removing any one record, with each list refilled to 115.

The lowest reported coverage was **33.78%**. The narrowest lead over predicted length was **4.10 points**. Different deletions produced those two extremes. These are sensitivity checks within this sample. They provide no confidence interval for another airline or season.

## How much does the budget matter?

Each cell gives the share of the total indicator in the selected rows. Only the 115-row test includes the deletion check.

| Records selected | Warming forecast W | Length forecast F | Proxy B | Distance D | Random expectation | Hindsight ceiling |
|---:|---:|---:|---:|---:|---:|---:|
| 23 | 10.94% | 9.20% | 2.24% | 0.79% | 2.00% | 14.74% |
| 57 | 20.10% | 18.87% | 6.07% | 3.52% | 4.97% | 27.90% |
| **115** | **34.15%** | **29.55%** | **16.15%** | **7.25%** | **10.02%** | **43.66%** |
| 230 | 50.86% | 48.19% | 27.89% | 23.24% | 20.03% | 64.97% |

All rankings run from largest to smallest. W and F are `forecast_warming_flown_plan` and `forecast_contrail_distance_flown_plan`. D is the distance inside the observation region, `distance_in_observation_region`. B multiplies D by W/F, retaining the implied warming weight. That ratio can still carry weather information. D uses information available in hindsight. The ceiling selects directly on the outcome.

## Why the comparison is conditional

[Sankar et al. (2026)](https://jecats.copernicus.org/articles/1/6/2026/) compare group averages in Figure 4. Here we compare rankings **within** the public control group. Each row has `treatment=False`. The paper lists 1,172 controls and the public file has 1,148. [The companion audit](../ContrailTrial/README.md) describes the difference.

The outcome combines observation and modelling. It can share assumptions with the forecast, so the ranking advantage may partly reflect shared weights. The file does not establish that the flown-plan scores were available when dispatchers made decisions. Several flights may also share routes or weather. A stronger test would seal rankings before departure, score them against an independent blinded outcome, and hold out entire routes or weather systems.

## How to check the result

Run the following command with Python 3.9 or later and the standard library.

```sh
python3 verify_ct02.py
```

[CT02.txt](CT02.txt) groups the rows by four indicators of top-115 membership in W, F, B, D order. Removing a selected row replaces its contribution with the outcome at rank 116. For an unselected row the numerator stays fixed. All lists lose the same value from the denominator. Within a group, each share and each pairwise difference has the form `(a + b × y) / (total − y)`. Its derivative has constant sign, so checking each group’s minimum and maximum covers all single-row extremes. [Section 3](reported-output.txt) reports the endpoints for the 13 groups.

To rebuild the input, download the supplemental CSV from [Tharun Sankar and Scott Geraedts, Zenodo 19473497](https://doi.org/10.5281/zenodo.19473497), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). In a scratch directory, name the file `trials.csv` and run [priority_input.py](priority_input.py). It derives membership groups, rank-116 outcomes and sums for disjoint rank ranges. The package excludes flight identifiers.

Gemini analysed the grouped input. For publication, we downloaded the source CSV again, rebuilt the exact input and checked the script digest. The numbers and [output transcript](reported-output.txt) come from that analysis. We did not independently rerun the estimates. [File checksums](SHA256SUMS)
