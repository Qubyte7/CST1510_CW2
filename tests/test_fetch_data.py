"""
tests/test_fetch_data.py
Unit tests for data extraction and cleaning functions in fetch_data.py
"""

import pandas as pd
import pytest

from fetch_data import make_table, tidy_data


@pytest.fixture
def sample_geojson():
    """A realistic mock sample of USGS GeoJSON with one valid feature and one invalid feature."""
    return {
        "features": [
            {
                "id": "us1000abc",
                "geometry": {
                    "coordinates": [-117.5, 35.7, 8.2]
                },
                "properties": {
                    "mag": 4.5,
                    "time": 1712345678000,
                    "place": "10km NE of Ridgecrest, CA",
                    "alert": "green",
                    "tsunami": 0,
                    "sig": 312,
                    "nst": 42,
                    "magType": "ml"
                }
            },
            {
                # Invalid row: missing 'place' (location), which is in MUST_HAVE
                "id": "us1000bad",
                "geometry": {
                    "coordinates": [-118.0, 34.0, 10.0]
                },
                "properties": {
                    "mag": 3.1,
                    "time": 1712345689000,
                    "place": None,
                    "alert": None,
                    "tsunami": 0,
                    "sig": 150,
                    "nst": 20,
                    "magType": "ml"
                }
            }
        ]
    }


def test_make_table_flattens_geojson(sample_geojson):
    """Verify that make_table unpacks nested features into dataframe columns."""
    df = make_table(sample_geojson, "features")
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    # Verify nested JSON fields are flattened with underscores
    assert "properties_mag" in df.columns
    assert "geometry_coordinates" in df.columns


def test_tidy_data_renames_columns(sample_geojson):
    """Verify tidy_data renames properties_* to clean column names."""
    raw_df = make_table(sample_geojson, "features")
    clean_df = tidy_data(raw_df)

    assert "location" in clean_df.columns
    assert "mag" in clean_df.columns
    assert "properties_place" not in clean_df.columns


def test_tidy_data_drops_missing_must_have(sample_geojson):
    """Verify tidy_data removes rows missing required fields like location."""
    raw_df = make_table(sample_geojson, "features")
    clean_df = tidy_data(raw_df)

    # Started with 2 rows, but the second row had place=None, so it must be dropped
    assert len(clean_df) == 1
    assert clean_df.iloc[0]["id"] == "us1000abc"