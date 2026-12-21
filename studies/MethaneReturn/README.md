# When satellite detections recur

<!-- study-navigation -->
[English](README.md) · [简体中文](README.zh-CN.md) · [Climate and energy](../../README.md)

**Of 50 sources in the high-frequency 2025 group, 40 were observed again in the 2026 follow-up. With a Sentinel-2 baseline and other instruments at follow-up the count was 29 of 36.**

Among all previously flagged sources the rate fell from 184/523 to 280/975 across annual comparisons. Observation opportunities and reporting change. Repeated detections cannot establish uninterrupted emissions.

[Data](standardization.csv) · [Offline report](https://github.com/ArtificialZeng/Climate-Energy-Observatory/raw/refs/heads/main/studies/MethaneReturn/MethaneReturn.html) · [SHA256SUMS](SHA256SUMS)

[Grouped counts](groups.csv) · [Sensitivity checks](results.json) · [Terms](LICENSE-CC-BY-NC-SA.txt)

[Methods, sources and terms](REPRODUCE.md)

## Check the result

Run from this folder with Python 3.10 or later and assertions enabled.

~~~sh
python3 recount.py
python3 standardize.py
python3 thresholds.py
~~~

Save the HTML file and open it in a browser. Use the language control to switch to Chinese.
