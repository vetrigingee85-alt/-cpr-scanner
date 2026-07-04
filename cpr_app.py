"""
Inside / Narrow CPR Scanner — Streamlit Web App
"""
import io
import pandas as pd
import streamlit as st
import yfinance as yf
from datetime import datetime

st.set_page_config(page_title="Inside CPR Scanner", layout="wide")

# ---------------------------------------------------------------------------
# Stock universe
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
BANKNIFTY = {
    "HDFCBANK.NS": "HDFC Bank", "ICICIBANK.NS": "ICICI Bank",
    "KOTAKBANK.NS": "Kotak Mahindra Bank", "AXISBANK.NS": "Axis Bank",
    "SBIN.NS": "State Bank of India", "INDUSINDBK.NS": "IndusInd Bank",
    "BANKBARODA.NS": "Bank of Baroda", "PNB.NS": "Punjab National Bank",
    "FEDERALBNK.NS": "Federal Bank", "IDFCFIRSTB.NS": "IDFC First Bank",
    "BANDHANBNK.NS": "Bandhan Bank", "AUBANK.NS": "AU Small Finance Bank",
}
MIDCAP50 = {
    "ABCAPITAL.NS": "Aditya Birla Capital", "ASTRAL.NS": "Astral Ltd",
    "AUROPHARMA.NS": "Aurobindo Pharma", "BALKRISIND.NS": "Balkrishna Industries",
    "BATAINDIA.NS": "Bata India", "BERGEPAINT.NS": "Berger Paints",
    "BIOCON.NS": "Biocon", "CANBK.NS": "Canara Bank",
    "CHOLAFIN.NS": "Cholamandalam Finance", "COFORGE.NS": "Coforge",
    "COLPAL.NS": "Colgate Palmolive", "CONCOR.NS": "Container Corp",
    "CROMPTON.NS": "Crompton Greaves", "DALBHARAT.NS": "Dalmia Bharat",
    "DEEPAKNTR.NS": "Deepak Nitrite", "DIVISLAB.NS": "Divi's Labs",
    "DIXON.NS": "Dixon Technologies", "GODREJCP.NS": "Godrej Consumer",
    "GODREJPROP.NS": "Godrej Properties", "HAL.NS": "Hindustan Aeronautics",
    "HAVELLS.NS": "Havells India", "INDHOTEL.NS": "Indian Hotels",
    "IRCTC.NS": "IRCTC", "JUBLFOOD.NS": "Jubilant Foodworks",
    "KPITTECH.NS": "KPIT Technologies", "LTTS.NS": "L&T Technology",
    "LUPIN.NS": "Lupin", "MPHASIS.NS": "Mphasis",
    "MRF.NS": "MRF", "OBEROIRLTY.NS": "Oberoi Realty",
    "OFSS.NS": "Oracle Financial", "PAGEIND.NS": "Page Industries",
    "PERSISTENT.NS": "Persistent Systems", "PETRONET.NS": "Petronet LNG",
    "PIIND.NS": "PI Industries", "POLYCAB.NS": "Polycab India",
    "PVRINOX.NS": "PVR Inox", "VOLTAS.NS": "Voltas",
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
    "BANKBARODA.NS": "Banking", "PNB.NS": "Banking",
    "FEDERALBNK.NS": "Banking", "IDFCFIRSTB.NS": "Banking",
    "BANDHANBNK.NS": "Banking", "AUBANK.NS": "Banking",
    "ABCAPITAL.NS": "Finance", "ASTRAL.NS": "Infra",
    "AUROPHARMA.NS": "Pharma", "BALKRISIND.NS": "Auto",
    "BATAINDIA.NS": "Consumer", "BERGEPAINT.NS": "Paints",
    "BIOCON.NS": "Pharma", "CANBK.NS": "Banking",
    "CHOLAFIN.NS": "Finance", "COFORGE.NS": "IT",
    "COLPAL.NS": "FMCG", "CONCOR.NS": "Logistics",
    "CROMPTON.NS": "Consumer", "DALBHARAT.NS": "Cement",
    "DEEPAKNTR.NS": "Chemicals", "DIVISLAB.NS": "Pharma",
    "DIXON.NS": "Electronics", "GODREJCP.NS": "FMCG",
    "GODREJPROP.NS": "Realty", "HAL.NS": "Defence",
    "HAVELLS.NS": "Electronics", "INDHOTEL.NS": "Hotels",
    "IRCTC.NS": "Travel", "JUBLFOOD.NS": "FMCG",
    "KPITTECH.NS": "IT", "LTTS.NS": "IT",
    "LUPIN.NS": "Pharma", "MPHASIS.NS": "IT",
    "MRF.NS": "Auto", "OBEROIRLTY.NS": "Realty",
    "OFSS.NS": "IT", "PAGEIND.NS": "Consumer",
    "PERSISTENT.NS": "IT", "PETRONET.NS": "Energy",
    "PIIND.NS": "Chemicals", "POLYCAB.NS": "Electronics",
    "PVRINOX.NS": "Entertainment", "VOLTAS.NS": "Consumer",
}
INDEX_MAP = {
    "Nifty 50": NIFTY50,
    "Bank Nifty": BANKNIFTY,
    "Nifty Midcap 50": MIDCAP50,
    "All (Nifty 50 + Bank Nifty + Midcap)": {**NIFTY50, **BANKNIFTY, **MIDCAP50},
}
ALL_SYMBOLS = {**NIFTY50, **BANKNIFTY, **MIDCAP50}
NARROW_CPR_THRESHOLD = 0.10

