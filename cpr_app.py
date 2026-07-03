"""
Inside / Narrow CPR Scanner — Streamlit Web App
=================================================
SETUP:
    pip install yfinance pandas streamlit openpyxl

RUN:
    streamlit run cpr_app.py
"""

import io
import pandas as pd
import streamlit as st
import yfinance as yf
from datetime import datetime

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Inside CPR Scanner", layout="wide")

# ---------------------------------------------------------------------------
# Stock universe — extend anytime (NSE symbols need ".NS" suffix)
# ---------------------------------------------------------------------------
NIFTY50 = {
    "RELIANCE.NS": "Reliance Industries", "TCS.NS": "Tata Consultancy Services",
    "HDFCBANK.NS": "HDFC Bank", "ICICIBANK.NS": "ICICI Bank", "INFY.NS": "Infosys",
    "HINDUNILVR.NS": "Hindustan Unilever", "ITC.NS": "ITC", "SBIN.NS": "State Bank of India",
    "BHARTIARTL.NS": "Bharti Airtel", "BAJFINANCE.NS": "Bajaj Finance",
    "KOTAKBANK.NS": "Kotak Mahindra Bank", "LT.NS": "Larsen & Toubro",
    "HCLTECH.NS": "HCL Technologies", "AXISBANK.NS": "Axis Bank", "MARUTI.NS": "Maruti Suzuki",
    "ASIANPAINT.NS": "Asian Paints", "TITAN.NS": "Titan Company",
    "SUNPHARMA.NS": "Sun Pharma", "ULTRACEMCO.NS": "UltraTech Cement", "WIPRO.NS": "Wipro",
    "ADANIENT.NS": "Adani Enterprises", "ADANIPORTS.NS": "Adani Ports",
    "APOLLOHOSP.NS": "Apollo Hospitals", "BAJAJ-AUTO.NS": "Bajaj Auto",
    "BAJAJFINSV.NS": "Bajaj Finserv", "BEL.NS": "Bharat Electronics",
    "BPCL.NS": "BPCL", "BRITANNIA.NS": "Britannia Industries",
    "CIPLA.NS": "Cipla", "COALINDIA.NS": "Coal India",
    "DRREDDY.NS": "Dr Reddy's Labs", "EICHERMOT.NS": "Eicher Motors",
    "GRASIM.NS": "Grasim Industries", "HDFCLIFE.NS": "HDFC Life",
    "HEROMOTOCO.NS": "Hero MotoCorp", "HINDALCO.NS": "Hindalco Industries",
    "INDUSINDBK.NS": "IndusInd Bank", "JSWSTEEL.NS": "JSW Steel",
    "M&M.NS": "Mahindra & Mahindra", "NESTLEIND.NS": "Nestle India",
    "NTPC.NS": "NTPC", "ONGC.NS": "ONGC", "POWERGRID.NS": "Power Grid Corp",
    "SBILIFE.NS": "SBI Life Insurance", "SHRIRAMFIN.NS": "Shriram Finance",
    "TATACONSUM.NS": "Tata Consumer Products", "TATAMOTORS.NS": "Tata Motors",
    "TATASTEEL.NS": "Tata Steel", "TECHM.NS": "Tech Mahindra",
    "TRENT.NS": "Trent", "UPL.NS": "UPL",
}

