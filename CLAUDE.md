# House Price Estimator, Haute-Saintonge

Regression project: estimate the sale price of houses in Haute-Saintonge (south Charente-Maritime, France) from public DVF sales data, compare several models, and measure errors honestly. Deliverables: Streamlit app (local and deployed), clean repository, README.

Scope, deliverables, success criteria and open decisions: `docs/project_charter.md`.

## Conventions
- Everything in the repository is in English (code, comments, docs, commit messages).
- Code comments are minimal: explain a non-obvious "why", never narrate what a line does.
- Small commits with clear messages. Never commit secrets, personal data or raw data.

## Methodological rules
- No data leakage: split train/test before any transformation that learns from data; use scikit-learn Pipelines.
- DVF is temporal: split by date (train on older sales, test on the most recent ones).
- Always a baseline before complex models (e.g. median price per m2 of the commune x living area).
- At least 4 models of increasing complexity, compared with 5-fold cross-validation.
- Primary metric chosen from the cost of an error for the target user, and justified.
- The test set is never used during tuning. One single final evaluation.
- Error analysis: at least 3 charts and 3 concrete findings, feature importance / SHAP, limits.

## Repository layout
- `data/raw/`, `data/processed/`: git-ignored; data is downloaded by a script
- `notebooks/`: exploration and modelling
- `src/`: reusable code (preprocessing, training, evaluation, prediction)
- `tests/`: pytest tests
- `docs/`: charter, figures, screenshots

## Environment
- Python 3.12, virtual environment in `.venv` (git-ignored)
- Activate: `source .venv/bin/activate`
- Dependencies: `requirements.txt`

## Pipeline steps
1. Problem definition
2. Exploratory data analysis
3. Cleaning and preparation
4. Baseline
5. Model comparison (5-fold CV)
6. Metric choice
7. Tuning, then one final test evaluation
8. Error analysis and interpretation
9. Scripts, tests, Streamlit app, deployment, README
