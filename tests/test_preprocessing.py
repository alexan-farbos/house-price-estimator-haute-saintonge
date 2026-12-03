import pandas as pd

from preprocessing import build_house_sales, clean, split_by_date


def dvf_rows(rows):
    defaults = {"nature_mutation": "Vente", "date_mutation": pd.Timestamp("2023-06-01"), "valeur_fonciere": 200_000,
                "code_commune": "17197", "nom_commune": "Jonzac", "longitude": -0.43, "latitude": 45.44}
    return pd.DataFrame([{**defaults, **row} for row in rows])


def test_house_repeated_per_land_type_is_counted_once():
    # Same layout as DVF: one row per (building x land type) of the parcel.
    raw = dvf_rows([
        {"id_mutation": "A", "id_parcelle": "P1", "type_local": "Maison", "surface_reelle_bati": 119,
         "nombre_pieces_principales": 7, "nature_culture": "sols", "surface_terrain": 600},
        {"id_mutation": "A", "id_parcelle": "P1", "type_local": "Maison", "surface_reelle_bati": 119,
         "nombre_pieces_principales": 7, "nature_culture": "terrains d'agrément", "surface_terrain": 1636},
        {"id_mutation": "A", "id_parcelle": "P2", "type_local": None, "surface_reelle_bati": None,
         "nombre_pieces_principales": None, "nature_culture": "terres", "surface_terrain": 2683},
    ])
    houses = build_house_sales(raw)

    assert len(houses) == 1
    sale = houses.loc["A"]
    assert sale["living_area"] == 119
    assert sale["garden_m2"] == 600 + 1636
    assert sale["agricultural_m2"] == 2683


def test_sales_with_two_houses_or_an_apartment_are_excluded():
    raw = dvf_rows([
        {"id_mutation": "B", "id_parcelle": "P1", "type_local": "Maison", "surface_reelle_bati": 90,
         "nombre_pieces_principales": 4, "nature_culture": "sols", "surface_terrain": 500},
        {"id_mutation": "B", "id_parcelle": "P2", "type_local": "Maison", "surface_reelle_bati": 70,
         "nombre_pieces_principales": 3, "nature_culture": "sols", "surface_terrain": 400},
        {"id_mutation": "C", "id_parcelle": "P3", "type_local": "Maison", "surface_reelle_bati": 90,
         "nombre_pieces_principales": 4, "nature_culture": "sols", "surface_terrain": 500},
        {"id_mutation": "C", "id_parcelle": "P3", "type_local": "Appartement", "surface_reelle_bati": 40,
         "nombre_pieces_principales": 2, "nature_culture": "sols", "surface_terrain": 500},
    ])
    assert build_house_sales(raw).empty


def test_clean_removes_symbolic_prices_and_farms():
    houses = pd.DataFrame({
        "price": [150_000, 1, 150_000, 150_000],
        "living_area": [100, 100, 100, 100],
        "rooms": [4, 4, 0, 4],
        "agricultural_m2": [0, 0, 0, 50_000],
    }, index=["ok", "symbolic", "no_room", "farm"])
    assert list(clean(houses, verbose=False).index) == ["ok"]


def test_split_by_date_keeps_2025_for_test():
    houses = pd.DataFrame({"date": pd.to_datetime(["2024-12-31", "2025-01-01"])}, index=["old", "new"])
    train, test = split_by_date(houses)
    assert list(train.index) == ["old"]
    assert list(test.index) == ["new"]
