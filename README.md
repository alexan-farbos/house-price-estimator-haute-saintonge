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
Cleaning, models tested, metrics: to come.

## Results
Comparison table and key chart: to come.

## Error analysis and limits
To come.

## Installation and usage
To come.

## Next steps
To come.

## Author
To come.
