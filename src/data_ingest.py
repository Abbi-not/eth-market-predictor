import pandas as pd

def load_prices(path: str = "data/prices.csv") -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"])
    # basic cleaning
    df = df.dropna(subset=["date", "commodity", "market", "price_etb_per_kg"])
    df["commodity"] = df["commodity"].str.strip().str.lower()
    df["market"] = df["market"].str.strip()
    df = df.sort_values("date")
    return df

if __name__ == "__main__":
    print(load_prices().head())
