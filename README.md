# House Price Estimator, Haute-Saintonge (France)

> One-sentence hook: to be written at the end of the project.

**Status: work in progress.**

## Demo
Link and screenshot: to come.

## Context and objective

**Business question.** How much is a house in Haute-Saintonge worth? In this rural area of southern Charente-Maritime (around Jonzac and Montendre), sales are few and prices vary a lot from one village to the next, so reliable price references are hard to find.

**User and decision.** A private individual, seller or buyer, who wants a reliable order of magnitude before listing a house or making an offer. The tool supports two decisions: "At what price should I list my house?" and "Is this asking price reasonable?". It is not a professional appraisal.

**Target.** The sale price in euros (`valeur_fonciere` in DVF) of a single house, predicted from its characteristics: living area, number of rooms, land surface, commune and sale date. Whether the model learns the total price directly or the price per m2 (then multiplied by the living area) will be decided during data preparation.

**Cost of an error.** Overestimating and underestimating are equally harmful: a seller who underprices loses money, a buyer who trusts an overestimate overpays. The error is therefore treated symmetrically. It is measured in relative terms (%), because a 20,000 EUR error is serious on a 100,000 EUR house and minor on a 400,000 EUR one.

**Usefulness threshold.** For a private individual, an estimate stops being useful beyond about ±15 % (153,000 to 207,000 EUR on a 180,000 EUR house). The model will be judged against this threshold and against a simple baseline (median price per m2 of the commune x living area).

**Scope.** Houses only, Haute-Saintonge, all sales available in DVF (about five years). Data: [DVF open data](https://www.data.gouv.fr/), French government.

## Data
Source: DVF (Demandes de valeurs foncières), data.gouv.fr. Size and description: to come.

## Method

### Evaluation metric
- **Primary metric: median absolute percentage error (median APE).** Half of the houses are estimated closer than this value. It is relative, as required by the cost of an error (step 1), symmetric (overestimating and underestimating count the same) and robust: a few cheap houses to renovate cannot dominate it.
- **Secondary metric: share of houses estimated within ±15 %**, the usefulness threshold for a private individual. It tells how often the estimate is precise enough to act on.
- **MAE in euros** is reported for intuition only: a 20,000 EUR error is not equally serious on every house.
- **MAPE is not used for decisions:** a few low-priced houses with very large percentage errors inflate it (about 52 % versus a median APE of about 25 %).

The price range shown in the app is a separate question: it will be calibrated so that it contains the true price for a stated share of houses (for example 8 out of 10).

Cleaning and models tested: to come.

## Results

Final model: gradient boosting (`HistGradientBoostingRegressor`, absolute error loss) with distances to market towns and to Bordeaux, tuned by 5-fold cross-validation on 2021-2024 sales. Evaluated **once** on the 693 sales of 2025, never seen during development.

| Test set (2025) | Median APE | Within ±15 % | MAE |
|---|---|---|---|
| Rule of thumb: commune median price/m2 x living area | 28.6 % | 23.1 % | 54,100 EUR |
| **Final model** | **24.7 %** | **32.2 %** | **48,100 EUR** |

- The model beats the rule of thumb by about 4 points of median error and estimates 1 house in 3 within ±15 %, against fewer than 1 in 4.
- The test score matches the cross-validation score (about 25 %): no overfitting, and the model still holds one year later.
- **Price range:** 0.50 to 1.53 times the estimate, calibrated on the training set to contain the true price 8 times out of 10. On 2025 sales it contained the true price for 80 % of houses.
- Every algorithm tried, and every improvement, plateaus around 25 %: the limit comes from the information available in DVF (no condition, energy rating or renovation needs), not from the model.

## Error analysis and limits

Analysis of the errors on the 2025 test set (`notebooks/04_error_analysis.ipynb`):

1. **The model pulls every house towards the middle.** The cheapest fifth of the houses is overestimated (median error about +100 %: a house sold 56,000 EUR is typically estimated around 100,000 EUR) and the most expensive fifth is underestimated (about -27 %). What makes a house unusually cheap or expensive (condition, renovation work, quality, view) is not in DVF, so the model falls back on a typical house with the same visible characteristics.
2. **Large overestimates are far more frequent than large underestimates:** about 1 house in 5 is overestimated by more than 50 %, against 2 % underestimated by more than 50 %. The worst cases are houses sold 5,000-20,000 EUR, most likely ruins or houses needing full renovation.
3. **The error is fairly even across segments:** about 23-26 % whatever the size, except houses under 60 m2 (33 %); slightly higher with agricultural land; no worse in small communes. An unusual group of identical 35 m2 houses in Ozillac is well estimated.
4. **What drives the estimate (permutation importance):** living area by far, then garden, location as a whole, rooms, agricultural land and outbuildings. The sale date barely matters within 2021-2025.

**Limits**
- No information on condition, energy rating, renovation needs or quality: the main source of error, and the reason why the 80 % range is wide (0.50 to 1.53 times the estimate).
- Estimates are least reliable at the extremes: very cheap houses are overestimated, very expensive ones underestimated.
- Valid only for houses in Haute-Saintonge sold under 2021-2025 market conditions; not for apartments, other areas or a sharply changing market.
- About 3,400 training sales: rare profiles (large estates, very small houses) rely on few examples.

## Installation and usage
To come.

## Next steps
To come.

## Author
To come.
