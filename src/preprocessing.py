"""Turn raw DVF rows into one clean row per house sale, then split it by date.

Usage: python src/preprocessing.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "dvf_haute_saintonge.csv"
PROCESSED_DIR = ROOT / "data" / "processed"

GARDEN_LAND = ["sols", "jardins", "terrains d'agrément"]
COMMERCIAL = "Local industriel. commercial ou assimilé"

# Cleaning thresholds, justified in the README (step 3).
MIN_PRICE_PER_M2 = 100
MAX_AGRICULTURAL_M2 = 20_000
TEST_START = "2025-01-01"


def load_raw(path: Path = RAW_FILE) -> pd.DataFrame:
    return pd.read_csv(
        path,
        dtype={"code_commune": str, "code_postal": str},
        parse_dates=["date_mutation"],
        low_memory=False,
    )


def build_house_sales(raw: pd.DataFrame) -> pd.DataFrame:
    """One row per market sale containing exactly one house and no apartment or commercial unit.

    DVF repeats a building once per land type of its parcel, so buildings and land
    are de-duplicated before counting or summing.
    """
    sales = raw[raw["nature_mutation"] == "Vente"]

    buildings = sales.dropna(subset=["type_local"]).drop_duplicates(
        ["id_mutation", "id_parcelle", "type_local", "surface_reelle_bati", "nombre_pieces_principales"]
    )
    n_buildings = pd.crosstab(buildings["id_mutation"], buildings["type_local"])
    for col in ["Maison", "Appartement", "Dépendance", COMMERCIAL]:
        if col not in n_buildings:
            n_buildings[col] = 0

    land = sales.dropna(subset=["nature_culture"]).drop_duplicates(
        ["id_mutation", "id_parcelle", "nature_culture", "surface_terrain"]
    )
    land = land.assign(
        land_type=land["nature_culture"].isin(GARDEN_LAND).map({True: "garden_m2", False: "agricultural_m2"})
    )
    land_by_sale = land.pivot_table(
        index="id_mutation", columns="land_type", values="surface_terrain", aggfunc="sum", fill_value=0
    )

    single_house = n_buildings[
        (n_buildings["Maison"] == 1) & (n_buildings["Appartement"] == 0) & (n_buildings[COMMERCIAL] == 0)
    ]

    house_rows = sales[
        sales["id_mutation"].isin(single_house.index) & (sales["type_local"] == "Maison")
    ].drop_duplicates("id_mutation")

    houses = (
        house_rows.set_index("id_mutation")[
            ["date_mutation", "valeur_fonciere", "code_commune", "nom_commune",
             "surface_reelle_bati", "nombre_pieces_principales", "longitude", "latitude"]
        ]
        .rename(columns={
            "date_mutation": "date",
            "valeur_fonciere": "price",
            "surface_reelle_bati": "living_area",
            "nombre_pieces_principales": "rooms",
        })
        .join(single_house["Dépendance"].rename("outbuildings"))
        .join(land_by_sale)
    )
    for col in ["garden_m2", "agricultural_m2"]:
        houses[col] = houses[col].fillna(0) if col in houses else 0

    return houses.rename_axis("sale_id").sort_values("date")


def clean(houses: pd.DataFrame, verbose: bool = True) -> pd.DataFrame:
    """Remove sales that do not reflect a normal house market price."""
    rules = {
        "missing price": houses["price"].isna(),
        "no main room (data error)": houses["rooms"] < 1,
        f"price below {MIN_PRICE_PER_M2} EUR/m2 (symbolic price)": houses["price"] / houses["living_area"] < MIN_PRICE_PER_M2,
        f"agricultural land above {MAX_AGRICULTURAL_M2:,} m2 (farm, not a house)": houses["agricultural_m2"] > MAX_AGRICULTURAL_M2,
    }

    keep = pd.Series(True, index=houses.index)
    for name, to_drop in rules.items():
        newly_dropped = to_drop & keep
        if verbose:
            print(f"- {name}: {newly_dropped.sum()} removed")
        keep &= ~to_drop

    if verbose:
        print(f"Kept {keep.sum()} of {len(houses)} house sales")
    return houses[keep]


def split_by_date(houses: pd.DataFrame, test_start: str = TEST_START) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Train on older sales, test on the most recent ones, as in real use."""
    is_test = houses["date"] >= test_start
    return houses[~is_test], houses[is_test]


def main() -> None:
    houses = clean(build_house_sales(load_raw()))
    train, test = split_by_date(houses)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    train.to_csv(PROCESSED_DIR / "train.csv")
    test.to_csv(PROCESSED_DIR / "test.csv")

    print(f"Train: {len(train)} sales ({train['date'].min():%Y-%m-%d} to {train['date'].max():%Y-%m-%d})")
    print(f"Test:  {len(test)} sales ({test['date'].min():%Y-%m-%d} to {test['date'].max():%Y-%m-%d})")


if __name__ == "__main__":
    main()