# ---------------------------------------------------------------------------
# CPR math — defined FIRST so all functions below can use it
# ---------------------------------------------------------------------------
def calc_cpr(high, low, close):
    pivot = (high + low + close) / 3
    bc    = (high + low) / 2
    tc    = (pivot - bc) + pivot
    return pivot, max(tc, bc), min(tc, bc)

# ---------------------------------------------------------------------------
# Data fetch
# ---------------------------------------------------------------------------
@st.cache_data(ttl=900, show_spinner=False)
def get_period_ohlc(symbol, timeframe):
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
        resampled = df.resample("W-FRI").agg({"High":"max","Low":"min","Close":"last"})
    else:
        resampled = df.resample("ME").agg({"High":"max","Low":"min","Close":"last"})
    return resampled.dropna().tail(2)

# ---------------------------------------------------------------------------
# Scan
# ---------------------------------------------------------------------------
def scan_symbol(symbol, timeframe, narrow_threshold=NARROW_CPR_THRESHOLD):
    data = get_period_ohlc(symbol, timeframe)
    if data is None or len(data) < 2:
        return None
    prev_row, curr_row = data.iloc[-2], data.iloc[-1]
    prev_pivot, prev_tc, prev_bc = calc_cpr(prev_row["High"], prev_row["Low"], prev_row["Close"])
    curr_pivot, curr_tc, curr_bc = calc_cpr(curr_row["High"], curr_row["Low"], curr_row["Close"])
    width_pct = abs(curr_tc - curr_bc) / curr_pivot * 100
    try:
        live = yf.Ticker(symbol).fast_info
        cmp_price  = live.get("lastPrice") or curr_row["Close"]
        prev_close = live.get("previousClose") or curr_row["Close"]
        chg_pct = ((cmp_price - prev_close) / prev_close) * 100 if prev_close else 0
    except Exception:
        cmp_price, chg_pct = curr_row["Close"], 0.0
    category = "Narrow" if width_pct < narrow_threshold else ("Medium" if width_pct < narrow_threshold*2 else "Wide")
    return {
        "Symbol": symbol.replace(".NS",""),
        "Company": ALL_SYMBOLS.get(symbol, symbol),
        "Sector":  SECTOR_MAP.get(symbol, "Other"),
        "CMP (₹)": round(float(cmp_price), 2),
        "Chg %":   round(float(chg_pct), 2),
        "Pivot":   round(curr_pivot, 2),
        "Curr. TC":round(curr_tc, 2),
        "Curr. BC":round(curr_bc, 2),
        "Prev. TC":round(prev_tc, 2),
        "Prev. BC":round(prev_bc, 2),
        "Width %": round(width_pct, 3),
        "Category":category,
        "Inside_CPR": (curr_tc <= prev_tc) and (curr_bc >= prev_bc),
        "Narrow_CPR": category == "Narrow",
    }

