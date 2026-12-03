"""Feature preparation: what the model sees, and how each column is transformed.

The transformations that learn from data (median, scaling, list of communes) live in a
scikit-learn ColumnTransformer, so they are fitted on the training set only.
"""

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

TARGET = "price"

BASE_NUMERIC_FEATURES = [
    "living_area",
    "rooms",
    "outbuildings",
    "garden_m2",
    "agricultural_m2",
    "longitude",
    "latitude",
    "years_since_2021",
]
LOCATION_FEATURES = ["dist_nearest_town_km", "dist_bordeaux_km"]
CATEGORICAL_FEATURES = ["code_commune"]
FEATURES = BASE_NUMERIC_FEATURES + LOCATION_FEATURES + CATEGORICAL_FEATURES

# Communes with fewer training sales are grouped into one "rare commune" category.
MIN_SALES_PER_COMMUNE = 10

# Town centres approximated by the median coordinates of DVF buildings in each commune.
MARKET_TOWNS = {
    "Jonzac": (45.445, -0.436),
    "Pons": (45.580, -0.546),
    "Montendre": (45.286, -0.401),
    "Montguyon": (45.216, -0.179),
    "Saint-Genis-de-Saintonge": (45.480, -0.570),
    "Mirambeau": (45.370, -0.569),
    "Archiac": (45.522, -0.301),
    "Montlieu-la-Garde": (45.245, -0.261),
    "Saint-Aigulin": (45.158, -0.017),
}
BORDEAUX = (44.838, -0.579)


def distance_km(lat, lon, point: tuple[float, float]):
    """Great-circle (haversine) distance between coordinates and a fixed point."""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat, lon, point[0], point[1]))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 6371 * 2 * np.arcsin(np.sqrt(a))


def add_features(houses: pd.DataFrame) -> pd.DataFrame:
    """Derived columns computed row by row, with no statistics on the data (no leakage)."""
    houses = houses.copy()
    houses["date"] = pd.to_datetime(houses["date"])
    houses["years_since_2021"] = (houses["date"] - pd.Timestamp("2021-01-01")).dt.days / 365.25
    houses["code_commune"] = houses["code_commune"].astype(str)

    lat, lon = houses["latitude"], houses["longitude"]
    town_distances = pd.concat(
        [distance_km(lat, lon, centre) for centre in MARKET_TOWNS.values()], axis=1
    )
    houses["dist_nearest_town_km"] = town_distances.min(axis=1, skipna=False)
    houses["dist_bordeaux_km"] = distance_km(lat, lon, BORDEAUX)
    return houses


def make_preprocessor(numeric_features: list[str] = BASE_NUMERIC_FEATURES) -> ColumnTransformer:
    numeric = make_pipeline(SimpleImputer(strategy="median"), StandardScaler())
    categorical = OneHotEncoder(
        handle_unknown="infrequent_if_exist", min_frequency=MIN_SALES_PER_COMMUNE, sparse_output=False
    )
    return ColumnTransformer([
        ("numeric", numeric, numeric_features),
        ("commune", categorical, CATEGORICAL_FEATURES),
    ])
