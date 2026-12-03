"""Train the model used by the app and save it with everything the app needs.

The model was evaluated once on the 2025 test set (notebooks/03_tuning_and_test.ipynb).
Now that every choice is frozen, the app model is refitted on all sales (2021-2025),
so that it knows the most recent prices. The settings come from the tuning.

Usage: python src/train.py
"""

from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.pipeline import make_pipeline

from features import BASE_NUMERIC_FEATURES, FEATURES, LOCATION_FEATURES, TARGET, add_features, make_preprocessor

ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = ROOT / "data" / "processed"
MODEL_FILE = ROOT / "models" / "model.joblib"

BEST_PARAMS = {
    "learning_rate": 0.05,
    "max_iter": 800,
    "max_leaf_nodes": 7,
    "min_samples_leaf": 20,
    "l2_regularization": 1.0,
}
RATIO_QUANTILES = [0.10, 0.25, 0.40, 0.50, 0.60, 0.75, 0.90]


def make_model():
    return make_pipeline(
        make_preprocessor(BASE_NUMERIC_FEATURES + LOCATION_FEATURES),
        HistGradientBoostingRegressor(loss="absolute_error", random_state=42, **BEST_PARAMS),
    )


def load_sales(*names: str) -> pd.DataFrame:
    frames = [pd.read_csv(PROCESSED_DIR / f"{name}.csv", dtype={"code_commune": str}) for name in names]
    return add_features(pd.concat(frames, ignore_index=True))


def ratio_quantiles(model, X: pd.DataFrame, y: pd.Series) -> dict[float, float]:
    """Quantiles of true / predicted price, on out-of-fold predictions so they reflect unseen houses."""
    oof_pred = cross_val_predict(model, X, y, cv=KFold(n_splits=5, shuffle=True, random_state=42))
    return (y / oof_pred).quantile(RATIO_QUANTILES).to_dict()


def commune_reference(houses: pd.DataFrame) -> pd.DataFrame:
    """Name, typical coordinates and number of sales of each commune, used by the app."""
    return (
        houses.groupby("code_commune")
        .agg(
            nom_commune=("nom_commune", "first"),
            latitude=("latitude", "median"),
            longitude=("longitude", "median"),
            sales=("price", "size"),
        )
        .sort_values("nom_commune")
    )


def main() -> None:
    houses = load_sales("train", "test")
    X, y = houses[FEATURES], houses[TARGET]

    model = make_model()
    quantiles = ratio_quantiles(model, X, y)
    model.fit(X, y)

    MODEL_FILE.parent.mkdir(exist_ok=True)
    joblib.dump(
        {
            "model": model,
            "ratio_quantiles": quantiles,
            "communes": commune_reference(houses),
            "typical_house": houses[BASE_NUMERIC_FEATURES].median().to_dict(),
            "trained_until": houses["date"].max().strftime("%Y-%m-%d"),
        },
        MODEL_FILE,
    )
    print(f"Trained on {len(houses)} sales up to {houses['date'].max():%Y-%m-%d}")
    print(f"80 % range: {quantiles[0.10]:.2f} x to {quantiles[0.90]:.2f} x the estimate")
    print(f"Saved to {MODEL_FILE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
