
from pathlib import Path

import numpy as np
import pandas as pd

PROCESSED_DIR = Path(__file__).resolve().parents[1] / "data" / "processed"
CLEAN_PANEL_FILE = PROCESSED_DIR / "palay_panel_clean.csv"
YIELD_PANEL_FILE = PROCESSED_DIR / "palay_yield_panel.csv"
YIELD_GAP_FILE = PROCESSED_DIR / "palay_yield_gaps.csv"


def compute_yields(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate palay yield (MT/ha), avoiding division by zero."""
    out = df.copy()

    out["yield_mt_ha"] = np.nan
    valid_area = out["area_ha"] > 0

    out.loc[valid_area, "yield_mt_ha"] = (
        out.loc[valid_area, "production_mt"]
        / out.loc[valid_area, "area_ha"]
    )

    return out


def compute_yield_gaps(df_yield: pd.DataFrame) -> pd.DataFrame:
    """Match irrigated and rainfed yields and calculate their differences."""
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
        pivoted["irrigated_yield_mt_ha"]
        - pivoted["rainfed_yield_mt_ha"]
    )

    pivoted["yield_gap_pct"] = np.nan
    valid_rainfed = pivoted["rainfed_yield_mt_ha"] > 0

    pivoted.loc[valid_rainfed, "yield_gap_pct"] = (
        pivoted.loc[valid_rainfed, "yield_gap_mt_ha"]
        / pivoted.loc[valid_rainfed, "rainfed_yield_mt_ha"]
    ) * 100.0

    return pivoted


def summarise_provinces(df_gaps: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate mean yields, mean yield gap, and matched years
    for each provincial reporting unit.
    """
    valid = df_gaps.dropna(subset=["yield_gap_mt_ha"])

    return (
        valid.groupby("province", as_index=False)
        .agg(
            mean_irrigated_yield=("irrigated_yield_mt_ha", "mean"),
            mean_rainfed_yield=("rainfed_yield_mt_ha", "mean"),
            mean_yield_gap=("yield_gap_mt_ha", "mean"),
            matched_years=("year", "nunique"),
        )
        .sort_values("mean_yield_gap", ascending=False)
        .reset_index(drop=True)
    )


def compute_equal_province_summary(
    df_gaps: pd.DataFrame,
) -> dict[str, float]:
    """
    Calculate equal-reporting-unit-weighted mean yields,
    mean yield gap, and yield ratio.

    Each reporting unit receives equal weight after its
    own mean values have been calculated.
    """
    reporting_unit_summary = summarise_provinces(df_gaps)

    mean_irr = float(
        reporting_unit_summary["mean_irrigated_yield"].mean()
    )
    mean_rain = float(
        reporting_unit_summary["mean_rainfed_yield"].mean()
    )
    mean_gap = float(
        reporting_unit_summary["mean_yield_gap"].mean()
    )

    return {
        "n_provinces": int(len(reporting_unit_summary)),
        "n_matched_obs": int(
            df_gaps["yield_gap_mt_ha"].notna().sum()
        ),
        "equal_province_irrigated_mt_ha": round(mean_irr, 4),
        "equal_province_rainfed_mt_ha": round(mean_rain, 4),
        "equal_province_gap_mt_ha": round(mean_gap, 4),
        "yield_ratio": (
            round(mean_irr / mean_rain, 4)
            if mean_rain > 0
            else np.nan
        ),
    }


def compute_annual_trend(
    df_gaps: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Calculate annual mean yield gaps and a descriptive linear trend."""
    valid = df_gaps.dropna(subset=["yield_gap_mt_ha"])

    annual = (
        valid.groupby("year", as_index=False)
        .agg(
            mean_yield_gap=("yield_gap_mt_ha", "mean"),
            provinces=("province", "nunique"),
            mean_irrigated_yield=("irrigated_yield_mt_ha", "mean"),
            mean_rainfed_yield=("rainfed_yield_mt_ha", "mean"),
        )
        .sort_values("year")
        .reset_index(drop=True)
    )

    if len(annual) < 2:
        raise ValueError(
            "At least two years are required to compute a trend."
        )

    x = annual["year"].to_numpy(dtype=float)
    y = annual["mean_yield_gap"].to_numpy(dtype=float)

    slope, intercept = np.polyfit(x, y, 1)
    r_val = float(np.corrcoef(x, y)[0, 1])

    trend_stats = {
        "slope_mt_ha_per_year": round(float(slope), 5),
        "intercept": round(float(intercept), 4),
        "r_squared": round(r_val**2, 4),
    }

    return annual, trend_stats


def run_balanced_panel_sensitivity(
    df_gaps: pd.DataFrame,
    years_required: set[int] | None = None,
) -> dict[str, object]:
    """
    Restrict the analysis to reporting units with valid data
    in every required year.
    """
    valid = df_gaps.dropna(subset=["yield_gap_mt_ha"])

    if years_required is None:
        years_required = set(valid["year"].unique())

    years_per_prov = valid.groupby("province")["year"].agg(set)

    balanced_provs = years_per_prov[
        years_per_prov.apply(
            lambda years: years_required.issubset(years)
        )
    ].index.tolist()

    balanced_gaps = valid[
        valid["province"].isin(balanced_provs)
    ].copy()

    balanced_annual, balanced_trend = compute_annual_trend(
        balanced_gaps
    )
    balanced_equal = compute_equal_province_summary(
        balanced_gaps
    )

    return {
        "balanced_provinces": balanced_provs,
        "balanced_gaps": balanced_gaps,
        "balanced_annual": balanced_annual,
        "balanced_trend": balanced_trend,
        "balanced_equal_summary": balanced_equal,
    }


def run_analysis(
    input_path: Path = CLEAN_PANEL_FILE,
    yield_out_path: Path = YIELD_PANEL_FILE,
    gap_out_path: Path = YIELD_GAP_FILE,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load the cleaned panel, calculate yields and gaps, and save outputs."""
    df_clean = pd.read_csv(input_path)

    df_yield = compute_yields(df_clean)
    df_gaps = compute_yield_gaps(df_yield)

    yield_out_path.parent.mkdir(parents=True, exist_ok=True)

    df_yield.to_csv(yield_out_path, index=False)
    df_gaps.to_csv(gap_out_path, index=False)

    return df_yield, df_gaps


if __name__ == "__main__":
    from src.pipeline import run_pipeline

    results = run_pipeline()
    yield_gaps = results["yield_gaps"]

    print(
        "=== Equal-Reporting-Unit-Weighted Overall Summary "
        "(2016–2025) ==="
    )

    equal_stats = compute_equal_province_summary(yield_gaps)

    for key, value in equal_stats.items():
        print(f"  {key}: {value}")

    print("\n=== Main Panel Annual Summary & Linear Trend ===")

    annual_df, main_trend = compute_annual_trend(yield_gaps)

    annual_df = annual_df.rename(
        columns={"provinces": "reporting_units"}
    )

    print(annual_df.round(3).to_string(index=False))
    print("Main panel trend:", main_trend)

    print("\n=== Balanced-Panel Sensitivity Check ===")

    balanced = run_balanced_panel_sensitivity(yield_gaps)

    print(
        "Reporting units present in all years:",
        len(balanced["balanced_provinces"]),
    )

    print(
        "Balanced equal-reporting-unit summary:",
        balanced["balanced_equal_summary"],
    )

    print("Balanced panel trend:", balanced["balanced_trend"])
