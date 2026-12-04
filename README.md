# Philippine Rice Yield Gap Analysis (2016–2025)

A reproducible data science pipeline analyzing provincial yield gaps between **Irrigated Palay** and **Rainfed Palay** across 91 Philippine provinces from 2016 to 2025 using Philippine Statistics Authority (PSA) OpenSTAT data.

## Key Findings
- **Ecosystem Yield Advantage:** Irrigated palay consistently outperforms rainfed palay nationwide across the 2016–2025 period.
- **Widest Provincial Gaps:** Provinces such as Davao Occidental (3.04 MT/ha average gap) and Davao del Sur (2.96 MT/ha average gap) exhibit the largest irrigated-over-rainfed productivity differentials.

## Project Structure
    rice_yield_gap/
    ├── data/
    │   ├── raw/                  # Unmodified PSA OpenSTAT CSV exports
    │   └── processed/            # Cleaned panel and yield gap tables
    ├── notebooks/
    │   └── 01_analysis.ipynb     # Exploratory summary tables and inline charts
    ├── reports/
    │   └── figures/              # High-resolution (300 DPI) output charts
    ├── src/
    │   ├── load.py               # Schema validation and raw CSV ingestion
    │   ├── clean.py              # Wide-to-long reshaping, prefix stripping, merging
    │   ├── analyse.py            # Yield (MT/ha) and yield gap calculations
    │   ├── visualise.py          # Matplotlib/Seaborn figure generation
    │   └── pipeline.py           # End-to-end workflow orchestrator
    ├── tests/
    │   └── test_pipeline.py      # Pytest unit test suite
    └── requirements.txt          # Pinned Python dependencies

## Setup & Reproduction
1. **Place raw PSA OpenSTAT CSV exports** in `data/raw/`:
   - `psa_palay_production.csv` (Volume of Production in Metric Tons, 2016–2025 Annual)
   - `psa_palay_area.csv` (Area Harvested in Hectares, 2016–2025 Annual)
2. **Run the end-to-end pipeline:**
   ```powershell
   & "C:\Users\My Pc\anaconda3\python.exe" -m src.pipeline
   ```
3. **Run the unit test suite:**
   ```powershell
   & "C:\Users\My Pc\anaconda3\python.exe" -m pytest -v
   ```