import numpy as np
import pandas as pd
import pytest

from src.load import load_raw_data, EXPECTED_COLUMNS
from src.clean import clean_and_merge
from src.analyse import compute_yields, compute_yield_gaps


def _make_sample_wide_df(values_by_year: dict[str, list[str]]) -> pd.DataFrame:
    """Helper to build a minimal valid PSA-formatted wide DataFrame."""
    base = {
        "Ecosystem/Croptype": ["Irrigated Palay", "Rainfed Palay"],
        "Geolocation": ["....Abra", "....Abra"],
    }
    for col in EXPECTED_COLUMNS[2:]:
        base[col] = values_by_year.get(col, ["100.0", "50.0"])
    return pd.DataFrame(base)


def test_raw_data_schema_and_alignment():
    df_prod, df_area = load_raw_data()
    assert df_prod.shape == (182, 12)
    assert df_area.shape == (182, 12)
    assert df_prod.columns.tolist() == EXPECTED_COLUMNS
    assert df_area.columns.tolist() == EXPECTED_COLUMNS


def test_clean_and_merge_strips_dots_and_handles_missing():
    df_prod = _make_sample_wide_df({"2016 Annual": ["450.0", ".."]})
    df_area = _make_sample_wide_df({"2016 Annual": ["100.0", ".."]})

    panel = clean_and_merge(df_prod=df_prod, df_area=df_area, save_path=None)

    assert len(panel) == 20  # 2 ecosystems x 10 years
    assert set(panel["province"]) == {"Abra"}
    assert set(panel["ecosystem"]) == {"Irrigated", "Rainfed"}

    row_2016_irr = panel[(panel["year"] == 2016) & (panel["ecosystem"] == "Irrigated")].iloc[0]
    row_2016_rain = panel[(panel["year"] == 2016) & (panel["ecosystem"] == "Rainfed")].iloc[0]

    assert row_2016_irr["production_mt"] == pytest.approx(450.0)
    assert row_2016_irr["area_ha"] == pytest.approx(100.0)
    assert np.isnan(row_2016_rain["production_mt"])
    assert np.isnan(row_2016_rain["area_ha"])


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