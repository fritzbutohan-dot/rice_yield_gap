# Philippine Palay Yield Gap Analysis (2016–2025)

## What It Is

This project measures the observed yield gap between **irrigated palay** and **rainfed palay** across Philippine provincial reporting units from 2016 to 2025. It examines geographic variation in the yield gap and how the annual average gap changes over the ten-year period.

The analysis uses official annual palay production (metric tons) and area harvested (hectares) records from the Philippine Statistics Authority (PSA) OpenSTAT database.

### Research Question

Among Philippine provincial reporting units with valid matched irrigated and rainfed records from 2016 to 2025, what is the observed yield gap (MT/ha) between irrigated and rainfed palay, how does it vary across reporting units, and how does the annual average gap change over time?

### Key Findings

Across 83 matched provincial reporting units, irrigated palay had a higher average yield than rainfed palay, with an equal-reporting-unit-weighted mean difference of 1.0274 MT/ha. Although the overall difference was positive, seven of the 774 matched reporting-unit-year observations recorded higher rainfed yields.

- **Irrigated mean yield:** 4.00 MT/ha (`4.0001 MT/ha`)
- **Rainfed mean yield:** 2.97 MT/ha (`2.9727 MT/ha`)
- **Mean yield gap:** 1.03 MT/ha (`1.0274 MT/ha`)
- **Yield ratio:** 1.35×

Over the ten-year period, the annual average yield gap showed a descriptive downward linear trend of approximately **0.034 MT/ha per year** (\(R^2 = 0.84\)).

The \(R^2\) value describes how well a straight-line model fits the **ten annual average yield-gap observations**, with one observation for each year from 2016 to 2025. It does not mean that irrigation explains 84% of palay yield variation.

This trend is descriptive. It does not establish statistical significance, demonstrate a causal relationship between irrigation and yield, or prove that the yield gap will continue to decline.

These findings describe observational administrative data. They do not establish that irrigation alone caused the yield difference. Reporting units also have unequal year coverage, ranging from 1 to 10 valid years.

---

## Data Source and Provenance

All raw inputs originate from the **Philippine Statistics Authority (PSA) OpenSTAT** portal.

