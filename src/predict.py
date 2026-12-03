"""Turn the inputs of the app into an estimate, a price range and its main drivers."""

from pathlib import Path

import joblib
import pandas as pd

from features import FEATURES, add_features

MODEL_FILE = Path(__file__).resolve().parents[1] / "models" / "model.joblib"

# Position within the range of observed outcomes, as quantiles of true / predicted price.
# Assumption: the condition of the house explains part of the gap between similar houses.
CONDITIONS = {
    "To renovate": (0.10, 0.25, 0.40),
    "Standard": (0.25, 0.50, 0.75),
    "Renovated": (0.60, 0.75, 0.90),
}
UNKNOWN_CONDITION = (0.10, 0.50, 0.90)

DRIVERS = {
    "living_area": "Living area",
    "rooms": "Rooms",
    "garden_m2": "Garden",
    "agricultural_m2": "Other land",
    "outbuildings": "Outbuildings",
}


def load_bundle(path: Path = MODEL_FILE) -> dict:
    return joblib.load(path)


def make_house(
    bundle: dict,
    code_commune: str,
    living_area: float,
    rooms: int,
    garden_m2: float,
    agricultural_m2: float,
    outbuildings: int,
) -> pd.DataFrame:
    """One-row table with the same columns as the training data, priced at the latest known market."""
    commune = bundle["communes"].loc[code_commune]
    house = pd.DataFrame([{
        "date": bundle["trained_until"],
        "code_commune": code_commune,
        "latitude": commune["latitude"],
        "longitude": commune["longitude"],
        "living_area": living_area,
        "rooms": rooms,
        "garden_m2": garden_m2,
        "agricultural_m2": agricultural_m2,
        "outbuildings": outbuildings,
    }])
    return add_features(house)


def estimate(bundle: dict, house: pd.DataFrame) -> float:
    return float(bundle["model"].predict(house[FEATURES])[0])


def price_range(bundle: dict, price: float, condition: str | None = None) -> tuple[float, float, float]:
    """Low, likely and high price; without a condition, the range covers 8 houses out of 10."""
    low, mid, high = CONDITIONS.get(condition, UNKNOWN_CONDITION)
    q = bundle["ratio_quantiles"]
    return price * q[low], price * q[mid], price * q[high]


def drivers(bundle: dict, house: pd.DataFrame) -> pd.Series:
    """Effect of each characteristic: estimate minus the estimate with a typical value instead."""
    price = estimate(bundle, house)
    effects = {}
    for column, label in DRIVERS.items():
        typical = house.copy()
        typical[column] = bundle["typical_house"][column]
        effects[label] = price - estimate(bundle, typical)
    return pd.Series(effects).sort_values(key=abs, ascending=False)
