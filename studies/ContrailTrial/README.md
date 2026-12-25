# Can 41 more rows reconcile a contrail avoidance trial?

[简体中文](README.zh-CN.md) · [Climate studies](../../README.md) · [Reported output](reported-output.txt) · [Audit code](audit_ct01.py)

**Adding rows alone cannot reconcile the unadjusted figures if the reductions come directly from group totals.** The public file has 2,363 rows. The paper counts 2,404 flights. The decisive comparison lies in a subgroup with exactly 190 entries in both sources.

**All three aircraft-adjusted reductions agree at the precision of the paper**, including the headline 11.6%. The cause of the count difference remains open. Nothing here establishes that 41 flights were omitted or that the intervention failed.

## Where the comparison breaks

[Sankar et al. (2026)](https://jecats.copernicus.org/articles/1/6/2026/) define the contrail rate in Eq. 1 as total observed contrail kilometres divided by total flight kilometres in the observation region. We test an explicit interpretation of Table 1. Each unadjusted reduction equals one minus the treatment rate divided by a single control rate. The saved notebook also contains a different calculation, discussed below.

| Group | Public rows | Paper count | Direct unadjusted reduction | Table 1 unadjusted | Adjusted, public → Table 1 |
|---|---:|---:|---:|---:|---:|
| Control | 1,148 | 1,172 | — | — | — |
| Eligible for avoidance (L1) | 1,215 | 1,232 | 11.521% | 11.6% | 11.606% → 11.6% |
| Avoidance plan released (L2) | 190 | 190 | 36.246% | 36.4% | 29.486% → 29.5% |
| Plan followed (L3) | 112 | 112 | 64.481% | 64.5% | 61.998% → 62.0% |

L3 sits inside L2, which sits inside L1. Only control and L1 count toward the overall total. The adjusted comparison uses the pooled aircraft mix of control and the relevant treatment group for both sides.

1. Keep all public rows, group labels and distances fixed. To match the counts, add 24 controls and 17 L1 records outside L2. Allow any positive distance in the observation region and any nonnegative contrail length. This leaves L2 unchanged.
2. The public L2 rate is about 3.79109%. For a reduction that rounds to 36.4%, even allowing both rounding endpoints, the control rate must be at least **about 5.95615%**. The lower limit comes from dividing the L2 rate by `1 − 0.3635`.
3. Table 1 prints the control rate as 5.9%. At most **5.95000%** fits that rounding interval. No control rate satisfies both constraints. This argument already works without the kilometre totals in Table F1.

![Control rate intervals. The L2 requirement starts above the published control ceiling.](control.svg)

## How far does the test reach?

- **Twice the rounding allowance.** At ±0.10 percentage points, the displayed rate intervals can overlap. Including Table F1 at ±1 km still rules out an append-only explanation. Adding controls increases their total distance while their observed contrail length can barely increase. The resulting ceiling is about 5.94643%, below the L2 requirement of about 5.95147%.
- **Paper alone.** Without the public rows, the printed unadjusted figures and distances can coexist. Section 6 of the output gives a synthetic example. Section 4 checks necessary control-rate intervals. An overlap alone supplies no complete data set.
- **Estimator choice.** In the [supplemental notebook](https://zenodo.org/records/19473497), the unadjusted routine averages treatment-to-control ratios over 1,000 bootstrap samples, then subtracts that mean from one. Its saved L2 output is 0.357. A bootstrap mean can differ from a ratio calculated once from all rows. We do not know which procedure produced each published unadjusted entry. The impossibility result applies only to the direct calculation.
- **External check.** The trial team could settle the comparison by sharing the version and inclusion rules behind each table, unrounded distance totals by group, and the estimator used for each column. A valid completion satisfying all the stated constraints would refute this result. We did not reassess significance, warming, fuel use or causal effects.

## Reproduce the comparison

Use Python 3.9 or later with the standard library from this directory.

```sh
python3 audit_ct01.py
```

[CT01.txt](CT01.txt) contains 16 disjoint group-by-aircraft cells. To rebuild it, download the supplemental CSV from [Tharun Sankar and Scott Geraedts, Zenodo version 19473497](https://doi.org/10.5281/zenodo.19473497) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). In a scratch directory, name it `trials.csv` and run [group_rows.py](group_rows.py). It keeps every row and sums distances as decimals. Flight identifiers are absent from this package. The two higher levels are reconstructed from disjoint cells.

Gemini worked from the aggregate input. For publication, we downloaded the CSV and notebook again and verified their bytes, reconstructed the input, and checked the delivered code against its digest. The [output](reported-output.txt) is the research agent’s transcript with formatting normalized. We did not independently rerun the analysis. The extra sensitivity calculations in section 7 are exploratory. [File checksums](SHA256SUMS) · [Journal PDF, Tables 1 and F1](https://jecats.copernicus.org/articles/1/6/2026/jecats-1-6-2026.pdf)
