"""
CPR (Central Pivot Range) Scanner - Starter Script
====================================================
Scans Nifty 50 stocks for Inside CPR / Narrow CPR setups
on Daily / Weekly / Monthly timeframes.

SETUP (run in terminal):
    pip install yfinance pandas streamlit

RUN (Streamlit web UI):
    streamlit run cpr_scanner.py

RUN (plain console scan):
    python cpr_scanner.py
"""

import pandas as pd
import yfinance as yf
from datetime import datetime

# ---------------------------------------------------------------------------
# 1. Stock universe (extend this list anytime — must use NSE ".NS" suffix)
# ---------------------------------------------------------------------------
NIFTY50 = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "ICICIBANK.NS", "INFY.NS",
    "HINDUNILVR.NS", "ITC.NS", "SBIN.NS", "BHARTIARTL.NS", "BAJFINANCE.NS",
    "KOTAKBANK.NS", "LT.NS", "HCLTECH.NS", "AXISBANK.NS", "MARUTI.NS",
    "ASIANPAINT.NS", "TITAN.NS", "SUNPHARMA.NS", "ULTRACEMCO.NS", "WIPRO.NS",
    # ... add remaining Nifty 50 symbols here
]

NARROW_CPR_THRESHOLD = 0.5   # width % below this = "Narrow CPR"


# ---------------------------------------------------------------------------
# 2. CPR math
# ---------------------------------------------------------------------------
def calc_cpr(high, low, close):
    """Returns (pivot, tc, bc) for a single OHLC period."""
    pivot = (high + low + close) / 3
    bc = (high + low) / 2
    tc = (pivot - bc) + pivot
    top, bottom = max(tc, bc), min(tc, bc)
    return pivot, top, bottom


def get_period_ohlc(symbol: str, timeframe: str):
    """
    Downloads OHLC history and resamples into the requested timeframe.
    timeframe: 'D' (daily), 'W' (weekly), 'M' (monthly)
    Returns the last TWO completed periods' OHLC as a DataFrame.
    """
    period_map = {"D": "60d", "W": "1y", "M": "2y"}
    interval = "1d"
    df = yf.download(symbol, period=period_map[timeframe], interval=interval,
                      progress=False, auto_adjust=False)
    if df.empty:
        return None

    if timeframe == "D":
        resampled = df
    elif timeframe == "W":
        resampled = df.resample("W-FRI").agg(
            {"High": "max", "Low": "min", "Close": "last"})
    else:  # Monthly
        resampled = df.resample("M").agg(
            {"High": "max", "Low": "min", "Close": "last"})

    resampled = resampled.dropna()
    return resampled.tail(2)  # previous + current completed period


# ---------------------------------------------------------------------------
# 3. Scan logic
# ---------------------------------------------------------------------------
def scan_symbol(symbol: str, timeframe: str):
    data = get_period_ohlc(symbol, timeframe)
    if data is None or len(data) < 2:
        return None

    prev_row, curr_row = data.iloc[-2], data.iloc[-1]

    prev_pivot, prev_tc, prev_bc = calc_cpr(prev_row["High"], prev_row["Low"], prev_row["Close"])
    curr_pivot, curr_tc, curr_bc = calc_cpr(curr_row["High"], curr_row["Low"], curr_row["Close"])

    width_pct = abs(curr_tc - curr_bc) / curr_pivot * 100

    is_inside = (curr_tc <= prev_tc) and (curr_bc >= prev_bc)
    is_narrow = width_pct < NARROW_CPR_THRESHOLD

    return {
        "Symbol": symbol.replace(".NS", ""),
        "Pivot": round(curr_pivot, 2),
        "Curr_TC": round(curr_tc, 2),
        "Curr_BC": round(curr_bc, 2),
        "Prev_TC": round(prev_tc, 2),
        "Prev_BC": round(prev_bc, 2),
        "Width_%": round(width_pct, 3),
        "Inside_CPR": is_inside,
        "Narrow_CPR": is_narrow,
    }


def run_scan(symbols, timeframe="W"):
    rows = []
    for sym in symbols:
        try:
            result = scan_symbol(sym, timeframe)
            if result:
                rows.append(result)
        except Exception as e:
            print(f"Skipped {sym}: {e}")
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# 4. Console mode (python cpr_scanner.py)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print(f"Scanning Nifty 50 — Weekly CPR — {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    result_df = run_scan(NIFTY50, timeframe="W")
    inside = result_df[result_df["Inside_CPR"]]
    narrow = result_df[result_df["Narrow_CPR"]]
    print("\n=== INSIDE CPR ===")
    print(inside.to_string(index=False) if not inside.empty else "None found")
    print("\n=== NARROW CPR ===")
    print(narrow.to_string(index=False) if not narrow.empty else "None found")