SECTOR_MAP = {
    "RELIANCE.NS": "Energy", "TCS.NS": "IT", "HDFCBANK.NS": "Banking",
    "ICICIBANK.NS": "Banking", "INFY.NS": "IT", "HINDUNILVR.NS": "FMCG",
    "ITC.NS": "FMCG", "SBIN.NS": "Banking", "BHARTIARTL.NS": "Telecom",
    "BAJFINANCE.NS": "Finance", "KOTAKBANK.NS": "Banking", "LT.NS": "Infra",
    "HCLTECH.NS": "IT", "AXISBANK.NS": "Banking", "MARUTI.NS": "Auto",
    "ASIANPAINT.NS": "Paints", "TITAN.NS": "Consumer", "SUNPHARMA.NS": "Pharma",
    "ULTRACEMCO.NS": "Cement", "WIPRO.NS": "IT",
    "ADANIENT.NS": "Conglomerate", "ADANIPORTS.NS": "Infra",
    "APOLLOHOSP.NS": "Healthcare", "BAJAJ-AUTO.NS": "Auto",
    "BAJAJFINSV.NS": "Finance", "BEL.NS": "Defence",
    "BPCL.NS": "Energy", "BRITANNIA.NS": "FMCG",
    "CIPLA.NS": "Pharma", "COALINDIA.NS": "Mining",
    "DRREDDY.NS": "Pharma", "EICHERMOT.NS": "Auto",
    "GRASIM.NS": "Cement", "HDFCLIFE.NS": "Insurance",
    "HEROMOTOCO.NS": "Auto", "HINDALCO.NS": "Metals",
    "INDUSINDBK.NS": "Banking", "JSWSTEEL.NS": "Metals",
    "M&M.NS": "Auto", "NESTLEIND.NS": "FMCG",
    "NTPC.NS": "Power", "ONGC.NS": "Energy", "POWERGRID.NS": "Power",
    "SBILIFE.NS": "Insurance", "SHRIRAMFIN.NS": "Finance",
    "TATACONSUM.NS": "FMCG", "TATAMOTORS.NS": "Auto",
    "TATASTEEL.NS": "Metals", "TECHM.NS": "IT",
    "TRENT.NS": "Retail", "UPL.NS": "Chemicals",
}

NARROW_CPR_THRESHOLD = 0.10  # CPR by KGS standard: Narrow < 0.10%, Medium 0.10-0.20%, Wide > 0.20%


# ---------------------------------------------------------------------------
# CPR math
# ---------------------------------------------------------------------------
def calc_cpr(high, low, close):
    pivot = (high + low + close) / 3
    bc = (high + low) / 2
    tc = (pivot - bc) + pivot
    return pivot, max(tc, bc), min(tc, bc)


@st.cache_data(ttl=900, show_spinner=False)
def get_period_ohlc(symbol: str, timeframe: str):
    period_map = {"Daily": "60d", "Weekly": "1y", "Monthly": "2y"}
    df = yf.download(symbol, period=period_map[timeframe], interval="1d",
                      progress=False, auto_adjust=False)
    if df.empty:
        return None
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    if timeframe == "Daily":
        resampled = df
    elif timeframe == "Weekly":
        resampled = df.resample("W-FRI").agg({"High": "max", "Low": "min", "Close": "last"})
    else:
        resampled = df.resample("ME").agg({"High": "max", "Low": "min", "Close": "last"})
    return resampled.dropna().tail(2)


def scan_symbol(symbol: str, timeframe: str, narrow_threshold: float = NARROW_CPR_THRESHOLD):
    data = get_period_ohlc(symbol, timeframe)
    if data is None or len(data) < 2:
        return None

    prev_row, curr_row = data.iloc[-2], data.iloc[-1]
    prev_pivot, prev_tc, prev_bc = calc_cpr(prev_row["High"], prev_row["Low"], prev_row["Close"])
    curr_pivot, curr_tc, curr_bc = calc_cpr(curr_row["High"], curr_row["Low"], curr_row["Close"])
    width_pct = abs(curr_tc - curr_bc) / curr_pivot * 100

    try:
        live = yf.Ticker(symbol).fast_info
        cmp_price = live.get("lastPrice") or curr_row["Close"]
        prev_close = live.get("previousClose") or curr_row["Close"]
        chg_pct = ((cmp_price - prev_close) / prev_close) * 100 if prev_close else 0
    except Exception:
        cmp_price, chg_pct = curr_row["Close"], 0.0

    if width_pct < narrow_threshold:
        category = "Narrow"
    elif width_pct < narrow_threshold * 2:
        category = "Medium"
    else:
        category = "Wide"

    return {
        "Symbol": symbol.replace(".NS", ""),
        "Company": NIFTY50.get(symbol, symbol),
        "Sector": SECTOR_MAP.get(symbol, "Other"),
        "CMP (₹)": round(float(cmp_price), 2),
        "Chg %": round(float(chg_pct), 2),
        "Pivot": round(curr_pivot, 2),
        "Curr. TC": round(curr_tc, 2),
        "Curr. BC": round(curr_bc, 2),
        "Prev. TC": round(prev_tc, 2),
        "Prev. BC": round(prev_bc, 2),
        "Width %": round(width_pct, 3),
        "Category": category,
        "Inside_CPR": (curr_tc <= prev_tc) and (curr_bc >= prev_bc),
        "Narrow_CPR": category == "Narrow",
    }


