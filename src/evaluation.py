"""Error metrics and cross-validation shared by every model."""

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.model_selection import KFold

USEFULNESS_THRESHOLD = 0.15


def regression_report(y_true, y_pred) -> dict:
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    pct_error = np.abs(y_pred - y_true) / y_true
    return {
        "MAE (EUR)": np.mean(np.abs(y_pred - y_true)),
        "MAPE (%)": 100 * np.mean(pct_error),
        "Median APE (%)": 100 * np.median(pct_error),
        f"Within ±{USEFULNESS_THRESHOLD:.0%} (%)": 100 * np.mean(pct_error <= USEFULNESS_THRESHOLD),
    }


def cross_validate(model, X: pd.DataFrame, y: pd.Series, n_splits: int = 5, seed: int = 42) -> pd.DataFrame:
    """Fit a fresh copy of the model on each training fold and score it on the held-out fold."""
    folds = KFold(n_splits=n_splits, shuffle=True, random_state=seed)
    scores = []
    for train_idx, valid_idx in folds.split(X):
        fold_model = clone(model).fit(X.iloc[train_idx], y.iloc[train_idx])
        scores.append(regression_report(y.iloc[valid_idx], fold_model.predict(X.iloc[valid_idx])))
    return pd.DataFrame(scores)


def summarize(cv_scores: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """One row per model: mean ± standard deviation over the folds."""
    rows = {}
    for name, scores in cv_scores.items():
        rows[name] = {
            col: f"{scores[col].mean():,.1f} ± {scores[col].std():,.1f}" for col in scores.columns
        }
    return pd.DataFrame(rows).T


def median_ape(y_true, y_pred) -> float:
    return float(np.median(np.abs(np.asarray(y_pred) - np.asarray(y_true)) / np.asarray(y_true)))
