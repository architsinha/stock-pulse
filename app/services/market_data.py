from datetime import date, timedelta
from typing import Optional

import yfinance as yf


def fetch_ticker_snapshot(symbol: str) -> Optional[dict]:
    """
    Fetch current price, previous close, 52-week high/low, and approx 6-month-ago price.
    Returns a dict ready to plug into DailySnapshot fields.
    """
    ticker = yf.Ticker(symbol)

    hist = ticker.history(period="1y")
    if hist.empty:
        return None

    today_row = hist.iloc[-1]
    prev_row = hist.iloc[-2] if len(hist) > 1 else today_row

    high_52w = hist["High"].max()
    low_52w = hist["Low"].min()

    six_months_ago = date.today() - timedelta(days=180)
    hist_6m = hist.loc[hist.index.date <= six_months_ago]
    if hist_6m.empty:
        price_6m_ago = hist.iloc[0]["Close"]
    else:
        price_6m_ago = hist_6m.iloc[-1]["Close"]

    close_price = float(today_row["Close"])
    previous_close = float(prev_row["Close"])

    pct_vs_prev = (
        (close_price - previous_close) / previous_close * 100 if previous_close else 0.0
    )
    pct_vs_6m = (
        (close_price - price_6m_ago) / price_6m_ago * 100 if price_6m_ago else 0.0
    )

    return {
        "close_price": close_price,
        "previous_close": previous_close,
        "high_52w": float(high_52w),
        "low_52w": float(low_52w),
        "price_6m_ago": float(price_6m_ago),
        "pct_change_vs_prev_close": pct_vs_prev,
        "pct_change_vs_6m": pct_vs_6m,
    }

