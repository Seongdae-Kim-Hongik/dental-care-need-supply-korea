# R1 analysis update | 1.1.1

District education, dentist supply and insured dental care in Korea, 2011-2024

This directory supersedes the submission-era estimates. It is a code-only supplement to the baseline repository at revision 5d78fb519858134aab633f7cb05a7c8360d85589 (tag v1.0.0). The legacy manuscript builder reports earlier numbers. Use the R1 entry point for the revised analysis. No underlying data, credentials, review correspondence or participant records are distributed.

## Inputs and execution

Place R1 in the baseline repository root beside 01_스크립트 and 04_분석. Use the included lib scripts from the specified revision because the R wrappers evaluate selected numbered blocks. Provide the processed input bundle separately from the author, preserving source encodings, graph order and district names. From an empty output directory named results inside R1 run `sh run.sh` from R1. Existing results are reused. Use a fresh directory for each input revision. R 4.6, INLA, sf, Matrix, jsonlite, Python with pandas, numpy, geopandas, matplotlib, statsmodels and Pillow are required. INLA solver retries, posterior draws and platform differences can affect numerical results. Jobs run sequentially in this distribution.

- Repository root data/boundary/final.shp with sidecars, 02_패널/PERIO_national_agerates_std2.csv and 04_분석/PERIO with panel_PERIO_std3.csv, panel_PERIO_s8.csv, panel_INFO_PERIO_std3.json, panel_META_PERIO_std3.csv and analysis configuration including HM_best_PERIO_std3.txt. Supply the original results_std3 graph, S20 neighbor graphs, S6 spatial crosswalk, S7 subset specifications, S11 outcome-only classifications, S41 comparison panels and results_s577 queen graph.
- R1/input/06_정정DB/공용공변량_v2.csv keyed by key and year, R1/input/02_crosswalk/KCHS.csv with sigungu_cd, C1 and _merge, and R1/input/A_KCHS with six KCHS source tables listed in prepare.py. Use the source harmonized covariates before model standardization. Provide the National Tax Service KOSIS DT_133N_A3212 CSV in R1.
- Keep 3,206 district-years for national rates. Exclude Sejong 2011-12 and Cheongju 2011-14 from regressions. Use the university index among Korean nationals aged six or older, general benefit recipients, annual dentist supply and survey-specific area codes. Match Sejong at its single tier and Gunwi across the province transfer. Tax models cover 1,603 observations. Within and between terms retain the full-panel SD.
- Main outputs are log coefficients with posterior intervals, spatial summaries, 200 subset fits, sensitivity fits, predictive checks and figures. Exponentiate the mean and both quantiles. WAIC comparisons require common outcomes and samples. The independent type I fit uses an observation-level effect. Structured types II-IV retain the complete latent space-time grid and observed rows only. Use matched1 and matched2 for lag comparisons. The extreme-value screen flagged no cells.

1.1.1: Figure 1 adds 95% confidence intervals, annual percent changes and COVID-19 period shading; panel letters are upper case; the Figure 2 education label reads "University education index". Code comments were tidied. Results are unchanged.
