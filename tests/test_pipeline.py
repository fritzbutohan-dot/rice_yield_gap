import numpy as np
import pandas as pd
import pytest

from src.load import load_raw_data, EXPECTED_COLUMNS
from src.clean import clean_and_merge
from src.analyse import compute_yields, compute_yield_gaps


def _make_sample_wide_df(
    rows: list[tuple[str, str, dict[str, str]]] | None = None,
    values_by_year: dict[str, list[str]] | None = None,
) -> pd.DataFrame:
    """Build a minimal valid PSA-formatted wide DataFrame."""
    if rows is None:
        values_by_year = values_by_year or {}

        rows = [
            (
                "Irrigated Palay",
                "....Abra",
                {
                    col: values_by_year.get(
                        col,
                        ["100.0", "50.0"],
                    )[0]
                    for col in EXPECTED_COLUMNS[2:]
                },
            ),
            (
                "Rainfed Palay",
                "....Abra",
                {
                    col: values_by_year.get(
                        col,
                        ["100.0", "50.0"],
                    )[1]
                    for col in EXPECTED_COLUMNS[2:]
                },
            ),
        ]

    records = []

    for ecosystem, geolocation, year_values in rows:
        row = {
            "Ecosystem/Croptype": ecosystem,
            "Geolocation": geolocation,
        }

        for col in EXPECTED_COLUMNS[2:]:
            row[col] = year_values.get(col, "100.0")

        records.append(row)

    return pd.DataFrame(records, columns=EXPECTED_COLUMNS)


def _write_psa_fixture(df: pd.DataFrame, filepath):
    """Write a DataFrame using the expected PSA CSV format."""
    header_lines = '"Title"\n\n'
    csv_body = df.to_csv(
        sep=";",
        index=False,
        quoting=1,
    )

    filepath.write_text(
        header_lines + csv_body,
        encoding="utf-8",
    )


def test_load_raw_data_validates_fixture_schema_and_alignment(tmp_path):
    """Test loading valid PSA-formatted production and area files."""
    prod_file = tmp_path / "prod.csv"
    area_file = tmp_path / "area.csv"

    wide_df = _make_sample_wide_df()

    _write_psa_fixture(wide_df, prod_file)
    _write_psa_fixture(wide_df, area_file)

    df_prod, df_area = load_raw_data(
        production_path=prod_file,
        area_path=area_file,
    )

    assert df_prod.shape == (2, 12)
    assert df_area.shape == (2, 12)
    assert df_prod.columns.tolist() == EXPECTED_COLUMNS


def test_load_raw_data_raises_when_file_is_missing(tmp_path):
    """Check that the loader raises an error for a missing raw file."""
    missing_file = tmp_path / "missing.csv"
    area_file = tmp_path / "area.csv"

    with pytest.raises(FileNotFoundError):
        load_raw_data(
            production_path=missing_file,
            area_path=area_file,
        )


def test_load_raw_data_rejects_unexpected_ecosystem(tmp_path):
    """Check that unexpected ecosystem names are rejected."""
    prod_file = tmp_path / "prod.csv"
    area_file = tmp_path / "area.csv"

    wide_df = _make_sample_wide_df()
    wide_df.loc[0, "Ecosystem/Croptype"] = "Unknown Palay"

    _write_psa_fixture(wide_df, prod_file)
    _write_psa_fixture(_make_sample_wide_df(), area_file)

    with pytest.raises(ValueError, match="Unexpected ecosystems"):
        load_raw_data(
            production_path=prod_file,
            area_path=area_file,
        )


def test_clean_and_merge_collapses_psa_footnote_splits():
    """Verify that footnote-split reporting-unit records are combined."""
    rows = [
        (
            "Irrigated Palay",
            "....Negros Occidental",
            {"2023 Annual": "300.0", "2024 Annual": ".."},
        ),
        (
            "Irrigated Palay",
            "....Negros Occidental a/",
            {"2023 Annual": "..", "2024 Annual": "320.0"},
        ),
        (
            "Rainfed Palay",
            "....Negros Occidental",
            {"2023 Annual": "140.0", "2024 Annual": ".."},
        ),
        (
            "Rainfed Palay",
            "....Negros Occidental a/",
            {"2023 Annual": "..", "2024 Annual": "110.0"},
        ),
    ]

    df_prod = _make_sample_wide_df(rows=rows)
    df_area = _make_sample_wide_df(rows=rows)

    panel = clean_and_merge(
        df_prod=df_prod,
        df_area=df_area,
        save_path=None,
    )

    assert set(panel["province"]) == {"Negros Occidental"}

    # One reporting unit x two ecosystems x ten years.
    assert len(panel) == 20

    # Every reporting-unit, ecosystem, and year combination is unique.
    assert not panel.duplicated(
        subset=["province", "ecosystem", "year"]
    ).any()

    irr_2023 = panel[
        (panel["year"] == 2023)
        & (panel["ecosystem"] == "Irrigated")
    ].iloc[0]

    irr_2024 = panel[
        (panel["year"] == 2024)
        & (panel["ecosystem"] == "Irrigated")
    ].iloc[0]

    assert irr_2023["production_mt"] == pytest.approx(300.0)
    assert irr_2024["production_mt"] == pytest.approx(320.0)


