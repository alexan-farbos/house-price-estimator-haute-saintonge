"""Feature preparation: what the model sees, and how each column is transformed.

The transformations that learn from data (median, scaling, list of communes) live in a
scikit-learn ColumnTransformer, so they are fitted on the training set only.
"""

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

TARGET = "price"

NUMERIC_FEATURES = [
    "living_area",
    "rooms",
    "outbuildings",
    "garden_m2",
    "agricultural_m2",
    "longitude",
    "latitude",
    "years_since_2021",
]
CATEGORICAL_FEATURES = ["code_commune"]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES

# Communes with fewer training sales are grouped into one "rare commune" category.
MIN_SALES_PER_COMMUNE = 10


def add_features(houses: pd.DataFrame) -> pd.DataFrame:
    """Derived columns computed row by row, with no statistics on the data (no leakage)."""
    houses = houses.copy()
    houses["date"] = pd.to_datetime(houses["date"])
    houses["years_since_2021"] = (houses["date"] - pd.Timestamp("2021-01-01")).dt.days / 365.25
    houses["code_commune"] = houses["code_commune"].astype(str)
    return houses


def make_preprocessor() -> ColumnTransformer:
    numeric = make_pipeline(SimpleImputer(strategy="median"), StandardScaler())
    categorical = OneHotEncoder(
        handle_unknown="infrequent_if_exist", min_frequency=MIN_SALES_PER_COMMUNE, sparse_output=False
    )
    return ColumnTransformer([
        ("numeric", numeric, NUMERIC_FEATURES),
        ("commune", categorical, CATEGORICAL_FEATURES),
    ])
