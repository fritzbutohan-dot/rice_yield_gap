# Philippine Palay Yield Gap Analysis (2016–2025)

## What It Is
This project measures the observed yield gap between **irrigated palay** and **rainfed palay** across Philippine provincial reporting units from 2016 to 2025, examining both geographic variation and the annual trend over the ten-year period. It uses official annual production (metric tons) and area harvested (hectares) records from the Philippine Statistics Authority (PSA) OpenSTAT database.

### Research Question
Among Philippine provincial reporting units with valid matched irrigated and rainfed records from 2016 to 2025, what is the observed yield gap (MT/ha) between irrigated and rainfed palay, how does it vary across reporting units, and how does the annual average gap change over time?

### Key Finding
Across **83 matched Philippine provincial reporting units** (774 valid unit-year pairs from 2016 to 2025), **irrigated palay consistently outyielded rainfed palay** at an equal-unit-weighted mean of **4.00 MT/ha** (`4.0001 MT/ha`) compared to **2.97 MT/ha** (`2.9727 MT/ha`) for rainfed palay—a mean yield gap of **1.03 MT/ha** (`1.0274 MT/ha`, or a **1.35×** yield ratio). Over the ten-year period, the annual average gap narrowed descriptively at **−0.034 MT/ha per year** ($R^2 = 0.84$), though these observational administrative aggregates do not establish causal effects of irrigation and reflect unequal year coverage (1–10 years) across units.

![Annual Palay Yield Gap Trend (2016–2025)](reports/figures/fig1_annual_trend.png)
*(Optional: Update the filename above to match your primary trend or summary figure in `reports/figures/`.)*

---

## Data Source & Provenance
All raw inputs originate from the **Philippine Statistics Authority (PSA) OpenSTAT** portal (*Agriculture, Forestry, Fisheries > Crops > Palay and Corn*):
* **Production:** Annual Palay Production by Ecosystem (Irrigated vs. Rainfed), Province, and Year (in Metric Tons).
* **Area Harvested:** Annual Palay Area Harvested by Ecosystem (Irrigated vs. Rainfed), Province, and Year (in Hectares).

> **Note on Raw Data:** Raw CSV exports are stored unmodified in `data/raw/` (`<your_production_file>.csv` and `<your_area_file>.csv`). If reproducing from scratch via OpenSTAT, export provincial-level annual tables covering 2016–2025 for both ecosystems and place them in `data/raw/` prior to running the pipeline.

---

## How to Run It
Commands below are tested from a fresh clone in order:

1. **Clone the repository and create a virtual environment:**
   ```bash
   git clone <repository-url>
   cd rice_yield_gap
   python -m venv .venv

## Project Structure

```text
rice_yield_gap/
├── data/
│   ├── raw/                  # Read-only PSA OpenSTAT CSV exports (never edited)
│   └── processed/            # Pipeline outputs: cleaned panel, yield panel, yield gaps
├── notebooks/
│   └── 01_analysis.ipynb     # Narrative walkthrough, diagnostics, and Figure 5
├── reports/
│   ├── figures/              # Saved 300 DPI figures (Figures 1–4 from pipeline; Figure 5 from notebook)
│   └── presentation/         # Presentation slides and summary deliverables
├── src/
│   ├── __init__.py
│   ├── load.py               # Schema checks and raw CSV ingestion
│   ├── clean.py              # Reshaping, geographic standardisation, and panel merge
│   ├── analyse.py            # Yield (MT/ha), yield gaps, summaries, and trend checks
│   ├── visualise.py          # Labelled Matplotlib/Seaborn figures
│   └── pipeline.py           # End-to-end entry point (main)
├── tests/
│   └── test_pipeline.py      # Pytest invariants and hand-built fixtures
├── .gitignore
├── README.md
└── requirements.txt          # Pinned package versions