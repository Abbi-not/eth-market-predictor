import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Ethiopian Market Price Predictor", layout="wide")
st.title("📊 Ethiopian Market Price Predictor")

# --- File Upload ---
uploaded_file = st.file_uploader("📂 Upload your market prices CSV", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    st.success("✅ Data loaded successfully!")

    # --- Sidebar filters ---
    commodities = df["commodity"].unique().tolist()
    markets = df["market"].unique().tolist()

    selected_commodity = st.sidebar.selectbox("Choose a commodity", commodities)
    selected_market = st.sidebar.selectbox("Choose a market", markets)

    filtered_df = df[
        (df["commodity"] == selected_commodity) &
        (df["market"] == selected_market)
    ]

    # --- Display Data ---
    st.subheader(f"📈 Price trends for {selected_commodity} in {selected_market}")
    fig = px.line(
        filtered_df,
        x="date",
        y="price_etb_per_kg",
        title=f"{selected_commodity.capitalize()} Prices in {selected_market.capitalize()}",
        labels={"price_etb_per_kg": "Price (ETB/kg)", "date": "Date"}
    )
    st.plotly_chart(fig, use_container_width=True)

    st.write("🔎 Sample Data", filtered_df.head())

else:
    st.warning("⬆️ Please upload a CSV file to continue.")
