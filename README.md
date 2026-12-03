# House Price Estimator, Haute-Saintonge (France)

> How much is a country house worth in rural Charente-Maritime? A machine learning model trained on 4,100 real sales, evaluated honestly, and deployed as a web app.

**[Try the app](https://haute-saintonge-house-price.streamlit.app)**

![Screenshot of the app](docs/app_screenshot.png)

**Key result:** on 2025 sales never seen during development, the model's typical error is **24.7 %** (rule of thumb: 28.6 %), and **1 house in 3** is estimated within ±15 %. The analysis shows why it cannot do much better with public data: the condition of the house is unknown.

## Context and objective

**Business question.** How much is a house in Haute-Saintonge worth? In this rural area of southern Charente-Maritime (around Jonzac and Montendre), sales are few and prices vary a lot from one village to the next, so reliable price references are hard to find.

**User and decision.** A private individual, seller or buyer, who wants a reliable order of magnitude before listing a house or making an offer. The tool supports two decisions: "At what price should I list my house?" and "Is this asking price reasonable?". It is not a professional appraisal.

**Target.** The sale price in euros (`valeur_fonciere` in DVF) of a single house, predicted from its characteristics: living area, number of rooms, garden and other land, outbuildings, location and sale date.

**Cost of an error.** Overestimating and underestimating are equally harmful: a seller who underprices loses money, a buyer who trusts an overestimate overpays. The error is therefore treated symmetrically. It is measured in relative terms (%), because a 20,000 EUR error is serious on a 100,000 EUR house and minor on a 400,000 EUR one.

**Usefulness threshold.** For a private individual, an estimate stops being useful beyond about ±15 % (153,000 to 207,000 EUR on a 180,000 EUR house).

## Data

**Source:** [DVF géolocalisées](https://www.data.gouv.fr/datasets/demandes-de-valeurs-foncieres-geolocalisees), the public record of property sales in France (DGFiP, geocoded by Etalab). Sales 2021-2025 in the 129 communes of the Communauté de communes de la Haute-Saintonge, downloaded by `src/download_data.py`. Raw data is not stored in this repository, and the notebooks do not display addresses or cadastral references, in line with the DVF terms of use.

**From 51,084 rows to 4,113 house sales** (`src/preprocessing.py`):
- A sale spans several rows (one per building and land type): buildings and land surfaces are de-duplicated before counting or summing.
- Kept: market sales (`Vente`) containing exactly one house and no apartment or commercial unit (4,295 sales).
- Removed, with the reason:

| Rule | Removed | Reason |
|---|---|---|
| Missing price | 8 | Nothing to learn from |
| No main room | 15 | Data error |
| Price below 100 EUR/m2 | 34 | Symbolic price (family transfer, share of a house, error); a fixed EUR threshold was rejected because condition and location legitimately explain low prices |
| More than 2 ha of agricultural land | 125 | A farm rather than a house |

- **Time-based split:** training on 2021-2024 (3,420 sales), test on 2025 (693 sales), as in real use.

## Method

**Features** (`src/features.py`): living area, rooms, outbuildings, garden surface, other land surface, coordinates, commune (one-hot, communes with fewer than 10 sales grouped), years since 2021, distance to the nearest market town and to Bordeaux. Everything that learns from data (imputation, scaling, commune list) sits in a scikit-learn `Pipeline`, fitted on training folds only.

**Evaluation metric.**
- **Primary: median absolute percentage error (median APE).** Half of the houses are estimated closer than this value. Relative, symmetric, and robust: a few cheap houses to renovate cannot dominate it.
- **Secondary: share of houses estimated within ±15 %**, the usefulness threshold.
- MAE in euros is reported for intuition. MAPE is not used for decisions: a few low-priced houses with very large percentage errors inflate it (about 52 % versus a median APE of about 25 %).

**Models compared** with 5-fold cross-validation on 2021-2024 sales (`notebooks/02_modeling.ipynb`):

| Model | Median APE | Within ±15 % |
|---|---|---|
| Baseline: global median price | 34.2 % | 22.2 % |
| Baseline: commune median price/m2 x living area | 28.7 % | 26.7 % |
| Linear regression | 28.0 % | 27.0 % |
| Decision tree, unlimited depth | 37.5 % | 21.7 % |
| Decision tree, limited depth | 27.7 % | 28.1 % |
| Random forest | 26.0 % | 28.9 % |
| Gradient boosting | 26.0 % | 30.5 % |
| Gradient boosting + distances, absolute error loss | 25.4 % | 30.1 % |

- The unlimited tree is perfect on its training data (0 % error) and the worst on unseen data: a textbook case of overfitting.
- Predicting the price per m2, or adding distances to towns, changes the score by less than the variation between folds.
- The selected model (gradient boosting with distances and absolute error loss) was then tuned with `RandomizedSearchCV` (40 combinations, `notebooks/03_tuning_and_test.ipynb`): 25.1 % in cross-validation.

## Results

Evaluated **once** on the 693 sales of 2025, after every choice was frozen:

| Test set (2025) | Median APE | Within ±15 % | MAE |
|---|---|---|---|
| Rule of thumb: commune median price/m2 x living area | 28.6 % | 23.1 % | 54,100 EUR |
| **Final model** | **24.7 %** | **32.2 %** | **48,100 EUR** |

- The model beats the rule of thumb by about 4 points of median error and estimates 1 house in 3 within ±15 %, against fewer than 1 in 4.
- The test score matches the cross-validation score (about 25 %): no overfitting, and the model still holds one year later.
- **Price range:** 0.50 to 1.53 times the estimate, calibrated on out-of-fold predictions to contain the true price 8 times out of 10. On 2025 sales it contained the true price for 80 % of houses.
- Every algorithm and every improvement plateaus around 25 %: the limit comes from the information available in DVF, not from the model.
- The app uses the same model refitted on all sales 2021-2025 (`src/train.py`), so that it knows the most recent prices.

## Error analysis and limits

Analysis of the errors on the 2025 test set (`notebooks/04_error_analysis.ipynb`):

1. **The model pulls every house towards the middle.** The cheapest fifth of the houses is overestimated (median error about +100 %: a house sold 56,000 EUR is typically estimated around 100,000 EUR) and the most expensive fifth is underestimated (about -27 %). What makes a house unusually cheap or expensive (condition, renovation work, quality, view) is not in DVF, so the model falls back on a typical house with the same visible characteristics.
2. **Large overestimates are far more frequent than large underestimates:** about 1 house in 5 is overestimated by more than 50 %, against 2 % underestimated by more than 50 %. The worst cases are houses sold 5,000-20,000 EUR, most likely ruins or houses needing full renovation.
3. **The error is fairly even across segments:** about 23-26 % whatever the size, except houses under 60 m2 (33 %); slightly higher with agricultural land; no worse in small communes. An unusual group of identical 35 m2 houses in Ozillac is well estimated.
4. **What drives the estimate (permutation importance):** living area by far, then garden, location as a whole, rooms, agricultural land and outbuildings. The sale date barely matters within 2021-2025.

**Limits**
- No information on condition, energy rating, renovation needs or quality: the main source of error, and the reason why the 80 % range is wide.
- Estimates are least reliable at the extremes: very cheap houses are overestimated, very expensive ones underestimated.
- Valid only for houses in Haute-Saintonge under 2021-2025 market conditions; not for apartments, other areas or a sharply changing market.
- About 4,100 sales: rare profiles (large estates, very small houses) rely on few examples.

**How the app handles the missing condition.** The user can state the condition of the house (to renovate, standard, renovated). It is not used by the model, which never saw it: the app positions the estimate within the observed range (lower, middle or upper part), and says that this is an assumption.

## Installation and usage

Requires Python 3.12.

```bash
git clone https://github.com/alexan-farbos/house-price-estimator-haute-saintonge.git
cd house-price-estimator-haute-saintonge
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

python src/download_data.py     # DVF sales of Haute-Saintonge -> data/raw/
python src/preprocessing.py     # one row per house sale, cleaning, time-based split -> data/processed/
python src/train.py             # final model -> models/model.joblib
streamlit run app.py            # the app, on http://localhost:8501
pytest                          # 12 automated tests
```

`requirements.txt` lists only what the deployed app needs; `requirements-dev.txt` is the full development environment.

**Repository layout**

```
├── app.py                 Streamlit app
├── src/
│   ├── download_data.py   download DVF for the 129 communes
│   ├── preprocessing.py   one row per house sale, cleaning rules, split
│   ├── features.py        derived features and preprocessing pipeline
│   ├── models.py          baseline and price-per-m2 wrapper
│   ├── evaluation.py      metrics and cross-validation
│   ├── train.py           final model and calibrated range
│   └── predict.py         estimate, range and drivers for the app
├── notebooks/             01 exploration, 02 modelling, 03 tuning and test, 04 error analysis
├── tests/                 pytest tests
├── models/model.joblib    trained model used by the app
└── docs/                  project charter, screenshot
```

## Next steps

- **Add the energy rating (DPE)** from the ADEME open data, matched by address: the closest available proxy for the condition of the house, the main missing information.
- **Neighbourhood price:** median price per m2 of the nearest past sales. A first test gave a small gain (about +1 point within ±15 %) for extra complexity; worth revisiting with more data.
- **Compare with an urban market** (for example apartments in Bordeaux) with the same pipeline, to measure how much the rural context limits accuracy.
- **Refresh twice a year** when DVF is updated, and monitor whether the error drifts.

## Author

**Alexan Farbos**, generalist engineer moving into AI engineering. [GitHub](https://github.com/alexan-farbos)
