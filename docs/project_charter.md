# Project Charter: House Price Estimator, Haute-Saintonge (France)

*Written at project start (2026-12-02). It defines what "done" looks like. Update it only if a decision changes, and note why.*

## 1. Vision

A web app where a person describes a house (living area, rooms, land surface, commune) and gets an estimated sale price, a realistic error range, and the main factors behind the estimate. It is built on real French sales data (DVF) and evaluated honestly.

## 2. Target user and use case

**User:** a private individual, seller or buyer, who wants a reliable order of magnitude before talking to an agency or making an offer.

**Decision supported:** "Is this asking price reasonable?" / "At what price should I list my property?"

**What it is not:** a professional appraisal. The app will state this clearly.

## 3. Final deliverables

| # | Deliverable | Where it lives | Description |
|---|---|---|---|
| 1 | **Web app (local)** | Runs in the browser on my Mac (`streamlit run app.py`) | Development and testing version |
| 2 | **Web app (online)** | Public URL (Streamlit Community Cloud, free) | Same app, accessible to anyone with the link, e.g. a recruiter |
| 3 | **GitHub repository** | github.com, private during the project, public at the end | Code, notebooks, tests, README |
| 4 | **README** | Repository home page | The project's showcase: problem, data, method, results, limits |
| 5 | **Notebooks** | `notebooks/` | Exploration and modelling, commented |
| 6 | **Model comparison table** | README + notebook | At least 4 models + baseline, cross-validated scores |
| 7 | **Error analysis** | README + notebook | At least 3 charts and 3 concrete findings |

**Out of scope:** mobile app, user accounts, live data updates, payment, any personal data.

## 4. What the app will look like

```
+--------------------------------------------------------------+
|  House Price Estimator  (Haute-Saintonge)                     |
|                                                              |
|  Living area     [ 110 ] m2                                  |
|  Rooms           [ 5 ]                                       |
|  Land surface    [ 800 ] m2                                  |
|  Commune         [ Jonzac v ]                                |
|  ...                                                         |
|                        [ Estimate ]                          |
|                                                              |
|  Estimated price:      185,000 EUR                           |
|  Likely range:         160,000 - 210,000 EUR                 |
|                                                              |
|  What drove this estimate:                                   |
|    + Commune                  ++++++                         |
|    + Living area              ++++                           |
|    + Land surface             ++                             |
|                                                              |
|  Not a professional appraisal. Model limits: see README.     |
+--------------------------------------------------------------+
```

*(Illustrative values only, not real estimates.)*

## 5. Scope decisions

| Decision | Status | Options |
|---|---|---|
| Geographic zone | **Decided** | Haute-Saintonge, south Charente-Maritime (around Jonzac and Montendre). Known to the author. Jonzac + Montendre alone have too few sales. Exact count checked in step 2 |
| Property types | **Decided** | Houses only: apartments are rare in this rural area |
| Target user | **Decided** | Private individual (seller/buyer) |
| Target variable | **Open** | Total price, or price per m2 converted back to total price |
| Primary metric | **Open** (step 6) | Likely a percentage error, since a 20k EUR error matters more on a 100k house than on a 400k house |
| Period | **Decided** | All available DVF years (~5): a rural zone needs volume |
| Train/test split | **Decided** | By date: train on older sales, test on the most recent ones |
| Tech stack | **Decided** | Python 3.12, pandas, scikit-learn, LightGBM or HistGradientBoosting, SHAP, Streamlit, pytest |

## 6. Success criteria

The project is "done" when:

- [ ] The online app works from a public link and returns an estimate in a few seconds
- [ ] The final model clearly beats the baseline (simple average price per m2 in the area), measured on the untouched test set
- [ ] The error is reported honestly, in EUR and in %, including where the model performs badly
- [ ] At least 4 models are compared with 5-fold cross-validation
- [ ] Error analysis: at least 3 charts and 3 concrete findings
- [ ] A stranger can clone the repo and reproduce the results with the README commands
- [ ] I can explain every choice orally, in my own words

A target error level (e.g. "median error under X %") will be set after the baseline in step 4, when we know what is realistic for the chosen zone.

## 7. Milestones

| Week | Milestone | Visible result |
|---|---|---|
| 0 | Setup | Environment ready, first commit (done) |
| 1 | Steps 1-2 | Problem defined, exploration notebook with charts |
| 2 | Steps 3-5 | Clean data, baseline, 4 models compared |
| 3 | Steps 6-8 | Tuned model, final test score, error analysis |
| 4 | Step 9 | App online, tests, final README, repo public |

Indicative pace; quality and order matter more than speed.

## 8. Known risks

| Risk | Mitigation |
|---|---|
| Abnormal sales in DVF (bulk sales, symbolic prices, missing surfaces) | Explicit cleaning rules, justified and documented in step 3 |
| Data leakage (the model "sees the future") | Time-based split, scikit-learn Pipelines |
| Location is hard to encode | Start simple (commune), improve only if analysis shows it is needed |
| Small rural market: few sales per commune | Check volumes in step 2; group small communes if needed |
| Losing work (local only) | Regular commits; push to a private GitHub repo at least at the end of each step |
| Scope creep / perfectionism | This charter: anything not listed here is a "next step" in the README |
