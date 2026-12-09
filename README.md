# Philippine Palay Yield Gap Analysis (2016–2025)

## What It Is
This project measures the observed yield gap between **irrigated palay** and **rainfed palay** across Philippine provincial reporting units from 2016 to 2025, examining both geographic variation and the annual trend over the ten-year period. It uses official annual production (metric tons) and area harvested (hectares) records from the Philippine Statistics Authority (PSA) OpenSTAT database.

### Research Question
Among Philippine provincial reporting units with valid matched irrigated and rainfed records from 2016 to 2025, what is the observed yield gap (MT/ha) between irrigated and rainfed palay, how does it vary across reporting units, and how does the annual average gap change over time?

### Key Finding
Across **83 matched Philippine provincial reporting units** (774 valid unit-year pairs from 2016 to 2025), **irrigated palay consistently outyielded rainfed palay** at an equal-unit-weighted mean of **4.00 MT/ha** (`4.0001 MT/ha`) compared to **2.97 MT/ha** (`2.9727 MT/ha`) for rainfed palay—a mean yield gap of **1.03 MT/ha** (`1.0274 MT/ha`, or a **1.35×** yield ratio). Over the ten-year period, the annual average gap narrowed descriptively at **−0.034 MT/ha per year** ($R^2 = 0.84$), though these observational administrative aggregates do not establish causal effects of irrigation and reflect unequal year coverage (1–10 years) across units.

---

## Data Source & Provenance
All raw inputs originate from the **Philippine Statistics Authority (PSA) OpenSTAT** portal (*Agriculture, Forestry, Fisheries > Crops > Palay and Corn*):
- **Production:** Annual Palay Production by Ecosystem (Irrigated vs. Rainfed), Province, and Year (in Metric Tons).
- **Area Harvested:** Annual Palay Area Harvested by Ecosystem (Irrigated vs. Rainfed), Province, and Year (in Hectares).
- **Access Date & Terms:** Retrieved from PSA OpenSTAT (`openstat.psa.gov.ph`) in 2026. Data are official public-domain statistics published by the Philippine Statistics Authority and are reproduced with source attribution for academic analysis.

> **Note on Raw Data & Exclusions:** Raw CSV exports are stored unmodified in `data/raw/` (`psa_palay_production.csv` and `psa_palay_area.csv`). Out of 870 potential reporting unit-year pairs (87 unique units × 10 years), 774 matched pairs had positive harvested area in both ecosystems; the remaining 96 unit-year pairs were excluded due to missing (`..`) PSA entries or zero harvested area (`0.00` ha, e.g., Batanes 2017–2025, Pampanga rainfed 2020–2025, and Biliran rainfed 2018–2022). If reproducing from scratch via OpenSTAT, export provincial-level annual tables covering 2016–2025 for both ecosystems into `data/raw/` prior to running the pipeline.

---

## How to Run It
Commands below are tested from a fresh clone in order:

1. **Clone the repository and create a virtual environment:**
   ```bash
   git clone [https://github.com/fritzbutohan-dot/rice_yield_gap.git](https://github.com/fritzbutohan-dot/rice_yield_gap.git)
   cd rice_yield_gap
   python -m venv .venv
   ```

2. **Activate the virtual environment and install pinned dependencies:**
   * **Windows (PowerShell):**
     ```powershell
     .venv\Scripts\Activate.ps1
     pip install -r requirements.txt
     ```
   * **macOS / Linux:**
     ```bash
     source .venv/bin/activate
     pip install -r requirements.txt
     ```

3. **Run the test suite and end-to-end pipeline:**
   ```bash
   python -m pytest -q
   python -m src.pipeline
   ```

---

## Project Structure

```text
rice_yield_gap/
├── data/
│   ├── processed/
│   └── raw/
├── notebooks/
│   └── 01_analysis.ipynb
├── reports/
│   ├── figures/
│   └── presentation/
│       └── palay_yield_gap_presentation.pdf
├── src/
│   ├── __init__.py
│   ├── analyse.py
│   ├── clean.py
│   ├── load.py
│   ├── pipeline.py
│   └── visualise.py
├── tests/
│   └── test_pipeline.py
├── .gitignore
├── README.md
└── requirements.txt
```