def run_scan(symbols, timeframe, min_price=0.0, narrow_threshold=NARROW_CPR_THRESHOLD, debug=False):
    rows, errors = [], []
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
# Historical scan — Last period Narrow CPR → This period performance
# ---------------------------------------------------------------------------
@st.cache_data(ttl=1800, show_spinner=False)
def historical_narrow_scan(symbols, timeframe, narrow_threshold):
    """
    Check: Was CPR Narrow last period? If yes, how did THIS period perform?
    Returns a clear table: Stock | Last Period Width% | This Period Return% | Status
    """
    period_map = {"Daily": "30d", "Weekly": "1y", "Monthly": "2y"}
    results = []
    for symbol in symbols:
        try:
            df = yf.download(symbol, period=period_map[timeframe], interval="1d",
                             progress=False, auto_adjust=False)
            if df.empty or len(df) < 5:
                continue
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            if timeframe == "Daily":
                resampled = df[["High","Low","Close","Open"]].copy()
            elif timeframe == "Weekly":
                resampled = df.resample("W-FRI").agg(
                    {"High":"max","Low":"min","Close":"last","Open":"first"})
            else:
                resampled = df.resample("ME").agg(
                    {"High":"max","Low":"min","Close":"last","Open":"first"})
            resampled = resampled.dropna()
            if len(resampled) < 3:
                continue

            # Period T-2 OHLC → calc CPR for T-1
            # Period T-1 = "last period" (narrow check)
            # Period T   = "this period" (performance)
            p_prev = resampled.iloc[-3]
            p_last = resampled.iloc[-2]
            p_curr = resampled.iloc[-1]

            _, last_tc, last_bc = calc_cpr(p_prev["High"], p_prev["Low"], p_prev["Close"])
            last_pivot, _, _    = calc_cpr(p_last["High"], p_last["Low"], p_last["Close"])
            last_width = abs(last_tc - last_bc) / last_pivot * 100

            if last_width >= narrow_threshold:
                continue  # was NOT narrow last period, skip

            # This period return (Open to Close)
            this_return = (p_curr["Close"] - p_curr["Open"]) / p_curr["Open"] * 100
            # This period High-Low range
            this_range  = (p_curr["High"] - p_curr["Low"]) / p_curr["Open"] * 100

            period_label = {
                "Daily": "Yesterday", "Weekly": "Last Week", "Monthly": "Last Month"
            }[timeframe]
            curr_label = {
                "Daily": "Today", "Weekly": "This Week", "Monthly": "This Month"
            }[timeframe]

            results.append({
                "Symbol":   symbol.replace(".NS",""),
                "Company":  ALL_SYMBOLS.get(symbol, symbol),
                "Sector":   SECTOR_MAP.get(symbol, "Other"),
                f"{period_label} Width %": round(last_width, 3),
                f"{curr_label} Return %":  round(float(this_return), 2),
                f"{curr_label} Range %":   round(float(this_range), 2),
                "Performance": "✅ Trending Up" if this_return > 1 else (
                               "❌ Trending Down" if this_return < -1 else "↔️ Sideways"),
            })
        except Exception:
            continue
    return pd.DataFrame(results)

# ---------------------------------------------------------------------------
# Backtest — calc_cpr is defined above, so no issue now
# ---------------------------------------------------------------------------
@st.cache_data(ttl=1800, show_spinner=False)
def backtest_narrow_cpr(symbols, timeframe, narrow_threshold, lookback_periods=8):
    period_map = {"Daily": "90d", "Weekly": "2y", "Monthly": "3y"}
    results = []
    for symbol in symbols:
        try:
            df = yf.download(symbol, period=period_map[timeframe], interval="1d",
                             progress=False, auto_adjust=False)
            if df.empty or len(df) < 10:
                continue
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            if timeframe == "Daily":
                resampled = df[["High","Low","Close","Open"]].copy()
            elif timeframe == "Weekly":
                resampled = df.resample("W-FRI").agg({"High":"max","Low":"min","Close":"last","Open":"first"})
            else:
                resampled = df.resample("ME").agg({"High":"max","Low":"min","Close":"last","Open":"first"})
            resampled = resampled.dropna()
            if len(resampled) < lookback_periods + 2:
                continue
            recent = resampled.iloc[-(lookback_periods+2):]
            for i in range(len(recent)-2):
                prev = recent.iloc[i]
                curr = recent.iloc[i+1]
                nxt  = recent.iloc[i+2]
                _, curr_tc, curr_bc = calc_cpr(prev["High"], prev["Low"], prev["Close"])
                curr_pivot, _, _    = calc_cpr(curr["High"], curr["Low"], curr["Close"])
                width_pct = abs(curr_tc - curr_bc) / curr_pivot * 100
                if width_pct >= narrow_threshold:
                    continue
                ret = (nxt["Close"] - nxt["Open"]) / nxt["Open"] * 100
                results.append({
                    "Symbol": symbol.replace(".NS",""),
                    "Company": ALL_SYMBOLS.get(symbol, symbol),
                    "Period": str(curr.name.date()) if hasattr(curr.name,"date") else str(curr.name),
                    "Width %": round(width_pct, 3),
                    "Next Return %": round(float(ret), 2),
                    "Direction": "✅ Up" if ret > 0 else "❌ Down",
                })
        except Exception:
            continue
    return pd.DataFrame(results)

