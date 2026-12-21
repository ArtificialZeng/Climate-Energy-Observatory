# When satellite detections recur

<!-- study-navigation -->
[English](README.md) · [简体中文](README.zh-CN.md) · [Climate and energy](../../README.md)

**Of 50 sources in the high-frequency 2025 group, 40 were observed again in the 2026 follow-up. With a Sentinel-2 baseline and other instruments at follow-up the count was 29 of 36.**

Among all previously flagged sources the rate fell from 184/523 to 280/975 across annual comparisons. Observation opportunities and reporting change. Repeated detections cannot establish uninterrupted emissions.

[Data](standardization.csv) · [Offline report](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/MethaneReturn/MethaneReturn.html) · [SHA256SUMS](SHA256SUMS)

[Grouped counts](groups.csv) · [Sensitivity checks](results.json) · [Terms](LICENSE-CC-BY-NC-SA.txt)

[Methods, sources and terms](REPRODUCE.md)

## What could a fixed list of 50 sources cover?

Select sources by the number of distinct flagged observation days already recorded by the end of 2025. The 50 selected sources accounted for 637 flagged source-days in January–October 2026. The same budget allocated by recency yields an expected 564.9 and uniform random selection 61.5. Ties are weighted uniformly. This is a retrospective comparison of observations. It cannot predict emissions or the effect of an intervention. Run budget_source.py with the matching data.zip in the same folder to recompute from the original UNEP IMEO archive. Only aggregate tie counts and totals are shared here under the [source terms](REPRODUCE.md).

[budget_inputs.csv](budget_inputs.csv) · `python3 budget.py`

## Check the result

Run from this folder with Python 3.10 or later and assertions enabled.

~~~sh
python3 recount.py
python3 standardize.py
python3 thresholds.py
~~~

Save the HTML file and open it in a browser. Use the language control to switch to Chinese.
