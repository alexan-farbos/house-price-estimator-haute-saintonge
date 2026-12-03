"""Train the final model on all training sales and save it with its calibrated price range.

Settings come from the tuning in notebooks/03_tuning_and_test.ipynb.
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
TRAIN_FILE = ROOT / "data" / "processed" / "train.csv"
MODEL_FILE = ROOT / "models" / "model.joblib"

BEST_PARAMS = {
    "learning_rate": 0.05,
    "max_iter": 800,
    "max_leaf_nodes": 7,
    "min_samples_leaf": 20,
    "l2_regularization": 1.0,
}
RANGE_QUANTILES = (0.10, 0.90)


def make_model():
    return make_pipeline(
        make_preprocessor(BASE_NUMERIC_FEATURES + LOCATION_FEATURES),
        HistGradientBoostingRegressor(loss="absolute_error", random_state=42, **BEST_PARAMS),
    )


def calibrate_range(model, X: pd.DataFrame, y: pd.Series) -> tuple[float, float]:
    """Ratios true / predicted price on out-of-fold predictions, so the range reflects unseen houses."""
    oof_pred = cross_val_predict(model, X, y, cv=KFold(n_splits=5, shuffle=True, random_state=42))
    low, high = (y / oof_pred).quantile(list(RANGE_QUANTILES))
    return float(low), float(high)


def main() -> None:
    train = add_features(pd.read_csv(TRAIN_FILE, dtype={"code_commune": str}))
    X, y = train[FEATURES], train[TARGET]

    model = make_model()
    price_range = calibrate_range(model, X, y)
    model.fit(X, y)

    MODEL_FILE.parent.mkdir(exist_ok=True)
    joblib.dump({"model": model, "range": price_range}, MODEL_FILE)
    print(f"Range: {price_range[0]:.2f} x to {price_range[1]:.2f} x the estimate")
    print(f"Saved to {MODEL_FILE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
