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
    """Helper to build a minimal valid PSA-formatted wide DataFrame."""
    if rows is None:
        values_by_year = values_by_year or {}
        rows = [
            (
                "Irrigated Palay",
                "....Abra",
                {
                    col: values_by_year.get(col, ["100.0", "50.0"])[0]
                    for col in EXPECTED_COLUMNS[2:]
                },
            ),
            (
                "Rainfed Palay",
                "....Abra",
                {
                    col: values_by_year.get(col, ["100.0", "50.0"])[1]
                    for col in EXPECTED_COLUMNS[2:]
                },
            ),
        ]

    records = []
    for eco, geo, year_vals in rows:
        row = {"Ecosystem/Croptype": eco, "Geolocation": geo}
        for col in EXPECTED_COLUMNS[2:]:
            row[col] = year_vals.get(col, "100.0")
        records.append(row)
    return pd.DataFrame(records, columns=EXPECTED_COLUMNS)


def test_load_raw_data_validates_fixture_schema_and_alignment(tmp_path):
    """Test loader against hand-built semicolon-delimited PSA CSV fixtures."""
    prod_file = tmp_path / "prod.csv"
    area_file = tmp_path / "area.csv"

    header_lines = '"Title"\n\n'
    wide_df = _make_sample_wide_df()
    csv_body = wide_df.to_csv(sep=";", index=False, quoting=1)

    prod_file.write_text(header_lines + csv_body, encoding="utf-8")
    area_file.write_text(header_lines + csv_body, encoding="utf-8")

    df_prod, df_area = load_raw_data(production_path=prod_file, area_path=area_file)
    assert df_prod.shape == (2, 12)
    assert df_area.shape == (2, 12)
    assert df_prod.columns.tolist() == EXPECTED_COLUMNS


def test_clean_and_merge_collapses_psa_footnote_splits():
    """Verify 'a/' / 'b/' suffixes are stripped and split provincial rows are summed."""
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

    panel = clean_and_merge(df_prod=df_prod, df_area=df_area, save_path=None)

    assert set(panel["province"]) == {"Negros Occidental"}
    assert len(panel) == 20  # 2 ecosystems x 10 years, no duplicate province keys

    irr_2023 = panel[
        (panel["year"] == 2023) & (panel["ecosystem"] == "Irrigated")
    ].iloc[0]
    irr_2024 = panel[
        (panel["year"] == 2024) & (panel["ecosystem"] == "Irrigated")
    ].iloc[0]
    assert irr_2023["production_mt"] == pytest.approx(300.0)
    assert irr_2024["production_mt"] == pytest.approx(320.0)


def test_clean_and_merge_strips_dots_and_handles_missing():
    df_prod = _make_sample_wide_df(values_by_year={"2016 Annual": ["450.0", ".."]})
    df_area = _make_sample_wide_df(values_by_year={"2016 Annual": ["100.0", ".."]})

    panel = clean_and_merge(df_prod=df_prod, df_area=df_area, save_path=None)

    assert len(panel) == 20
    row_2016_irr = panel[
        (panel["year"] == 2016) & (panel["ecosystem"] == "Irrigated")
    ].iloc[0]
    row_2016_rain = panel[
        (panel["year"] == 2016) & (panel["ecosystem"] == "Rainfed")
    ].iloc[0]

    assert row_2016_irr["production_mt"] == pytest.approx(450.0)
    assert np.isnan(row_2016_rain["production_mt"])


def test_compute_yields_guards_zero_area():
    sample = pd.DataFrame(
        {
            "province": ["Abra", "Abra", "Abra"],
            "ecosystem": ["Irrigated", "Rainfed", "Irrigated"],
            "year": [2016, 2016, 2017],
            "production_mt": [450.0, 200.0, 100.0],
            "area_ha": [100.0, 100.0, 0.0],
        }
    )
    out = compute_yields(sample)
    assert out.loc[0, "yield_mt_ha"] == pytest.approx(4.5)
    assert out.loc[1, "yield_mt_ha"] == pytest.approx(2.0)
    assert np.isnan(out.loc[2, "yield_mt_ha"])


def test_compute_yield_gaps_calculation():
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