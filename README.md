# Philippine Palay Yield Gap Analysis (2016–2025)

A reproducible data science pipeline examining the observed yield gap between **Irrigated Palay** and **Rainfed Palay** across Philippine provincial reporting units from 2016 to 2025 using Philippine Statistics Authority (PSA) OpenSTAT data.

## Research Question
Among Philippine provincial reporting units with valid matched data, what is the observed difference between irrigated and rainfed palay yield from 2016 to 2025, how does that difference vary across reporting units, and how has the annual mean gap changed over time?

## Key Findings
- **Overall Yield Differential:** Across 83 matched provincial reporting units (774 valid unit-year pairs out of 870 slots across 87 units), the equal-unit-weighted mean irrigated yield was **4.0001 MT/ha** versus **2.9727 MT/ha** for rainfed palay—a mean yield gap of **1.0274 MT/ha** (**1.3456×** ratio).
- **Provincial Variation:** Davao Occidental (**3.044 MT/ha**, 7 matched years) and Davao del Sur (**2.961 MT/ha**, 9 matched years) recorded the largest mean yield gaps, while Dinagat Islands recorded the smallest (**0.168 MT/ha**, 10 matched years).
- **Temporal Trend & Sensitivity:** The annual mean yield gap narrowed descriptively at **−0.03372 MT/ha per year** (2016–2025), with a slight uptick in 2025 (`0.800` to `0.843 MT/ha`). Both the balanced-panel check (`−0.03091 MT/ha/yr`) and the 2025-exclusion sensitivity check (`−0.03649 MT/ha/yr`) confirm the same downward direction.

## Data Sources & Provenance
- **Source:** Philippine Statistics Authority (PSA) OpenSTAT (`https://openstat.psa.gov.ph/`)
- **Tables:**
  - *Palay and Corn: Volume of Production in Metric Tons by Ecosystem/Croptype, Quarter, Semester, Region and Province, 1987–2026* (Annual, 2016–2025)
  - *Palay and Corn: Area Harvested in Hectares by Ecosystem/Croptype, Quarter, Semester, Region and Province, 1987–2026* (Annual, 2016–2025)
- **Raw Data Policy:** Original exports are stored untouched in `data/raw/` (`psa_palay_production.csv` and `psa_palay_area.csv`). All transformations happen programmatically in `src/`.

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