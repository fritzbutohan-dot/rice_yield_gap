from pathlib import Path
import numpy as np
import pandas as pd

from src.clean import clean_and_merge

PROCESSED_DIR = Path(__file__).resolve().parents[1] / "data" / "processed"
PANEL_FILE = PROCESSED_DIR / "palay_panel.csv"
YIELD_PANEL_FILE = PROCESSED_DIR / "palay_yield_panel.csv"
YIELD_GAP_FILE = PROCESSED_DIR / "palay_yield_gaps.csv"


def compute_yields(df: pd.DataFrame) -> pd.DataFrame:
    """Compute yield (MT/ha) per province, ecosystem, and year, guarding against zero area."""
    out = df.copy()
    valid_area = out["area_ha"].notna() & (out["area_ha"] > 0)
    out["yield_mt_ha"] = np.where(
        valid_area,
        out["production_mt"] / out["area_ha"],
        np.nan,
    )
    return out


def compute_yield_gaps(df_yield: pd.DataFrame) -> pd.DataFrame:
    """Pivot Irrigated vs Rainfed yields and compute absolute and relative yield gaps."""
    pivoted = df_yield.pivot(
        index=["province", "year"],
        columns="ecosystem",
        values="yield_mt_ha",
    ).reset_index()
    pivoted.columns.name = None

    pivoted = pivoted.rename(
        columns={
            "Irrigated": "irrigated_yield_mt_ha",
            "Rainfed": "rainfed_yield_mt_ha",
        }
    )

    pivoted["yield_gap_mt_ha"] = (
        pivoted["irrigated_yield_mt_ha"] - pivoted["rainfed_yield_mt_ha"]
    )
    pivoted["yield_gap_pct"] = np.where(
        pivoted["rainfed_yield_mt_ha"].notna() & (pivoted["rainfed_yield_mt_ha"] > 0),
        (pivoted["yield_gap_mt_ha"] / pivoted["rainfed_yield_mt_ha"]) * 100.0,
        np.nan,
    )

    return pivoted.sort_values(["province", "year"]).reset_index(drop=True)


def run_analysis(
    panel_path: Path = PANEL_FILE,
    save_outputs: bool = True,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load clean panel (or generate it), compute yields and yield gaps, and save CSVs."""
    if panel_path.exists():
        panel = pd.read_csv(panel_path)
    else:
        panel = clean_and_merge(save_path=panel_path)

    df_yield = compute_yields(panel)
    df_gaps = compute_yield_gaps(df_yield)

    if save_outputs:
        PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
        df_yield.to_csv(YIELD_PANEL_FILE, index=False)
        df_gaps.to_csv(YIELD_GAP_FILE, index=False)

    return df_yield, df_gaps


if __name__ == "__main__":
    yield_panel, yield_gaps = run_analysis()

    print(f"Yield panel shape: {yield_panel.shape[0]} rows x {yield_panel.shape[1]} cols")
    print(f"Yield gaps shape:  {yield_gaps.shape[0]} rows x {yield_gaps.shape[1]} cols\n")

    print("=== National Mean Yield by Ecosystem (2016-2025, MT/ha) ===")
    eco_summary = (
        yield_panel.groupby("ecosystem")["yield_mt_ha"]
        .agg(["count", "mean", "median", "std", "min", "max"])
        .round(3)
    )
    print(eco_summary.to_string(), "\n")

    print("=== Top 10 Provinces by Mean Irrigated-vs-Rainfed Yield Gap (MT/ha) ===")
    prov_gaps = (
        yield_gaps.dropna(subset=["yield_gap_mt_ha"])
        .groupby("province")[["irrigated_yield_mt_ha", "rainfed_yield_mt_ha", "yield_gap_mt_ha", "yield_gap_pct"]]
        .mean()
        .sort_values("yield_gap_mt_ha", ascending=False)
        .head(10)
        .round(3)
    )
    print(prov_gaps.to_string())