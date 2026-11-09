# Dental care, oral disease need, education and dentist supply across Korean districts, 2011-2024

Analysis code for the manuscript

> Kim S. *Does dental care in Korea follow oral disease need, or education and dentist supply? A small-area study, 2011-2024.* Submitted to the *Journal of Public Health Dentistry* (under review).

Archived version: Zenodo, https://doi.org/10.5281/zenodo.24084021 (v1.0.0).

This repository is shared privately for peer review and will be made public on acceptance. Please do not redistribute it while the manuscript is under review.

## Contents

This repository contains code only. The processed district-year data (master table, analytic panel, expected counts, result tables, adjacency graph and boundary file) are not included; they are available from the author on reasonable request. All source statistics are public (see Data sources).

| Path | What it is |
|---|---|
| `01_스크립트/` | Analysis scripts (below) |
| `04_분석/PERIO/sets_PERIO_std3.json`, `sets_PERIO_s577.json`, `sets_PERIO_s2.json`, `sets_PERIO_s8.json`, `config_PERIO_std3.json`, `run_std3_chain.sh` | District characteristics with expected directions, forced controls, negative controls and model settings (principal model `std3`; sensitivity versions with the queen contiguity graph, without the share aged 80 or older, and with coarser expected counts) |
| `04_분석/PERIO/MS/build/` | `numbers_perio.py` (reads the result tables and computes every number reported), `figs_perio.py` (figures), `build_refs_perio.py` and `refs_perio.json` (reference metadata from PubMed and Crossref), and document helpers. The manuscript text generator is not included. |

Folder and some column names are in Korean because the source tables are Korean; each script has a header comment describing its inputs and outputs.

## Data sources

All inputs are public, aggregated statistics. No individual-level data are included.

- People treated for periodontal and other non-caries dental disorders (K00-K01 and K03-K08 as the principal diagnosis) by district of residence, and comparison outcomes (gastric cancer, infectious diseases): National Health Insurance Service, Regional Medical Care Utilization Statistics (Korean Statistical Information Service, KOSIS), 2011-2024.
- National numbers treated by age group (ten groups, to 75 years or older): the same statistics, national disease-classification tables.
- Population by 5-year age group: Ministry of the Interior and Safety, resident registration statistics. The 2023 age block of Changwon duplicated the 2022 block and was corrected.
- District characteristics: Community Health Survey (current smoking, diagnosed diabetes, chewing difficulty aged 65+, toothbrushing after lunch, walking), national general health screening statistics (screening uptake), health resources statistics (dentists, physicians), basic livelihood security statistics, population and housing census (tertiary education, older adults living alone), and KOSIS local indicators (forced controls and negative controls). KOSIS tables were fetched with a personal API key, which is not included.

## Pipeline

Run from the repository root (set `ST_DATA_ROOT` and `ST_FBDZIP_CORRECTED` to the local copies of the public source files).

| Step | Script | Output |
|---|---|---|
| 1 | `99c_extra_canonical_pool_perio.py` | Dentist density, basic livelihood security recipients (2021-2023 values in cities with administrative wards below 20% of the 2020/2024 mean set to missing and interpolated) and tertiary education joined by district code |
| 2 | `36_build_national_agerates.py`, `38_build_Estd_all.py`, `39_build_Estd_fine.py PERIO` | National age-specific rates and expected counts by indirect standardization |
| 3 | `80_build_disease_panel_v.py PERIO` (`ST_VER=std3`) | Analytic panel |
| 4 | `81_fit_inla.R PERIO` (`ST_VER=std3`, `ST_GRAPH=04_분석/PERIO/graph_593.graph`, `ST_THREADS=1`; see `04_분석/PERIO/run_std3_chain.sh`, which wraps R jobs in `rslot.sh`) | Principal model, set comparison, 200-subset multiverse, window models |
| 5 | `82_core_report.py`, `83_check_report.py`, `85_window_maps.R`, `86_yearly_maps_ehsa.py`, `86b_ehsa_modified_mk.py`, `87_window_grid.py` | Core report, maps, yearly smoothed ratios and emerging hot spot analysis |
| 6 | `88g_sens_prep.py PERIO std3 INFECT,GCA`, `88g_sens_suite.R` (`GROUP=1..6`), `88h_ppc_varpart.R`, `88k_struct_kh.R` (nb, struct, kh) with `kh_constraints.R`, `89g_sens_combine.py` | Sensitivity analyses, comparison outcomes, Knorr-Held models |
| 7 | `04_분석/PERIO/MS/build/numbers_perio.py`, `figs_perio.py` | Reported numbers and figures |

The boundary file is found at `data/boundary/final.shp` by default; set `ST_SHP` to use another path.

## Software

R 4.6.0 with R-INLA 25.10.19, spdep and sf; Python 3.9 with pandas, geopandas, numpy, scipy, matplotlib and python-docx.

## License

MIT (code). Source statistics remain subject to the terms of their providers.
