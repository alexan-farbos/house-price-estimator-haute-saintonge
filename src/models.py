"""Models that are not built into scikit-learn."""

import pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin, clone


class CommunePricePerM2(RegressorMixin, BaseEstimator):
    """Baseline: median price per m2 of the commune x living area.

    Communes with too few training sales use the median price per m2 of all sales.
    """

    def __init__(self, min_sales: int = 10):
        self.min_sales = min_sales

    def fit(self, X: pd.DataFrame, y: pd.Series):
        price_m2 = pd.Series(y.to_numpy() / X["living_area"].to_numpy(), index=X.index)
        stats = price_m2.groupby(X["code_commune"]).agg(["median", "count"])
        self.commune_price_m2_ = stats.loc[stats["count"] >= self.min_sales, "median"].to_dict()
        self.global_price_m2_ = price_m2.median()
        return self

    def predict(self, X: pd.DataFrame):
        price_m2 = X["code_commune"].map(self.commune_price_m2_).fillna(self.global_price_m2_)
        return (price_m2 * X["living_area"]).to_numpy()


class PerM2Regressor(RegressorMixin, BaseEstimator):
    """Wraps a model so that it learns the price per m2, then multiplies by the living area."""

    def __init__(self, model):
        self.model = model

    def fit(self, X: pd.DataFrame, y: pd.Series):
        self.model_ = clone(self.model).fit(X, y / X["living_area"])
        return self

    def predict(self, X: pd.DataFrame):
        return self.model_.predict(X) * X["living_area"].to_numpy()
