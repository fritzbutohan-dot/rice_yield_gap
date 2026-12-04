from pathlib import Path
import pandas as pd

from src.load import load_raw_data
from src.clean import clean_and_merge
from src.analyse import compute_yields, compute_yield_gaps
from src.visualise import generate_all_figures, FIGURES_DIR

PROCESSED_DIR = Path(__file__).resolve().parents[1] / "data" / "processed"


def run_pipeline(
    processed_dir: Path = PROCESSED_DIR,
    figures_dir: Path = FIGURES_DIR,
) -> dict[str, object]:
    """Execute the end-to-end PSA palay yield gap pipeline."""
    print("[1/4] Loading raw PSA production and area CSVs...")
    raw_prod, raw_area = load_raw_data()

    print("[2/4] Cleaning, reshaping, and merging panel dataset...")
    clean_panel = clean_and_merge(raw_prod, raw_area)

    print("[3/4] Computing yields (MT/ha) and irrigated-vs-rainfed yield gaps...")
    yield_panel = compute_yields(clean_panel)
    yield_gaps = compute_yield_gaps(yield_panel)

    processed_dir.mkdir(parents=True, exist_ok=True)
    clean_panel.to_csv(processed_dir / "palay_panel_clean.csv", index=False)
    yield_panel.to_csv(processed_dir / "palay_yield_panel.csv", index=False)
    yield_gaps.to_csv(processed_dir / "palay_yield_gaps.csv", index=False)

    print("[4/4] Generating figures in reports/figures/...")
    figures = generate_all_figures(yield_panel, yield_gaps, output_dir=figures_dir)

    print("Pipeline completed successfully.")
    print(f"Total panel rows: {len(yield_panel)}")
    print(f"Figures saved:    {len(figures)}")

    return {
        "clean_panel": clean_panel,
        "yield_panel": yield_panel,
        "yield_gaps": yield_gaps,
        "figures": figures,
    }


def main() -> None:
    run_pipeline()


if __name__ == "__main__":
    main()