# ---------------------------------------------------------------------------
# UI
# ---------------------------------------------------------------------------
st.markdown("""
    <div style="background:#0c1c33;padding:24px 28px;border-radius:10px;margin-bottom:18px;">
        <h1 style="color:white;margin-bottom:4px;">Inside CPR Scanner</h1>
        <p style="color:#9fb0c9;margin:0;">Scans stocks where current period CPR fits inside the previous period CPR</p>
    </div>""", unsafe_allow_html=True)

timeframe = st.radio("TIMEFRAME", ["Daily","Weekly","Monthly"], horizontal=True, index=1)
st.divider()

col1,col2,col3,col3b,col4,col5 = st.columns(6)
with col1: index_choice  = st.selectbox("INDEX",  list(INDEX_MAP.keys()))
with col2: sector_choice = st.selectbox("SECTOR", ["All sectors"]+sorted(set(SECTOR_MAP.values())))
with col3: cpr_width     = st.selectbox("CPR WIDTH", ["Any","Narrow only","Wide only"])
with col3b: width_limit  = st.number_input("NARROW WIDTH % <", min_value=0.05, max_value=5.0,
                                            value=NARROW_CPR_THRESHOLD, step=0.05, format="%.2f")
with col4: fo_only       = st.selectbox("F&O ONLY", ["All stocks"])
with col5: min_price     = st.number_input("MIN PRICE (₹)", min_value=0, value=0, step=50)

scan_col, reset_col = st.columns(2)
scan_clicked = scan_col.button("▶ Scan Now", type="primary", use_container_width=True)
if reset_col.button("↺ Reset", use_container_width=True):
    st.cache_data.clear(); st.rerun()

