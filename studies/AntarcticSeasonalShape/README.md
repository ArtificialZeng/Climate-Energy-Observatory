# Can earlier years reproduce Antarctica’s recent sea ice seasons?

[English](README.md) · [简体中文](README.zh-CN.md) · [Project index](../../README.md)

**Preliminary.** The 2017–2026 seasonal curve misses the closest historical fit by **45,307 km²** in its worst month, according to Gemini. The same test also flags **13 of 18 historical control windows**. That makes the threshold a poor way to diagnose a change of regime.

## What counts as a match

Each cycle runs from the previous December through November in the [NSIDC Sea Ice Index, version 4](https://nsidc.org/data/g02135/versions/4). The reference set contains 36 complete Southern Hemisphere cycles in 1979–2015. The 1988 cycle has missing observations. The protocol omits 2016.

Mix historical curves using nonnegative weights that sum to one and stay fixed across all twelve months. Allow a constant offset of any size to absorb a change in the overall level. Choose the mix and offset that minimize the largest monthly difference in mean ice extent.

| Target | Reported smallest worst-month error |
|---|---:|
| 2017–2026 mean, no offset | 595,721 km² |
| 2017–2026 mean, free offset | 45,307 km² |
| Omit each recent year in turn, free offset | 28,496–57,478 km² |

## Why the controls matter

The 10,000 km² tolerance addresses rounding. In each historical test the ten target cycles were removed from the pool of possible donors. The windows overlap, so the 13 exceedances cannot be interpreted as independent trials or a significance level. A second ice product and future cycles could test which months consistently drive the mismatch.

## Verification status

Gemini supplied the [reported output](reported-output.txt) via text export. All 47 data rows match the frozen input. The [transcript](transcription.py.txt) parses but has 17,087 bytes against the declared 17,093. Its digest differs. It is preserved for inspection only. The original script and charts remain unavailable. Independent execution and external review are pending.

| SHA-256 | |
|---|---|
| Declared | `84d80feb7c770d4373237e57b72fc6e9f9f8f85e85cd02a9cc1f400b8d294b9c` |
| [Archive](SHA256SUMS) | `ab2cb823e189612a9cacd5eee72f477ab05c130d661827b2c44fecf410a0bd2f` |
