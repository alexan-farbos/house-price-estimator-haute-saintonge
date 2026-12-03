import pandas as pd
import pytest

from features import BORDEAUX, MARKET_TOWNS, add_features, distance_km


def test_distance_to_itself_is_zero():
    lat, lon = MARKET_TOWNS["Jonzac"]
    assert distance_km(lat, lon, MARKET_TOWNS["Jonzac"]) == pytest.approx(0)


def test_jonzac_to_bordeaux_is_about_70_km():
    lat, lon = MARKET_TOWNS["Jonzac"]
    assert distance_km(lat, lon, BORDEAUX) == pytest.approx(70, abs=10)


def test_add_features_creates_model_inputs():
    houses = pd.DataFrame({"date": ["2023-01-01"], "code_commune": [17197], "latitude": [45.44], "longitude": [-0.43]})
    result = add_features(houses)
    assert result.loc[0, "years_since_2021"] == pytest.approx(2, abs=0.01)
    assert result.loc[0, "code_commune"] == "17197"
    assert result.loc[0, "dist_nearest_town_km"] < 2