- **Portal:** [PSA OpenSTAT](https://openstat.psa.gov.ph/)
- **Subject area:** Agriculture, Forestry, Fisheries → Crops → Palay and Corn
- **Production data:** Palay production by ecosystem/croptype, geography, and year (metric tons).
- **Area harvested data:** Palay area harvested by ecosystem/croptype, geography, and year (hectares).
- **Access period:** 2026

The data are official statistics published by the Philippine Statistics Authority and are used with source attribution for academic analysis.

### Raw Data Files

The pipeline requires two PSA CSV exports:

| File name | Description |
|---|---|
| `psa_palay_area.csv` | Annual palay area harvested by ecosystem and provincial reporting unit |
| `psa_palay_production.csv` | Annual palay production by ecosystem and provincial reporting unit |

Both files must be placed in the `data/raw/` directory. Keep the original PSA CSV exports unmodified; the pipeline performs the necessary loading and cleaning steps.

### How to Download the Raw Data

If the raw CSV files are not included in your repository clone, download them from PSA OpenSTAT:

1. Open the [PSA OpenSTAT table list](https://openstat.psa.gov.ph/PXWeb/pxweb/en/DB/DB__2E__CS/?tablelist=true).
2. Locate the palay and corn table for **Volume of Production in Metric Tons**.
3. Select the following values:
   - **Ecosystem/Croptype:** Irrigated Palay and Rainfed Palay
   - **Geolocation:** Provincial reporting units
   - **Year:** 2016 through 2025
   - **Period:** Annual
4. Generate the table and export or download the results as a CSV file.
5. Repeat the process for the palay and corn table for **Area Harvested in Hectares**, using the same selections.
6. Rename the downloaded files exactly as follows:
   - Production export: `psa_palay_production.csv`
   - Area harvested export: `psa_palay_area.csv`
7. Place both files inside `data/raw/`.

**Important:** Use the original PSA CSV exports rather than opening and resaving them in spreadsheet software. The data loader expects the PSA export structure, including its metadata rows, semicolon-separated values, and annual column names. It also validates the selected ecosystems and provincial reporting units. Changing the file structure or column names may cause the pipeline to stop with a validation error.

The expected raw-data directory should look like this:

```text
data/
└── raw/
    ├── psa_palay_area.csv
    └── psa_palay_production.csv
```

### Missing Data and Exclusions

There are **870 potential reporting unit-year pairs** (87 unique reporting units × 10 years). Of these, **774 matched pairs** had valid production and harvested-area records for both irrigated and rainfed palay.

The remaining **96 pairs** were excluded from the paired yield-gap analysis.

A valid matched pair requires:

- Usable production data for irrigated palay.
- Positive harvested area for irrigated palay.
- Usable production data for rainfed palay.
- Positive harvested area for rainfed palay.

The PSA dataset uses `..` to indicate missing or unavailable entries. These are treated as missing values, not as zero production.

An actual production value of `0.00` is different from a missing entry. When harvested area is positive, a recorded production value of zero is retained as a valid observation and produces a yield of zero.

However, an observation with zero harvested area (`0.00` ha) cannot produce a valid yield because yield is calculated by dividing production by harvested area. Such observations are excluded from the yield calculation.

Examples of incomplete records include Batanes (2017–2025), Pampanga rainfed (2020–2025), and Biliran rainfed (2018–2022).

Only reporting unit-year pairs with usable production records and positive harvested area in both ecosystems are included in the paired yield-gap analysis.

---

## Methodology

The analysis follows an end-to-end data-processing pipeline:

1. **Data loading:** Load the PSA production and area harvested CSV files and validate their structure, ecosystems, geographic records, and year columns.
2. **Data cleaning:** Reshape the PSA tables from wide to long format, standardize provincial reporting-unit names, and merge production and area records.
3. **Yield calculation:** Calculate palay yield in metric tons per hectare (MT/ha) by dividing production by harvested area.
4. **Yield-gap calculation:** Match irrigated and rainfed yields by reporting unit and year, then calculate the difference between the two ecosystems.
5. **Analysis:** Summarize yields and yield gaps across reporting units and years, and examine the descriptive annual trend.
6. **Visualization:** Generate figures illustrating yield patterns and differences between irrigated and rainfed palay.

The yield gap is calculated as:

$$
\text{Yield Gap} = \text{Irrigated Yield} - \text{Rainfed Yield}
$$

Yield is calculated as:

$$
\text{Yield (MT/ha)} = \frac{\text{Production (MT)}}{\text{Area Harvested (ha)}}
$$

### Statistical Interpretation

The annual trend analysis uses ten observations, corresponding to the annual average yield gap for each year from 2016 to 2025.

A linear trend is fitted to these ten annual averages to describe the direction and approximate rate of change in the observed yield gap.

The reported \(R^2 = 0.84\) indicates how closely the fitted straight line follows the ten annual averages. It is not a measure of the percentage of palay yield explained by irrigation.

The trend is descriptive rather than causal or predictive. No conclusion about statistical significance or future yield-gap behavior is established by this linear fit.

---

## How to Run the Project

The following commands are intended to reproduce the analysis from a fresh repository clone.

### 1. Clone the Repository

```bash
git clone https://github.com/fritzbutohan-dot/rice_yield_gap.git
cd rice_yield_gap
```

### 2. Create and Activate a Virtual Environment

Create the environment:

```bash
python -m venv .venv
```

Activate it using the instructions for your operating system.

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

Install the project dependencies using the pinned versions in `requirements.txt`:

```bash
pip install -r requirements.txt
```

### 4. Prepare the Raw Data

Make sure the two required PSA CSV files are available in `data/raw/`:

```text
data/raw/psa_palay_area.csv
data/raw/psa_palay_production.csv
```

If they are not included in the repository clone, follow the download instructions in the **Data Source and Provenance** section above.

### 5. Run the Tests

Run the test suite to check the project's data-processing and analysis functions:

```bash
python -m pytest -q
```

### 6. Run the Analysis Pipeline

Execute the complete pipeline:

```bash
python -m src.pipeline
```

The pipeline loads and validates the raw PSA data, processes the records, performs the yield-gap analysis, and generates the project's outputs.

### 7. Run the Analysis Notebook

The project also includes a Jupyter notebook documenting the research question, methodology, cleaning and analysis decisions, visualizations, and interpretation of results.

Open the notebook with:

```bash
jupyter notebook notebooks/01_analysis.ipynb
```

Run the notebook cells from top to bottom to reproduce the documented analysis. Make sure the required dependencies and raw PSA CSV files are available before running it.

---

## Generated Outputs

After successfully running the pipeline, the following outputs are generated.

### Processed Data

The processed CSV files are saved in `data/processed/`.

| File name | Description |
|---|---|
| `palay_panel.csv` | Cleaned and merged production and area harvested dataset |
| `palay_panel_clean.csv` | Clean panel dataset used by the pipeline |
| `palay_yield_panel.csv` | Dataset containing calculated palay yields |
| `palay_yield_gaps.csv` | Matched irrigated and rainfed yields with calculated yield gaps |

### Figures

Generated visualizations are saved in `reports/figures/`.

These figures present the results of the yield-gap analysis, including yield comparisons, geographic variation, and annual trends.

### Presentation

The `reports/presentation/` directory contains the project's presentation materials.

The `data/processed/` and `reports/figures/` directories are created automatically when the pipeline runs. The presentation directory is used to organize presentation files.

---

## Project Structure

```text
rice_yield_gap/
├── data/
│   ├── processed/
│   └── raw/
│       ├── psa_palay_area.csv
│       └── psa_palay_production.csv
├── notebooks/
│   ├── 01_analysis.ipynb
│   └── 02_reproduction_guide.ipynb
├── reports/
│   ├── figures/
│   └── presentation/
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

### Folder and File Descriptions

| Folder or file | Purpose |
|---|---|
| `data/raw/` | Contains the original PSA production and area harvested CSV files. |
| `data/processed/` | Stores cleaned datasets and generated analysis outputs. |
| `notebooks/` | Contains the Jupyter notebook documenting the analysis. |
| `reports/figures/` | Stores the generated data visualizations. |
| `reports/presentation/` | Organizes the project presentation materials. |
| `src/` | Contains the Python modules for data loading, cleaning, analysis, pipeline execution, and visualization. |
| `tests/` | Contains automated tests for the project. |
| `.gitignore` | Specifies files and folders Git should ignore. |
| `requirements.txt` | Lists the Python dependencies and pinned package versions. |
| `README.md` | Provides project documentation and instructions. |

---

## Limitations

- The analysis uses aggregated PSA administrative statistics rather than farm-level observations.
- The observed yield gap should not be interpreted as a causal estimate of the effect of irrigation.
- The annual linear trend is based on only ten annual averages and is descriptive, not a causal or predictive model.
- The \(R^2\) value describes the fit of the linear trend to the ten annual averages; it does not represent the proportion of palay yield explained by irrigation.
- Reporting units have unequal data coverage over the study period, ranging from 1 to 10 valid years.
- Missing PSA entries and zero harvested-area observations are excluded from the paired yield-gap calculations.
- Actual zero production is retained as a valid observation when harvested area is positive.
- The results depend on the definitions, coverage, and reporting practices of the PSA source data.