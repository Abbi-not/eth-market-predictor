import pandas as pd

def fetch_mock_data():
    # Load the mock Excel file
    df = pd.read_excel("data/ethiopia_prices.xlsx")

    # Rename columns to match project schema
    df = df.rename(columns={
        "Date": "date",
        "Market": "market",
        "Commodity": "commodity",
        "Price (ETB/quintal)": "price_etb_per_kg"
    })

    # Convert quintal → per kg
    df["price_etb_per_kg"] = df["price_etb_per_kg"] / 100

    # Ensure monthly timestamp
    df["date"] = pd.to_datetime(df["date"]).dt.to_period("M").dt.to_timestamp()

    # Save cleaned data
    df[["date", "commodity", "market", "price_etb_per_kg"]].to_csv("data/prices.csv", index=False)
    print("✅ Mock data saved to data/prices.csv")

if __name__ == "__main__":
    fetch_mock_data()
