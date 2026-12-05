from pathlib import Path
import re
import pandas as pd

from src.load import load_raw_data

PROCESSED_DIR = Path(__file__).resolve().parents[1] / "data" / "processed"
OUTPUT_FILE = PROCESSED_DIR / "palay_panel.csv"


def _clean_province_name(series: pd.Series) -> pd.Series:
    """Strip leading PSA dots, trailing footnote markers (e.g., 'a/', 'b/'), and extra spaces."""
    return (
        series.astype(str)
        .str.lstrip(".")
        .str.strip()
        .str.replace(r"\s+[a-zA-Z]/$", "", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )


def _tidy_psa_table(df: pd.DataFrame, value_name: str) -> pd.DataFrame:
    """Melt a wide PSA table into long format, standardize province names, and coerce values."""
    tidy = df.melt(
        id_vars=["Ecosystem/Croptype", "Geolocation"],
        var_name="year_label",
        value_name=value_name,
    )

    tidy["province"] = _clean_province_name(tidy["Geolocation"])
    tidy["ecosystem"] = (
        tidy["Ecosystem/Croptype"]
        .str.replace(" Palay", "", regex=False)
        .str.strip()
    )
    tidy["year"] = tidy["year_label"].str.extract(r"(\d{4})")[0].astype(int)
    tidy[value_name] = pd.to_numeric(tidy[value_name], errors="coerce")

    # Collapse any split records created after stripping footnote suffixes
    # (e.g., merging 'Negros Occidental' and 'Negros Occidental a/' into one row per year)
    tidy = (
        tidy.groupby(["province", "ecosystem", "year"], as_index=False, sort=False)
        .agg({value_name: lambda s: s.sum(min_count=1)})
    )

    return tidy[["province", "ecosystem", "year", value_name]]


def clean_and_merge(
    df_prod: pd.DataFrame | None = None,
    df_area: pd.DataFrame | None = None,
    save_path: Path | None = OUTPUT_FILE,
) -> pd.DataFrame:
    """Clean raw production and area tables, merge into one panel, and save."""
    if df_prod is None or df_area is None:
        df_prod, df_area = load_raw_data()

    prod_long = _tidy_psa_table(df_prod, value_name="production_mt")
    area_long = _tidy_psa_table(df_area, value_name="area_ha")

    panel = pd.merge(
        prod_long,
        area_long,
        on=["province", "ecosystem", "year"],
        how="inner",
        validate="one_to_one",
    )

    panel = panel.sort_values(["province", "ecosystem", "year"]).reset_index(drop=True)

    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        panel.to_csv(save_path, index=False)

    return panel


if __name__ == "__main__":
    df_clean = clean_and_merge()
    print(f"Saved clean panel: {df_clean.shape[0]} rows x {df_clean.shape[1]} cols")
    print(f"Unique geolocations: {df_clean['province'].nunique()}")
    print(f"Years:               {df_clean['year'].min()} - {df_clean['year'].max()}")
    print(f"Ecosystems:          {df_clean['ecosystem'].unique().tolist()}")
    print("Missing values per column:")
    print(df_clean.isna().sum().to_string())