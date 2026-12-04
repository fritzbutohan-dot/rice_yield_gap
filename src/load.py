from pathlib import Path
import pandas as pd

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
PRODUCTION_FILE = RAW_DIR / "psa_palay_production.csv"
AREA_FILE = RAW_DIR / "psa_palay_area.csv"

EXPECTED_ECOSYSTEMS = {"Irrigated Palay", "Rainfed Palay"}
EXPECTED_YEARS = [f"{year} Annual" for year in range(2016, 2026)]
EXPECTED_COLUMNS = ["Ecosystem/Croptype", "Geolocation", *EXPECTED_YEARS]


def _read_psa_csv(filepath: Path) -> pd.DataFrame:
    """Read a semicolon-delimited PSA OpenSTAT CSV and validate its schema."""
    if not filepath.exists():
        raise FileNotFoundError(
            f"Missing raw data file: {filepath}. "
            "Download it from PSA OpenSTAT into data/raw/."
        )

    df = pd.read_csv(filepath, sep=";", skiprows=2, dtype=str)

    if df.columns.tolist() != EXPECTED_COLUMNS:
        raise ValueError(
            f"Unexpected columns in {filepath.name}.\n"
            f"Expected: {EXPECTED_COLUMNS}\n"
            f"Got:      {df.columns.tolist()}"
        )

    ecosystems = set(df["Ecosystem/Croptype"].dropna().unique())
    if ecosystems != EXPECTED_ECOSYSTEMS:
        raise ValueError(
            f"Unexpected ecosystems in {filepath.name}: {ecosystems}. "
            f"Expected exactly {EXPECTED_ECOSYSTEMS}."
        )

    non_province = df[
        ~df["Geolocation"].str.startswith("....", na=False)
    ]["Geolocation"].unique().tolist()
    if non_province:
        raise ValueError(
            f"Non-province rows found in {filepath.name}: {non_province}"
        )

    return df


def load_raw_data(
    production_path: Path = PRODUCTION_FILE,
    area_path: Path = AREA_FILE,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load and cross-validate raw PSA palay production and area harvested tables."""
    df_prod = _read_psa_csv(production_path)
    df_area = _read_psa_csv(area_path)

    if len(df_prod) != len(df_area):
        raise ValueError(
            f"Row count mismatch: production has {len(df_prod)} rows, "
            f"area has {len(df_area)} rows."
        )

    keys_match = (
        df_prod[["Ecosystem/Croptype", "Geolocation"]].values
        == df_area[["Ecosystem/Croptype", "Geolocation"]].values
    ).all()
    if not keys_match:
        raise ValueError(
            "Key alignment mismatch between production and area files "
            "(Ecosystem/Croptype and Geolocation order do not match)."
        )

    return df_prod, df_area


if __name__ == "__main__":
    prod, area = load_raw_data()
    print(f"Loaded production: {prod.shape[0]} rows x {prod.shape[1]} cols")
    print(f"Loaded area:       {area.shape[0]} rows x {area.shape[1]} cols")
    print(f"Provinces count:   {prod['Geolocation'].nunique()}")