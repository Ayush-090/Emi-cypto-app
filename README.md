# EMI Calculator & Crypto Price Tracker (Streamlit)

This project contains a Streamlit app that combines:
- An EMI calculator with amortization schedule.
- A simple crypto price tracker using the CoinGecko public API.

## Files
- app.py - main Streamlit app
- requirements.txt - Python dependencies

## Run locally
1. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # macOS / Linux
   venv\Scripts\activate    # Windows
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app:
   ```bash
   streamlit run app.py
   ```

## Deploy on Streamlit Cloud
- Push this repository to GitHub and connect to Streamlit Cloud.
- Ensure `requirements.txt` is present.