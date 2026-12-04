from pathlib import Path

from src.load import load_raw_data
from src.clean import clean_and_merge, OUTPUT_FILE as PANEL_FILE
from src.analyse import (
    compute_yields,
    compute_yield_gaps,
    YIELD_PANEL_FILE,
    YIELD_GAP_FILE,
)
from src.visualise import (
    plot_yield_trends,
    plot_top_yield_gaps,
    plot_yield_distributions,
    FIGURES_DIR,
)


def run_pipeline(figures_dir: Path = FIGURES_DIR) -> dict[str, object]:
    """Execute the full Philippine palay yield gap workflow end-to-end."""
    print("[1/4] Loading raw PSA production and area CSVs...")
    df_prod, df_area = load_raw_data()

    print("[2/4] Cleaning, reshaping, and merging panel dataset...")
    panel = clean_and_merge(df_prod=df_prod, df_area=df_area, save_path=PANEL_FILE)

    print("[3/4] Computing yields (MT/ha) and irrigated-vs-rainfed yield gaps...")
    df_yield = compute_yields(panel)
    df_gaps = compute_yield_gaps(df_yield)
    YIELD_PANEL_FILE.parent.mkdir(parents=True, exist_ok=True)
    df_yield.to_csv(YIELD_PANEL_FILE, index=False)
    df_gaps.to_csv(YIELD_GAP_FILE, index=False)

    print("[4/4] Generating figures in reports/figures/...")
    figures_dir.mkdir(parents=True, exist_ok=True)
    figure_paths = [
        plot_yield_trends(df_yield, figures_dir),
        plot_top_yield_gaps(df_gaps, figures_dir),
        plot_yield_distributions(df_yield, figures_dir),
    ]

    print("Pipeline completed successfully.")
    return {
        "panel": panel,
        "yield_panel": df_yield,
        "yield_gaps": df_gaps,
        "figures": figure_paths,
    }


if __name__ == "__main__":
    results = run_pipeline()
    print(f"Total panel rows: {len(results['panel'])}")
    print(f"Figures saved:    {len(results['figures'])}")