def run_scan(symbols, timeframe, min_price=0.0, narrow_threshold=NARROW_CPR_THRESHOLD, debug=False):
    rows = []
    errors = []
    for sym in symbols:
        try:
            r = scan_symbol(sym, timeframe, narrow_threshold)
            if r and r["CMP (₹)"] >= min_price:
                rows.append(r)
        except Exception as e:
            errors.append(f"{sym}: {e}")
    if debug and errors:
        st.warning("Some stocks failed:\n" + "\n".join(errors))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# UI — Header
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div style="background:#0c1c33;padding:24px 28px;border-radius:10px;margin-bottom:18px;">
        <h1 style="color:white;margin-bottom:4px;">Inside CPR Scanner</h1>
        <p style="color:#9fb0c9;margin:0;">
        Scans stocks where current period CPR fits inside the previous period CPR
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

timeframe = st.radio("TIMEFRAME", ["Daily", "Weekly", "Monthly"], horizontal=True, index=1)

st.divider()

# ---------------------------------------------------------------------------
# UI — Filters
# ---------------------------------------------------------------------------
col1, col2, col3, col3b, col4, col5 = st.columns(6)
with col1:
    index_choice = st.selectbox("INDEX", ["Nifty 50"])
with col2:
    sector_choice = st.selectbox("SECTOR", ["All sectors"] + sorted(set(SECTOR_MAP.values())))
with col3:
    cpr_width = st.selectbox("CPR WIDTH", ["Any", "Narrow only", "Wide only"])
with col3b:
    width_limit = st.number_input("NARROW WIDTH % <", min_value=0.05, max_value=5.0,
                                   value=NARROW_CPR_THRESHOLD, step=0.05, format="%.2f")
with col4:
    fo_only = st.selectbox("F&O ONLY", ["All stocks"])
with col5:
    min_price = st.number_input("MIN PRICE (₹)", min_value=0, value=0, step=50)

