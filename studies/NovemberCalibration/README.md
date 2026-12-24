# Would another calibration period put November 2026 below 2 °C?

[中文](README.zh-CN.md) · [All 57 windows](reported-windows.csv) · [Reported log](reported-output.txt) · [Climate index](../../README.md)

The [Copernicus bulletin](https://climate.copernicus.eu/surface-air-temperature-november-2026) put November 2026 at **2.05 °C** above its estimated 1850–1900 November average. The [WMO discussion](https://wmo.int/media/news/temperature-records-smashed-november) explains why estimates can differ. We asked a narrower question. For each modern product, could changing only the 30 years used to align it with one historical series reverse the threshold decision?

**The proposed reversal failed in the supplied analysis.** Gemini reports that both products stayed above 2 °C in all 57 overlapping windows under the specified HadCRUT5 adjustment. Numerical reproduction is pending because the exported script differs from the reported digest.

| Product | Lowest estimate | Highest estimate | Lowest bound after input rounding |
|---|---:|---:|---:|
| ERA5 | 2.101 °C in 1996–2025 | 2.178 °C in 1940–1969 | 2.1004 °C |
| GISTEMP | 2.039 °C in 1959–1988 | 2.056 °C in 1944–1973 | 2.0293 °C |

These are alternative single-month estimates. They cannot determine long-term warming or compliance with the Paris Agreement. The analysis holds the historical record fixed, so it leaves differences between historical reconstructions unresolved.

## The test

Use November values only. For each modern series P and each 30-year period W starting from 1940 to 1996 inclusive, compute

`P(2026) − mean(P, W) + mean(HadCRUT5, W) − mean(HadCRUT5, 1850–1900)`.

The same historical adjustment applies to both products. The [official monthly offset](https://climate.copernicus.eu/climate-bulletin-about-data-and-analysis) is never added to this estimate. ERA5 and GISTEMP also differ in how they represent surface temperature over oceans.

Allow each reported input to move independently by 0.00005 °C for ERA5 and HadCRUT5 and 0.005 °C for GISTEMP. A reversal requires one window with a lower bound above 2 °C and another with an upper bound at or below 2 °C for the **same** product. The closest case was GISTEMP in 1959–1988. The bounds cover decimal rounding alone. The windows share observations and their counts have no probability interpretation.

## Where the inputs come from

- [C3S/ECMWF, ERA5](https://doi.org/10.24381/cds.f17050d7), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Extract November values of `anom_1991_2020` from the bulletin CSV.
- The [pinned mirror importer](https://github.com/datasets/global-temp/blob/784072905a12e2185617d6a7dc37038239654a0d/scripts/process.py) maps `GCAG` to [Met Office HadCRUT5 analysis](https://www.metoffice.gov.uk/hadobs/hadcrut5/) in this revision. It also imports [NASA GISTEMP v4](https://data.giss.nasa.gov/gistemp/). We use a fixed mirror of those two series. HadCRUT5 for 2026 is unused.

## Check the result

Run with Python 3.8 or later from this folder. The [extractor](prepare.py) stops on a source or input digest mismatch. If a source changes, retain that revision separately.

```sh
curl -fLsS 'https://climate.copernicus.eu/sites/default/files/2026-12/C3S_Bulletin_temp_202611_Fig1_timeseries_anomalies_ref1991-2020_global_November_DATA.csv' -o C3S.csv
curl -fLsS 'https://raw.githubusercontent.com/datasets/global-temp/784072905a12e2185617d6a7dc37038239654a0d/data/monthly.csv' -o monthly.csv
python3 prepare.py C3S.csv monthly.csv > tb01_input.txt &&
python3 tb01_verify.py tb01_input.txt
```

The input reconstructed from both archived CSV files matched the reported SHA-256. The [exported script](tb01_verify.py) parses, but its SHA-256 differs from the one Gemini reported. The cause is unknown. We retained the exported source and transcribed the [window table](reported-windows.csv) from the log without rerunning the science. One log row (1976–2005) places each pair of interval endpoints in brackets, although the script prints separate fields throughout. The CSV splits those pairs into columns and trims whitespace. The log is a report extract. The original program output remains unauthenticated.

```text
Input       3087 bytes  993be43decfce67b47943a6338490194406bf8e11f2ae1a051d9ce4d3a4dae2a
Reported   10930 bytes  49b5d3042e9e0958b406288ce4b1fbb380e488b513ffa17b801251d63cc5ca64
Exported   10881 bytes  419996009a76c3abc8c5f0176b8741a8e7ba910e91b7c1251599c4f8e5f42416
```

An independent check should use primary, unrounded releases first. Replacing HadCRUT5 with Berkeley Earth would then test a separate source of uncertainty.
