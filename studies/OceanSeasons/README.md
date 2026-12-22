# Ocean Seasons

[中文](README.zh-CN.md) · [Open the offline map](OceanSeasons.html) · [Peak dates and areas](display.csv) · [All 21 cutoffs](sweep.csv)

**Which tropical waters stayed unusually warm for a full year?** Compared with the usual temperature for each month, more area qualified in 2023–24. Requiring even the coolest month to clear the local warm-season average shifted the larger area to 2015–16. The direction switched at all 21 tested margins from 0 to 1°C in 0.05°C steps. These checks reuse the same observations.

## Peak qualifying areas

For every cell, both datasets must exceed their own 1982–2011 reference by strictly more than the margin each month. Each event gets a fresh search for its largest simultaneous area. Areas below are in km², rounded to whole units.

| Local reference | Margin | Run | 2015–16 | 2023–24 |
|---|---:|---:|---:|---:|
| Same month | 0.5°C | 12 months | 18,369,634 | 28,383,887 |
| Warmest normal month | 0°C | 12 months | 7,283,173 | 7,226,522 |
| Warmest normal month | 0.1°C | 12 months | 6,186,208 | 5,156,971 |
| Warmest normal month | 0.5°C | 12 months | 3,249,655 | 407,336 |
| Warmest normal month | 0°C | 18 months | 2,184,268 | 2,787,753 |

With the half-degree margin, the same-month peaks ran from May 2015 to April 2016 and June 2023 to May 2024. Against the warmest normal month, they ran from April 2015 to March 2016 and August 2023 to July 2024. The latter two footprints shared only nine cells, 111,138 km².

**Why the 7.98 ratio needs context.** At the warmest-month peaks with a half-degree margin, agreed area divided by the area flagged by either product fell from 75.6% to 22.8%. Allow each dataset to peak independently and the two ratios are 3.15 for JMA and 2.96 for NOAA. In the later event, all 33 cells passing the joint test had a normal seasonal range of at most 1°C in both datasets. In the earlier event such cells covered 20% of the qualifying area. See [agreement](agreement.csv) and [seasonality](seasonality.csv).

## Scope and limitations

* Calculate the mean of the 30 Januaries, the 30 Februaries and so on in each product and cell. The warmest normal is the highest of those 12 averages. Replacing it with the actual maximum of all 360 monthly observations leaves zero qualifying annual cells in both periods at the zero margin.
* The 30°S–30°N grid retains 15,456 full one-degree cells from January 1982 through October 2026. Each must have complete JMA coverage and all 16 quarter-degree NOAA subcells, averaged equally within the cell. The spherical area uses latitude boundaries and radius 6,371.0088 km. The retained cells cover 182,804,832 km². This is an area of complete grid boxes. The map background uses an OISST mask for orientation.
* Two-year periods and the half-degree comparison were exploratory choices. The [initial plan](plan.md) covers the warmest-month test, 0.1°C sensitivity and historical maximum. Each period contains 13 overlapping 12-month windows. At +0.5°C against the warmest normal, matching end months gives seven earlier wins, five later wins and one tie. Allowing two misses reduces the peak ratio to 2.32. The [1991–2020 control](controls.csv) overlaps the earlier event and is retrospective.
* The products can share input observations. A monthly mean cannot establish daily conditions. No inference about permanence, global temperature rankings, ecological damage, forecast skill, or cause follows. Grid and storage error checks do not quantify all uncertainty.

## Reproduce locally

Use a fresh extraction, Python 3.10+, NumPy and SciPy. No network access is needed for these commands. The first check uses the supplied SHA-256 manifest. Generated CSVs use whole km² or include extra digits for arithmetic checks.

```sh
shasum -a 256 -c SHA256SUMS
python3 summarize.py
python3 recurrence.py
python3 contrast.py
python3 sweep.py
python3 verify.py
python3 checksweep.py
python3 render.py
python3 checkview.py
```

[departures.npz](departures.npz) contains 178 monthly differences from January 2012, one array per product. [cycles.npz](cycles.npz) gives the smaller of the two same-month departures and both normal seasonal ranges. One integer unit equals 1/48,000°C to preserve arithmetic on rounded input data. The original file resolutions are 0.1°C and 0.01°C. Cell centres are at latitude y − 29.5 and east longitude x + 0.5. Cast coordinates to signed or floating point first.

[Windows](windows.csv) and [timeline](timeline.csv) include every start after the baseline for the stated lengths. [Cells](cells.csv) lists the 7,451 positive cell-window records in the 26 event windows against the warmest normal. [Peaks](peaks.csv), [matched months](aligned.csv), [overlap](overlap.csv), [relaxed rules](relaxed.csv) and [longest runs](runs.csv) provide additional checks. An empty date means zero qualifying cells. The map verifier compares all 16 views with direct month counts. A second implementation checks 226 peaks and 626 rolling totals.

## Original sources and optional full rebuild

[Japan Meteorological Agency COBE-SST2](https://www.data.jma.go.jp/goos/data/rrtdb/jma-pro/cobe2_sst_glb_M.html) provides monthly fields. [Huang et al. (2020), NOAA OISST v2.1](https://doi.org/10.25921/RE9P-PT57) is the daily input to the [NERACOOS and GMRI monthly aggregation](https://source.coop/ocean-icechunks/noaa-oisst). Icechunk snapshot `3F2QC3QCSFH8YBXVS01G` pins the monthly data. The analysis and display are derived work.

The following optional steps need network access, substantial storage, requests, h5py, Icechunk 2.6.0 and Zarr 3.4.2. In a separate copy, run in order. The 19 source and grid comparisons are supplied in controls.csv. Rebuilding that table needs the source grids. Source servers may revise past values or remove snapshots. Check hashes before interpreting a rerun.

```sh
python3 getjma.py
python3 cobeprep.py
python3 getoi.py
python3 checkdays.py
python3 dailyextra.py
python3 original_checks.py
python3 pair.py
python3 rawverify.py
python3 export.py
python3 seasonal.py
python3 checks.py
```

Run the offline commands again after rebuilding the inputs, except the initial manifest check. [JMA hashes](originals/jma.csv), [OISST block hashes](originals/oi.csv) and seven daily manifests preserve the source inventory. The 214 [NOAA AVHRR daily fields](https://www.ncei.noaa.gov/products/optimum-interpolation-sst) cover January 1982, March 2016, February, April, May and July 2024, and October 2026. All 1,799,434 valid tropical quarter-degree cell-months matched the monthly archive within 0.005°C, and masks matched exactly. This direct daily check covers seven of the 538 months.
