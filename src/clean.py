from pathlib import Path

import pandas as pd

from src.load import load_raw_data

PROCESSED_DIR = Path(__file__).resolve().parents[1] / "data" / "processed"
OUTPUT_FILE = PROCESSED_DIR / "palay_panel.csv"


def _clean_province_name(series: pd.Series) -> pd.Series:
    """Remove PSA dots, footnote suffixes, and extra spaces from names."""
    return (
        series.astype(str)
        .str.lstrip(".")
        .str.strip()
        .str.replace(r"\s+[a-zA-Z]/$", "", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )


def check_geographic_name_collisions(
    original_names: pd.Series,
) -> pd.DataFrame:
    """Identify different original labels that normalize to one name."""
    mapping = pd.DataFrame({
        "original": original_names.dropna().unique()
    })

    mapping["standardized"] = _clean_province_name(
        mapping["original"]
    )

    collisions = (
        mapping.groupby("standardized")["original"]
        .agg(list)
        .reset_index()
    )

    collisions["original_count"] = (
        collisions["original"].apply(len)
    )

    return collisions.loc[
        collisions["original_count"] > 1
    ].reset_index(drop=True)


def _tidy_psa_table(
    df: pd.DataFrame,
    value_name: str,
) -> pd.DataFrame:
    """Convert a wide PSA table into a cleaned long-format table."""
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

    tidy["year"] = (
        tidy["year_label"]
        .str.extract(r"(\d{4})")[0]
        .astype(int)
    )

    tidy[value_name] = pd.to_numeric(
        tidy[value_name],
        errors="coerce",
    )

    # Combine PSA footnote-split records after standardizing names.
    # Example: "Negros Occidental" and "Negros Occidental a/".
    tidy = (
        tidy.groupby(
            ["province", "ecosystem", "year"],
            as_index=False,
            sort=False,
        )
        .agg({value_name: lambda values: values.sum(min_count=1)})
    )

    return tidy[
        ["province", "ecosystem", "year", value_name]
    ]


def clean_and_merge(
    df_prod: pd.DataFrame | None = None,
    df_area: pd.DataFrame | None = None,
    save_path: Path | None = OUTPUT_FILE,
) -> pd.DataFrame:
    """Clean and merge production and harvested-area data."""
    if df_prod is None or df_area is None:
        df_prod, df_area = load_raw_data()

    prod_long = _tidy_psa_table(
        df_prod,
        value_name="production_mt",
    )

    area_long = _tidy_psa_table(
        df_area,
        value_name="area_ha",
    )

    key_columns = ["province", "ecosystem", "year"]

    merged = pd.merge(
        prod_long,
        area_long,
        on=key_columns,
        how="outer",
        validate="one_to_one",
        indicator=True,
    )

    unmatched = merged.loc[
        merged["_merge"] != "both",
        key_columns + ["_merge"],
    ]

    if not unmatched.empty:
        raise ValueError(
            "Production and area datasets contain unmatched keys.\n"
            f"{unmatched.to_string(index=False)}"
        )

    panel = (
        merged.loc[merged["_merge"] == "both"]
        .drop(columns="_merge")
        .copy()
    )

    # Negative production or area values are invalid for this analysis.
    if (panel["production_mt"].dropna() < 0).any():
        raise ValueError("Negative production values found.")

    if (panel["area_ha"].dropna() < 0).any():
        raise ValueError("Negative harvested-area values found.")

    # Ensure one row per reporting unit, ecosystem, and year.
    if panel.duplicated(subset=key_columns).any():
        raise ValueError(
            "Duplicate reporting-unit, ecosystem, and year records found."
        )

    panel = (
        panel.sort_values(key_columns)
        .reset_index(drop=True)
    )

    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        panel.to_csv(save_path, index=False)

    return panel


if __name__ == "__main__":
    df_clean = clean_and_merge()

    print(
        f"Saved clean panel: "
        f"{df_clean.shape[0]} rows x {df_clean.shape[1]} cols"
    )
    print(f"Unique reporting units: {df_clean['province'].nunique()}")
    print(f"Years: {df_clean['year'].min()} - {df_clean['year'].max()}")
    print(f"Ecosystems: {df_clean['ecosystem'].unique().tolist()}")

    print("Missing values per column:")
    print(df_clean.isna().sum().to_string())