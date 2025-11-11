import streamlit as st
import requests
import pandas as pd
import math
from datetime import datetime
from typing import List

st.set_page_config(page_title="EMI + Crypto Tracker", layout="centered")

st.title("📊 EMI Calculator & 🪙 Crypto Price Tracker")

menu = st.sidebar.selectbox("Choose a tool", ["EMI Calculator", "Crypto Price Tracker", "About"])

if menu == "EMI Calculator":
    st.header("EMI Calculator")
    col1, col2 = st.columns(2)
    with col1:
        principal = st.number_input("Principal amount (₹)", min_value=0.0, value=500000.0, step=1000.0, format="%.2f")
        rate = st.number_input("Annual Interest Rate (%)", min_value=0.0, value=7.5, step=0.1, format="%.2f")
    with col2:
        tenure_years = st.number_input("Tenure (years)", min_value=0.0, value=5.0, step=0.5, format="%.1f")
        tenure_months = int(tenure_years * 12)

    if st.button("Calculate EMI"):
        if principal <= 0 or rate < 0 or tenure_months <= 0:
            st.error("Please enter valid positive values.")
        else:
            monthly_rate = rate / (12 * 100)
            n = tenure_months
            # EMI formula
            if monthly_rate == 0:
                emi = principal / n
            else:
                emi = principal * monthly_rate * (1 + monthly_rate)**n / ((1 + monthly_rate)**n - 1)

            total_payment = emi * n
            total_interest = total_payment - principal

            st.success(f"Monthly EMI: ₹{emi:,.2f}")
            st.write(f"Total payment (Principal + Interest): ₹{total_payment:,.2f}")
            st.write(f"Total interest payable: ₹{total_interest:,.2f}")

            # amortization schedule (first 24 months or full if short)
            schedule_months = min(n, 240)
            principal_remaining = principal
            rows = []
            for m in range(1, schedule_months + 1):
                interest_component = principal_remaining * monthly_rate
                principal_component = emi - interest_component
                principal_remaining = principal_remaining - principal_component
                rows.append({
                    "Month": m,
                    "EMI": round(emi, 2),
                    "Principal Component": round(principal_component, 2),
                    "Interest Component": round(interest_component, 2),
                    "Remaining Principal": round(max(principal_remaining, 0), 2)
                })
            df = pd.DataFrame(rows)
            st.dataframe(df)
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button("Download Amortization (CSV)", data=csv, file_name="amortization_schedule.csv", mime="text/csv")

elif menu == "Crypto Price Tracker":
    st.header("Crypto Price Tracker (uses CoinGecko public API)")
    st.markdown("Enter coin ids separated by commas (e.g. `bitcoin,ethereum,binancecoin`) or choose from the presets.")
    presets = {
        "Top coins (BTC, ETH, BNB, XRP, DOGE)": "bitcoin,ethereum,binancecoin,ripple,dogecoin",
        "Popular (MATIC, ADA, SOL)": "matic-network,cardano,solana",
        "Custom": ""
    }
    choice = st.selectbox("Preset", list(presets.keys()))
    default_input = presets[choice]
    coins_input = st.text_input("Coin IDs (coin-gecko ids)", value=default_input)
    vs_currency = st.selectbox("Fiat currency", ["usd", "inr", "eur"], index=1)

    def fetch_prices(coin_ids: List[str], vs: str):
        # CoinGecko simple price endpoint
        ids = ",".join(coin_ids)
        url = f"https://api.coingecko.com/api/v3/simple/price"
        params = {
            "ids": ids,
            "vs_currencies": vs,
            "include_24hr_change": "true",
            "include_last_updated_at": "true"
        }
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        return resp.json()

    if st.button("Get Prices"):
        if not coins_input.strip():
            st.error("Please enter at least one coin id.")
        else:
            coin_ids = [c.strip() for c in coins_input.split(",") if c.strip()]
            try:
                data = fetch_prices(coin_ids, vs_currency)
                rows = []
                for cid in coin_ids:
                    item = data.get(cid, {})
                    price = item.get(vs_currency)
                    change24 = item.get(f"{vs_currency}_24h_change") or item.get("24h_change") or item.get("usd_24h_change")
                    last_updated = item.get("last_updated_at")
                    if last_updated:
                        last_updated = datetime.fromtimestamp(int(last_updated)).strftime("%Y-%m-%d %H:%M:%S")
                    rows.append({
                        "coin": cid,
                        f"price_{vs_currency}": price,
                        "24h_change_pct": round(change24, 2) if change24 is not None else None,
                        "last_updated": last_updated
                    })
                df = pd.DataFrame(rows)
                st.table(df)
                st.download_button("Download Prices (CSV)", data=df.to_csv(index=False).encode('utf-8'), file_name="crypto_prices.csv")
            except Exception as e:
                st.error(f"Failed to fetch prices: {e}")

elif menu == "About":
    st.header("About this project")
    st.markdown("""
    **EMI Calculator & Crypto Price Tracker** — a simple Streamlit app that:
    - Calculates EMI and shows an amortization table.
    - Fetches live crypto prices from CoinGecko (public API).

    **How to run**
    1. Install dependencies: `pip install -r requirements.txt`
    2. Run: `streamlit run app.py`

    **Notes**
    - The crypto price fetcher uses the CoinGecko public API and should work without an API key.
    - CoinGecko imposes rate limits; please avoid requesting prices too frequently.
    """)