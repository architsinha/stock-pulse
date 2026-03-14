# Stock Notifier (NASDAQ / Indices)

This is a small hobby project that:

- Fetches daily prices for the top **N** stocks in a chosen index (NASDAQ by default).
- Stores daily snapshots with current price, 52-week high/low, and 6-month reference price.
- Detects alerts when:
  - A stock is **down ≥ 2% vs previous close**, or
  - A stock has moved **≥ 10% over the last 6 months** (up or down).
- Sends a **daily email report**.
- Exposes a simple **web dashboard** to view the latest snapshot and alerts.

## Tech stack

- Python + FastAPI
- SQLite (local development, can be swapped out later)
- APScheduler (daily job)
- yfinance (market data)
- SMTP (for email)

## Quick start

1. Create and activate a virtual environment.
2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and fill in your SMTP and configuration values.

4. Run the app:

   ```bash
   uvicorn app.main:app --reload
   ```

5. Open the dashboard at `http://127.0.0.1:8000/`.

The scheduler will run the daily job automatically on startup at the configured time. You can adjust the cron time in `app/services/scheduler.py`.

## TODO / Future improvements

- Automatically fetch and periodically refresh the list of index constituents (e.g. NASDAQ-100, NIFTY, S&P 500) instead of manually seeding tickers in the database.

