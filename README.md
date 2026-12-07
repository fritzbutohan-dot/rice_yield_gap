# Philippine Palay Yield Gap Analysis (2016–2025)

A reproducible Python data science pipeline examining the observed yield gap between **Irrigated Palay** and **Rainfed Palay** across Philippine provincial reporting units from 2016 to 2025 using Philippine Statistics Authority (PSA) OpenSTAT data.

## Research Question
Among Philippine provincial reporting units with valid matched data, what is the observed difference between irrigated and rainfed palay yield from 2016 to 2025, how does that difference vary across reporting units, and how does the annual average gap change over time?

## Key Findings
- **Overall Yield Differential:** Across 83 matched provincial reporting units (774 valid unit-year pairs out of 870 possible slots across 87 reporting units), the equal-unit-weighted mean irrigated yield was **4.0001 MT/ha** versus **2.9727 MT/ha** for rainfed palay—a mean yield gap of **1.0274 MT/ha** (**1.3456×** yield ratio).
- **Provincial Variation:** Davao Occidental (**3.044 MT/ha**, 7 matched years) and Davao del Sur (**2.962 MT/ha**, 9 matched years) recorded the largest mean yield gaps, while Dinagat Islands recorded the smallest (**0.168 MT/ha**, 10 matched years). Because matched-year coverage varies across reporting units (1 to 10 years), rankings should be interpreted alongside coverage counts.
- **Temporal Trend & Sensitivity:** The annual mean yield gap narrowed descriptively from **1.102 MT/ha** in 2016 to **0.843 MT/ha** in 2025 at an OLS linear slope of **−0.03372 MT/ha per year** ($R^2 = 0.8359$), driven primarily by faster gains in rainfed yield (+0.461 MT/ha) than irrigated yield (+0.201 MT/ha) between 2020 and 2022. Both the balanced-panel check (71 units across all 10 years: **−0.03091 MT/ha/yr**, $R^2 = 0.8842$) and the 2025-exclusion sensitivity check (2016–2024: **−0.03649 MT/ha/yr**, $R^2 = 0.8268$) confirm the same downward direction.
- **Scope & Caveats:** Results represent observational administrative aggregates across provinces and independent cities reported at the provincial level (e.g., City of Davao, Zamboanga City) and do not establish causal effects of irrigation.

## Data Sources & Provenance
- **Source:** Philippine Statistics Authority (PSA) OpenSTAT (`https://openstat.psa.gov.ph/`) — Agriculture, Forestry and Fisheries database
- **Tables:**
  - *Palay and Corn: Volume of Production in Metric Tons by Ecosystem/Croptype, Quarter, Semester, Region and Province* (Annual, 2016–2025)
  - *Palay and Corn: Area Harvested in Hectares by Ecosystem/Croptype, Quarter, Semester, Region and Province* (Annual, 2016–2025)
- **Raw Data Policy:** Frozen original CSV exports are archived untouched in `data/raw/` (`psa_palay_production.csv` and `psa_palay_area.csv`). Regional/national totals and sub-annual observations are filtered out, and all transformations happen programmatically in `src/`.

## Project Structure
```text
rice_yield_gap/
├── data/
│   ├── raw/                  # Unmodified PSA OpenSTAT CSV exports (read-only)
│   └── processed/            # Cleaned panel, yield panel, and yield gap CSVs
├── notebooks/
│   └── 01_analysis.ipynb     # Full narrative report, inline tables, and diagnostics
├── reports/
│   └── figures/              # Saved 300 DPI figures (Figures 1–4 from pipeline; Figure 5 from notebook)
├── src/
│   ├── __init__.py
│   ├── load.py               # Schema validation and raw CSV ingestion
│   ├── clean.py              # Reshaping, geographic standardization, and merging
│   ├── analyse.py            # Yield (MT/ha), yield gaps, summaries, and trend checks
│   ├── visualise.py          # Matplotlib/Seaborn chart generation
│   └── pipeline.py           # End-to-end workflow orchestrator
├── tests/
│   ├── test_analyse.py
│   ├── test_clean.py
│   └── test_pipeline.py      # Automated pytest suite on schema & hand-built fixtures
├── README.md
└── requirements.txt          # Pinned Python dependencies