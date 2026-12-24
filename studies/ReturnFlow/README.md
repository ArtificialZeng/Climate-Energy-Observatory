# How much Florida Current warming did the upper return flow offset?

[English](README.md) · [简体中文](README.zh-CN.md) · [Index / 索引](../../README.md) · [Inputs / 输入](extract.py) · [Python](analysis.py) · [Reported output / 日志](reported-output.txt) · [SHA-256](SHA256SUMS)

**About a quarter in this monthly reconstruction.** The reported offset was 26.38% over the full record and 23.48–28.99% when each of the 20 years was omitted in turn. Every estimate fell below the prespecified 50% threshold.

| Temperature contribution at fixed velocity | Sv °C | Heat equivalent in PW |
|---|---:|---:|
| Florida Straits, full depth | +17.1428 | +0.07014 |
| Rest of the section, non-Ekman upper 1,100 m | −4.5226 | −0.01851 |

[Petit et al.](https://essd.copernicus.org/preprints/essd-2026-922/) discuss how warming on opposite sides of the Atlantic circulation could affect heat transport. Here the denominator is the Florida Straits temperature contribution alone. The result cannot be read as a change in the strength of the overturning circulation.

## Comparison

Split December 2004 through November 2024 at December 2014. For each calendar month multiply the mean of the two decades’ velocities by the change in their mean Conservative Temperature. Integrate over wet area, then average the months. With northward positive, divide the negative of the upper-ocean term by the strait term. For each deletion remove both the velocity row and the temperature column for the same December–November year.

The upper region includes the western boundary wedge. Omitting it raised the reported offset to 34.56%. The section uses fixed depths and monthly means. Its reported total heat transport change was +0.044195 PW versus +0.043766 PW in the official series. Submonthly covariance and the moving overturning depth remain open checks. No climate attribution follows from this comparison.

## Inspect the evidence

Use [Moat et al., RAPID-MOCHA-WBTS v2024-2](https://doi.org/10.5285/5c39bf4e-5140-5546-e063-7086abc027bc) and the [supporting methods](https://rapid.ac.uk/sites/default/files/rapid_data/data/moc_transports_supporting_information_2026.pdf). Save the [grid](https://rapid.ac.uk/sites/default/files/rapid_data/data/RAPID_gridded_v2024-2.nc) as `grid.nc` and the [transports](https://rapid.ac.uk/sites/default/files/rapid_data/data/RAPID_transports_v2024-2.nc) as `v24.nc` in this folder. In a Python 3 environment with NumPy and h5py run `python3 extract.py` then `python3 analysis.py data.txt`. The two input files and the matrix transcript are checked by digest.

**Replication pending.** The archived output contains selected Gemini App results. The input digest matches. The recovered script parses but its digest differs from the one reported. We have not independently rerun the analysis. The next test uses native ten-day fields and a variable overturning depth.

The report gave the source SHA-256 as `674d6442f0fca41968df76691ae54860e42d22dc2ec5087cae8101c73ba03d93`. The decoded source gave `f7f5b7c0fa483770e1aba974bb36d3f473f5649c1ad5c3679c1aec948ef91dba`.