if scan_clicked:
    selected_stocks = INDEX_MAP[index_choice]
    with st.spinner(f"Scanning {index_choice} — {timeframe} CPR..."):
        df = run_scan(list(selected_stocks.keys()), timeframe, min_price, width_limit, debug=True)

    if df.empty:
        st.error("⚠️ No data fetched. Check internet connection and try again."); st.stop()

    if sector_choice != "All sectors": df = df[df["Sector"]==sector_choice]
    if cpr_width == "Narrow only":     df = df[df["Narrow_CPR"]]
    elif cpr_width == "Wide only":     df = df[~df["Narrow_CPR"]]

    s1,s2,s3,s4,s5 = st.columns(5)
    s1.metric("INSIDE CPR",    len(df[df["Inside_CPR"]]))
    s2.metric("NARROW CPR",    len(df[df["Narrow_CPR"]]))
    s3.metric("WIDE CPR",      len(df[~df["Narrow_CPR"]]))
    s4.metric("STOCKS SCANNED",len(df))
    s5.metric("LAST SCANNED",  datetime.now().strftime("%H:%M:%S"))
    st.success(f"✅ Scan complete — {timeframe} CPR calculated from last completed period.")

    tab1, tab2, tab3, tab4 = st.tabs(["📋 Stock-wise Results","🏭 Sector-wise CPR Summary","🔁 Backtest — Narrow CPR Performance","📅 Historical — Last Period Narrow → This Period"])

    with tab1:
        st.dataframe(df.drop(columns=["Inside_CPR","Narrow_CPR"]), use_container_width=True, hide_index=True)
        d1,d2 = st.columns(2)
        csv = df.drop(columns=["Inside_CPR","Narrow_CPR"]).to_csv(index=False).encode("utf-8")
        d1.download_button("⬇ CSV",   csv, "cpr_scan.csv","text/csv", use_container_width=True)
        buf = io.BytesIO()
        df.drop(columns=["Inside_CPR","Narrow_CPR"]).to_excel(buf, index=False, engine="openpyxl")
        d2.download_button("⬇ Excel", buf.getvalue(), "cpr_scan.xlsx", use_container_width=True)

    with tab2:
        st.subheader(f"Sector-wise Narrow CPR — {timeframe}")
        with st.spinner("Loading Weekly + Monthly sector data..."):
            df_w = run_scan(list(selected_stocks.keys()), "Weekly",  0, width_limit)
            df_m = run_scan(list(selected_stocks.keys()), "Monthly", 0, width_limit)
        def sector_summary(scan_df, label):
            if scan_df.empty: return pd.DataFrame()
            grp = scan_df.groupby("Sector").agg(
                Total=("Symbol","count"), Narrow=("Narrow_CPR","sum"),
                Inside=("Inside_CPR","sum"), Avg_Width=("Width %","mean")).reset_index()
            grp["Narrow %"] = (grp["Narrow"]/grp["Total"]*100).round(1)
            grp[f"Status ({label})"] = grp["Narrow %"].apply(
                lambda x: "🟢 Strong Narrow" if x>=60 else ("🟡 Mixed" if x>=30 else "🔴 Wide"))
            grp["Avg_Width"] = grp["Avg_Width"].round(3)
            return grp.sort_values("Narrow %", ascending=False)
        cw, cm = st.columns(2)
        with cw:
            st.markdown("### 📅 Weekly CPR")
            sw = sector_summary(df_w,"Weekly")
            st.dataframe(sw, use_container_width=True, hide_index=True) if not sw.empty else st.warning("No data")
            st.caption("🟢 Strong Narrow = 60%+ | 🟡 Mixed = 30–60% | 🔴 Wide = <30%")
        with cm:
            st.markdown("### 📆 Monthly CPR")
            sm = sector_summary(df_m,"Monthly")
            st.dataframe(sm, use_container_width=True, hide_index=True) if not sm.empty else st.warning("No data")

    with tab3:
        st.subheader("🔁 Backtest — Did Narrow CPR lead to a trend move?")
        st.caption("Last 8 periods where CPR was Narrow → measures next period Open-to-Close return")
        b1, b2 = st.columns(2)
        with b1:
            st.markdown("### 📅 Daily Backtest")
            with st.spinner("Running daily backtest..."):
                bt_d = backtest_narrow_cpr(tuple(selected_stocks.keys()), "Daily", width_limit)
            if not bt_d.empty:
                total = len(bt_d); wins = (bt_d["Next Return %"]>0).sum()
                st.metric("Win Rate", f"{wins/total*100:.1f}%", f"{wins}/{total} periods")
                st.metric("Avg Next-Day Return", f"{bt_d['Next Return %'].mean():.2f}%")
                st.dataframe(bt_d.sort_values("Next Return %",ascending=False), use_container_width=True, hide_index=True)
            else:
                st.info("No narrow CPR periods found for daily backtest")
        with b2:
            st.markdown("### 📆 Weekly Backtest")
            with st.spinner("Running weekly backtest..."):
                bt_w = backtest_narrow_cpr(tuple(selected_stocks.keys()), "Weekly", width_limit)
            if not bt_w.empty:
                total = len(bt_w); wins = (bt_w["Next Return %"]>0).sum()
                st.metric("Win Rate", f"{wins/total*100:.1f}%", f"{wins}/{total} periods")
                st.metric("Avg Next-Week Return", f"{bt_w['Next Return %'].mean():.2f}%")
                st.dataframe(bt_w.sort_values("Next Return %",ascending=False), use_container_width=True, hide_index=True)
            else:
                st.info("No narrow CPR periods found for weekly backtest")

    with tab4:
        tf_label = {"Daily":"Yesterday→Today","Weekly":"Last Week→This Week","Monthly":"Last Month→This Month"}[timeframe]
        st.subheader(f"📅 Historical Narrow CPR Performance — {tf_label}")
        st.caption("Shows only stocks where CPR was Narrow last period — and how they moved THIS period")

        with st.spinner("Checking last period narrow CPR stocks..."):
            hist_df = historical_narrow_scan(tuple(selected_stocks.keys()), timeframe, width_limit)

        if not hist_df.empty:
            up   = (hist_df["Performance"] == "✅ Trending Up").sum()
            down = (hist_df["Performance"] == "❌ Trending Down").sum()
            side = (hist_df["Performance"] == "↔️ Sideways").sum()
            total = len(hist_df)

            h1,h2,h3,h4 = st.columns(4)
            h1.metric("Stocks (was Narrow)", total)
            h2.metric("✅ Trending Up",  up,  f"{up/total*100:.0f}%")
            h3.metric("❌ Trending Down",down, f"{down/total*100:.0f}%")
            h4.metric("↔️ Sideways",    side, f"{side/total*100:.0f}%")

            st.dataframe(
                hist_df.sort_values(list(hist_df.columns)[4], ascending=False),
                use_container_width=True, hide_index=True
            )

            buf2 = io.BytesIO()
            hist_df.to_excel(buf2, index=False, engine="openpyxl")
            st.download_button("⬇ Download Excel", buf2.getvalue(),
                               "historical_narrow_cpr.xlsx", use_container_width=False)
        else:
            st.info(f"No stocks had Narrow CPR last period (width < {width_limit}%). Try increasing the Narrow Width % threshold.")


else:
    st.info("Click **Scan Now** to load data.")