def test_clean_and_merge_strips_dots_and_handles_missing():
    """Check name cleaning and missing-value handling."""
    df_prod = _make_sample_wide_df(
        values_by_year={"2016 Annual": ["450.0", ".."]}
    )

    df_area = _make_sample_wide_df(
        values_by_year={"2016 Annual": ["100.0", ".."]}
    )

    panel = clean_and_merge(
        df_prod=df_prod,
        df_area=df_area,
        save_path=None,
    )

    assert len(panel) == 20
    assert set(panel["province"]) == {"Abra"}

    row_2016_irr = panel[
        (panel["year"] == 2016)
        & (panel["ecosystem"] == "Irrigated")
    ].iloc[0]

    row_2016_rain = panel[
        (panel["year"] == 2016)
        & (panel["ecosystem"] == "Rainfed")
    ].iloc[0]

    assert row_2016_irr["production_mt"] == pytest.approx(450.0)
    assert np.isnan(row_2016_rain["production_mt"])


def test_clean_and_merge_rejects_negative_production():
    """Check that negative production values are rejected."""
    df_prod = _make_sample_wide_df(
        values_by_year={"2016 Annual": ["-10.0", "50.0"]}
    )

    df_area = _make_sample_wide_df()

    with pytest.raises(ValueError, match="Negative production"):
        clean_and_merge(
            df_prod=df_prod,
            df_area=df_area,
            save_path=None,
        )


def test_clean_and_merge_rejects_negative_area():
    """Check that negative harvested-area values are rejected."""
    df_prod = _make_sample_wide_df()

    df_area = _make_sample_wide_df(
        values_by_year={"2016 Annual": ["100.0", "-5.0"]}
    )

    with pytest.raises(ValueError, match="Negative harvested-area"):
        clean_and_merge(
            df_prod=df_prod,
            df_area=df_area,
            save_path=None,
        )


def test_clean_and_merge_detects_unmatched_keys():
    """Check that unmatched keys between production and area raise an error."""
    production = pd.DataFrame({
        "Ecosystem/Croptype": [
            "Irrigated Palay",
            "Irrigated Palay",
        ],
        "Geolocation": [
            "....Cebu",
            "....Bohol",
        ],
        "2016 Annual": [
            "100",
            "200",
        ],
    })

    area = pd.DataFrame({
        "Ecosystem/Croptype": [
            "Irrigated Palay",
        ],
        "Geolocation": [
            "....Cebu",
        ],
        "2016 Annual": [
            "25",
        ],
    })

    with pytest.raises(
        ValueError,
        match="unmatched keys",
    ):
        clean_and_merge(
            df_prod=production,
            df_area=area,
            save_path=None,
        )


def test_clean_and_merge_preserves_matching_rows():
    """Check that a valid merge preserves all matching keys without duplicates."""
    production = pd.DataFrame({
        "Ecosystem/Croptype": [
            "Irrigated Palay",
            "Irrigated Palay",
        ],
        "Geolocation": [
            "....Cebu",
            "....Bohol",
        ],
        "2016 Annual": [
            "100",
            "200",
        ],
    })

    area = pd.DataFrame({
        "Ecosystem/Croptype": [
            "Irrigated Palay",
            "Irrigated Palay",
        ],
        "Geolocation": [
            "....Cebu",
            "....Bohol",
        ],
        "2016 Annual": [
            "25",
            "50",
        ],
    })

    result = clean_and_merge(
        df_prod=production,
        df_area=area,
        save_path=None,
    )

    assert len(result) == 2
    assert not result.duplicated(
        ["province", "ecosystem", "year"]
    ).any()


def test_compute_yields_guards_zero_area():
    """Check that zero or negative area does not produce a yield."""
    sample = pd.DataFrame(
        {
            "province": ["Abra", "Abra", "Abra", "Abra"],
            "ecosystem": [
                "Irrigated",
                "Rainfed",
                "Irrigated",
                "Rainfed",
            ],
            "year": [2016, 2016, 2017, 2017],
            "production_mt": [450.0, 200.0, 100.0, 100.0],
            "area_ha": [100.0, 100.0, 0.0, -5.0],
        }
    )

    out = compute_yields(sample)

    assert out.loc[0, "yield_mt_ha"] == pytest.approx(4.5)
    assert out.loc[1, "yield_mt_ha"] == pytest.approx(2.0)
    assert np.isnan(out.loc[2, "yield_mt_ha"])
    assert np.isnan(out.loc[3, "yield_mt_ha"])


def test_compute_yields_retains_zero_production():
    """Check that zero production with positive area produces zero yield."""
    sample = pd.DataFrame(
        {
            "province": ["Abra"],
            "ecosystem": ["Rainfed"],
            "year": [2016],
            "production_mt": [0.0],
            "area_ha": [10.0],
        }
    )

    out = compute_yields(sample)

    assert out.loc[0, "yield_mt_ha"] == pytest.approx(0.0)


def test_compute_yield_gaps_calculation():
    """Check the irrigated-rainfed yield gap and percentage calculation."""
    yield_df = pd.DataFrame(
        {
            "province": ["Abra", "Abra"],
            "ecosystem": ["Irrigated", "Rainfed"],
            "year": [2016, 2016],
            "yield_mt_ha": [4.5, 2.0],
        }
    )

    gaps = compute_yield_gaps(yield_df)

    assert len(gaps) == 1
    assert gaps.loc[0, "yield_gap_mt_ha"] == pytest.approx(2.5)
    assert gaps.loc[0, "yield_gap_pct"] == pytest.approx(125.0)