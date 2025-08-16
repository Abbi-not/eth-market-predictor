# Ethiopian Market Price Predictor

A starter project to forecast Ethiopian commodity prices (coffee, teff, wheat, etc.) using Prophet/ARIMA and visualize insights in a Streamlit app.

## Quickstart

```bash
# 1) Create & activate a virtual env (Windows PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate

# 2) Install deps
pip install -r requirements.txt

# 3) (Optional) Inspect/extend the sample data in data/prices.csv

# 4) Train a model
python src/model_train.py --commodity coffee --market national --horizon_months 6

# 5) Run the Streamlit app
streamlit run app/streamlit_app.py
```

## Data format

Place your cleaned dataset at `data/prices.csv` with the columns:

- `date` (YYYY-MM-DD)
- `commodity` (e.g., coffee, teff, wheat)
- `market` (e.g., Addis Ababa, national)
- `price_etb_per_kg` (numeric)

You can have multiple markets and commodities in the same file.

## Project structure

```
.
├── app/
│   └── streamlit_app.py
├── data/
│   └── prices.csv              # sample synthetic data; replace with real data
├── models/                     # saved Prophet/ARIMA models and forecasts
├── notebooks/                  # ad-hoc EDA
├── reports/figures/            # charts exported by the app/train script
├── src/
│   ├── data_ingest.py
│   └── model_train.py
├── requirements.txt
└── README.md
```

## Notes

- The training script tries Prophet first and falls back to ARIMA if Prophet isn't available.
- Keep units consistent (ETB per kg). If your raw data is per quintal or per ton, convert before saving to `prices.csv`.
- The app includes simple seasonal plots and a basic rule-based recommendation like "best month to sell".
