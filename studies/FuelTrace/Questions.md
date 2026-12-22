# Technical questions for the data compilers

**Working draft · Unsent**

I am trying to reconcile the consumption, territorial and emissions-transfer sheets in the 2026 national fossil workbook archived by ICOS as [v0.1](https://meta.icos-cp.eu/objects/Zwy3Vk45XdhwcM2gGmo2QuPw).

With net imports positive, the difference between consumption less territorial emissions and the negative of transfers is within 0.002 MtCO₂ for all 8,012 national matches in the 2024 and 2025 releases. The 2026 workbook contains 67 larger differences in each of 2023 and 2024.

For Malaysia in 2024, Territorial Emissions DO187 gives 300.173143 MtCO₂ after conversion. Consumption Emissions DO44 and Emissions Transfers DO44 together imply 286.815325 MtCO₂. The difference has the same scale and direction as the 2023 discrepancy carried forward using the Malaysian gas growth factor in the Energy Institute review. A broader retrospective test reproduces 58 of 67 differences within 0.00001 MtCO₂, with nine exceptions including Bahrain. The test uses fitted fuel components and cannot establish the reason for the differences.

- Which territorial release and cutoff date were used for the 2022–24 consumption and transfers calculations?
- Is the national identity intended to hold after aggregation and international bunker adjustments? Is there a separate reconciliation series?
- Were any fuel-specific base years extended with energy growth rates before the final territorial series was incorporated?
- Which series should readers use to describe the direction of embodied net trade in Argentina, Jamaica, Malaysia and Oman in 2024?

[Seven original sign conflicts and cell addresses](opposite.csv) · [Reconstruction and all misses](replay.csv)
