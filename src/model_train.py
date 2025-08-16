import argparse
from pathlib import Path
import pandas as pd
import numpy as np

from data_ingest import load_prices

def try_import_prophet():
    try:
        from prophet import Prophet
        return Prophet
    except Exception:
        return None

def fit_prophet(df):
    Prophet = try_import_prophet()
    if Prophet is None:
        return None, None
    m = Prophet(seasonality_mode="additive", yearly_seasonality=True, weekly_seasonality=False, daily_seasonality=False)
    m.add_country_holidays(country_name="ET")  # harmless if not found
    m.fit(df.rename(columns={"date":"ds", "price_etb_per_kg":"y"}))
    return m, "prophet"

def fit_arima(series):
    from pmdarima import auto_arima
    model = auto_arima(series, seasonal=True, m=12, error_action="ignore", suppress_warnings=True, stepwise=True)
    return model, "arima"

def best_month_to_sell(history: pd.DataFrame) -> str:
    # simple rule: choose month with top historical median price
    med = history.assign(month=history["date"].dt.month).groupby("month")["price_etb_per_kg"].median()
    best_m = int(med.idxmax())
    import calendar
    return calendar.month_name[best_m]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--commodity", required=True, help="e.g., coffee")
    parser.add_argument("--market", default="national", help="e.g., Addis Ababa or national")
    parser.add_argument("--horizon_months", type=int, default=6)
    parser.add_argument("--data_path", default="data/prices.csv")
    args = parser.parse_args()

    df = load_prices(args.data_path)
    sub = df[(df["commodity"] == args.commodity.lower()) & (df["market"] == args.market)]
    if sub.empty:
        raise SystemExit(f"No rows for commodity={args.commodity} market={args.market}")

    # ensure monthly frequency
    sub = sub.set_index("date").resample("MS").mean(numeric_only=True).interpolate().reset_index()

    # Train Prophet if available, else ARIMA
    m, kind = fit_prophet(sub.copy())
    horizon = args.horizon_months

    out_dir = Path("models") / f"{args.commodity}_{args.market}".replace(" ", "_")
    out_dir.mkdir(parents=True, exist_ok=True)

    if m is not None:
        future = m.make_future_dataframe(periods=horizon, freq="MS")
        forecast = m.predict(future)[["ds","yhat","yhat_lower","yhat_upper"]]
        forecast.rename(columns={"ds":"date"}, inplace=True)
    else:
        model, kind = fit_arima(sub.set_index("date")["price_etb_per_kg"])
        n_periods = horizon
        fcst = model.predict(n_periods=n_periods, return_conf_int=True)
        idx = pd.date_range(sub["date"].max() + pd.offsets.MonthBegin(1), periods=n_periods, freq="MS")
        forecast = pd.DataFrame({"date": idx, "yhat": fcst[0], "yhat_lower": fcst[1][:,0], "yhat_upper": fcst[1][:,1]})

    # Save
    sub.to_csv(out_dir / "history.csv", index=False)
    forecast.to_csv(out_dir / "forecast.csv", index=False)

    # Recommendation
    rec_month = best_month_to_sell(sub[["date","price_etb_per_kg"]].copy())
    with open(out_dir / "recommendation.txt", "w", encoding="utf-8") as f:
        f.write(f"Best month to sell {args.commodity} in {args.market}: {rec_month}\n(model: {kind})\n")

    print(f"Saved to {out_dir} (model={kind})")

if __name__ == "__main__":
    main()