scan_col, reset_col = st.columns([1, 1])
scan_clicked = scan_col.button("▶ Scan Now", type="primary", use_container_width=True)
if reset_col.button("↺ Reset", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

# ---------------------------------------------------------------------------
# Run scan & show results
# ---------------------------------------------------------------------------
if scan_clicked:
    with st.spinner(f"Scanning {index_choice} — {timeframe} CPR..."):
        df = run_scan(list(NIFTY50.keys()), timeframe, min_price, narrow_threshold=width_limit, debug=True)

    if df.empty:
        st.error(
            "⚠️ No data could be fetched for any stock. This usually means "
            "Yahoo Finance (yfinance) couldn't be reached, or the internet "
            "connection / firewall blocked it. Try again in a moment, or "
            "check your internet connection."
        )
        st.stop()

    if sector_choice != "All sectors":
        df = df[df["Sector"] == sector_choice]
    if cpr_width == "Narrow only":
        df = df[df["Narrow_CPR"]]
    elif cpr_width == "Wide only":
        df = df[~df["Narrow_CPR"]]

    inside_df = df[df["Inside_CPR"]]
    narrow_df = df[df["Narrow_CPR"]]
    wide_df = df[~df["Narrow_CPR"]]

    s1, s2, s3, s4, s5 = st.columns(5)
    s1.metric("INSIDE CPR", len(inside_df))
    s2.metric("NARROW CPR", len(narrow_df))
    s3.metric("WIDE CPR", len(wide_df))
    s4.metric("STOCKS SCANNED", len(df))
    s5.metric("LAST SCANNED", datetime.now().strftime("%H:%M:%S"))

    st.success(f"✅ Scan complete — {timeframe} CPR calculated from last completed period.")

    # ---- Main stock table ----
    tab1, tab2 = st.tabs(["📋 Stock-wise Results", "🏭 Sector-wise CPR Summary"])

    with tab1:
        st.dataframe(
            df.drop(columns=["Inside_CPR", "Narrow_CPR"]),
            use_container_width=True,
            hide_index=True,
        )
        dl1, dl2 = st.columns(2)
        csv = df.drop(columns=["Inside_CPR", "Narrow_CPR"]).to_csv(index=False).encode("utf-8")
        dl1.download_button("⬇ CSV", csv, "cpr_scan.csv", "text/csv", use_container_width=True)
        buf = io.BytesIO()
        df.drop(columns=["Inside_CPR", "Narrow_CPR"]).to_excel(buf, index=False, engine="openpyxl")
        dl2.download_button("⬇ Excel", buf.getvalue(), "cpr_scan.xlsx", use_container_width=True)

    with tab2:
        st.subheader(f"Sector-wise Narrow CPR — {timeframe}")

        # For sector tab, always scan full unfiltered data across both Weekly & Monthly
        with st.spinner("Loading Weekly + Monthly sector data..."):
            df_w = run_scan(list(NIFTY50.keys()), "Weekly",  0, narrow_threshold=width_limit)
            df_m = run_scan(list(NIFTY50.keys()), "Monthly", 0, narrow_threshold=width_limit)

        def sector_summary(scan_df, label):
            if scan_df.empty:
                return pd.DataFrame()
            grp = scan_df.groupby("Sector").agg(
                Total_Stocks=("Symbol", "count"),
                Narrow_Stocks=("Narrow_CPR", "sum"),
                Inside_Stocks=("Inside_CPR", "sum"),
                Avg_Width=("Width %", "mean"),
            ).reset_index()
            grp["Narrow_%"] = (grp["Narrow_Stocks"] / grp["Total_Stocks"] * 100).round(1)
            grp["Sector_CPR"] = grp["Narrow_%"].apply(
                lambda x: "🟢 Strong Narrow" if x >= 60 else ("🟡 Mixed" if x >= 30 else "🔴 Wide")
            )
            grp["Avg_Width"] = grp["Avg_Width"].round(3)
            grp = grp.sort_values("Narrow_%", ascending=False)
            grp.columns = ["Sector", f"Total", f"Narrow", f"Inside",
                           f"Avg Width %", f"Narrow %", f"Sector Status ({label})"]
            return grp

        col_w, col_m = st.columns(2)

        with col_w:
            st.markdown("### 📅 Weekly CPR")
            sw = sector_summary(df_w, "Weekly")
            if not sw.empty:
                st.dataframe(sw, use_container_width=True, hide_index=True)
                st.markdown("**🟢 Strong Narrow** = 60%+ stocks narrow | **🟡 Mixed** = 30–60% | **🔴 Wide** = <30%")
            else:
                st.warning("No weekly data")

        with col_m:
            st.markdown("### 📆 Monthly CPR")
            sm = sector_summary(df_m, "Monthly")
            if not sm.empty:
                st.dataframe(sm, use_container_width=True, hide_index=True)
            else:
                st.warning("No monthly data")

else:
    st.info("Click **Scan Now** to load data.")