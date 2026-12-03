"""Download DVF sales for Haute-Saintonge and save them as a single CSV file.

Source: DVF géolocalisées (Etalab), https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres-geolocalisees
Usage: python src/download_data.py
"""

from pathlib import Path

import pandas as pd
import requests

DEPARTMENT = "17"
YEARS = range(2021, 2026)
EPCI_NAME = "Haute-Saintonge"

DVF_URL = "https://files.data.gouv.fr/geo-dvf/latest/csv/{year}/departements/{department}.csv.gz"
GEO_API = "https://geo.api.gouv.fr"

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
OUTPUT_FILE = RAW_DIR / "dvf_haute_saintonge.csv"
COMMUNES_FILE = RAW_DIR / "communes_haute_saintonge.csv"


def get_communes(epci_name: str) -> pd.DataFrame:
    epcis = requests.get(f"{GEO_API}/epcis", params={"nom": epci_name}, timeout=30).json()
    if len(epcis) != 1:
        raise ValueError(f"Expected one EPCI named {epci_name!r}, found: {[e['nom'] for e in epcis]}")
    epci = epcis[0]
    print(f"EPCI: {epci['nom']} ({epci['code']})")

    communes = requests.get(
        f"{GEO_API}/epcis/{epci['code']}/communes", params={"fields": "code,nom"}, timeout=30
    ).json()
    return pd.DataFrame(communes).rename(columns={"code": "code_commune", "nom": "nom_commune"})


def download_year(year: int) -> Path | None:
    path = RAW_DIR / f"dvf_{DEPARTMENT}_{year}.csv.gz"
    if path.exists():
        return path

    response = requests.get(DVF_URL.format(year=year, department=DEPARTMENT), timeout=120)
    if response.status_code == 404:
        print(f"{year}: not available, skipped")
        return None
    response.raise_for_status()
    path.write_bytes(response.content)
    return path


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    communes = get_communes(EPCI_NAME)
    communes.to_csv(COMMUNES_FILE, index=False)
    print(f"{len(communes)} communes")

    frames = []
    for year in YEARS:
        path = download_year(year)
        if path is None:
            continue
        df = pd.read_csv(path, dtype={"code_commune": str, "code_postal": str}, low_memory=False)
        df = df[df["code_commune"].isin(communes["code_commune"])]
        n_houses = df.loc[df["type_local"] == "Maison", "id_mutation"].nunique()
        print(f"{year}: {len(df):>6} rows, {n_houses:>5} sales involving a house")
        frames.append(df)

    sales = pd.concat(frames, ignore_index=True)
    sales.to_csv(OUTPUT_FILE, index=False)
    print(f"Saved {len(sales)} rows to {OUTPUT_FILE.relative_to(RAW_DIR.parents[1])}")


if __name__ == "__main__":
    main()
