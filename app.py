import streamlit as st
import yfinance as yf
import sqlite3
import json
import os
from datetime import datetime, timedelta
import time

TOP_SP500 = [
    "AAPL", "MSFT", "NVDA", "AMZN", "META", "GOOGL", "GOOG", "BRK-B",
    "LLY", "AVGO", "JPM", "TSLA", "UNH", "XOM", "V", "MA", "PG",
    "COST", "JNJ", "HD", "ABBV", "WMT", "NFLX", "BAC", "KO",
    "MRK", "CVX", "CRM", "AMD", "PEP", "LIN", "TMO", "ADBE",
    "ACN", "MCD", "CSCO", "ABT", "DHR", "TXN", "WFC", "PM",
    "INTC", "CMCSA", "VZ", "NEE", "RTX", "ORCL", "IBM", "QCOM", "AMGN",
    "ISRG", "NOW", "GE", "INTU", "CAT", "BKNG", "AMAT", "T", "AXP",
    "SPGI", "GS", "SYK", "BLK", "UBER", "MDLZ", "PLD", "SCHW", "LRCX",
    "DE", "CB", "GILD", "MMC", "ADP", "CI", "BMY", "AMT", "VRTX",
    "MO", "SO", "DUK", "REGN", "ICE", "CL", "SHW", "CME", "PYPL",
    "PGR", "EOG", "BSX", "SNPS", "APD", "ZTS", "ITW", "CDNS", "NOC",
    "FDX", "TGT", "WM", "CSX", "EMR", "MCK", "KLAC", "USB", "PNC",
    "MAR", "GD", "SLB", "FCX", "AJG", "HCA", "WELL", "ROP", "AFL",
    "GM", "TRV", "NSC", "ORLY", "OXY", "SPG", "FTNT", "DLR", "MNST",
    "SRE", "PSA", "AEP", "D", "KMB", "CTAS", "HLT", "CARR", "O",
    "MCHP", "BK", "KMI", "CCI", "TEL", "AIG", "PAYX", "MPC", "ALL",
    "JCI", "A", "DHI", "CMG", "F", "EW", "LHX", "GIS", "COF",
    "DOW", "IDXX", "OKE", "MSI", "NUE", "PCAR", "AZO", "EA", "BKR",
    "STZ", "FAST", "CTSH", "PRU", "VRSK", "KDP", "PEG", "MSCI", "YUM",
    "FANG", "COR", "XEL", "HES", "ED", "PCG", "WEC", "AWK", "EXC",
    "GEHC", "OTIS", "DXCM", "DD", "CTVA", "HAL", "ACGL", "ON", "RMD",
    "CDW", "BIIB", "MLM", "ANSS", "HPQ", "KEYS", "TTWO", "IFF", "DVN",
    "PPG", "ROK", "WBD", "TDY", "TRGP", "VMC", "DOV", "GPN", "MPWR",
    "CSGP", "MTD", "CPAY", "EFX", "FTV", "WAB", "CHD", "BR", "HPE",
    "WST", "PHM", "IR", "ZBRA", "TYL", "STE", "BAX", "ES"
]

DB_PATH = "recovery_bot.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS crash_events (
            ticker TEXT,
            crash_date TEXT,
            crash_low REAL,
            drop_pct REAL,
            stability_days INTEGER DEFAULT 0,
            stability_confirmed INTEGER DEFAULT 0,
            created_at TEXT,
            PRIMARY KEY (ticker, crash_date)
        )
    """)
    conn.commit()
    conn.close()


def save_crash_event(ticker, crash_date, crash_low, drop_pct):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT OR IGNORE INTO crash_events (ticker, crash_date, crash_low, drop_pct, stability_days, stability_confirmed, created_at)
        VALUES (?, ?, ?, ?, 0, 0, ?)
    """, (ticker, crash_date, crash_low, drop_pct, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def update_stability(ticker, crash_date, stability_days, confirmed):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        UPDATE crash_events SET stability_days = ?, stability_confirmed = ?
        WHERE ticker = ? AND crash_date = ?
    """, (stability_days, int(confirmed), ticker, crash_date))
    conn.commit()
    conn.close()


def get_stored_crash_events():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT ticker, crash_date, crash_low, drop_pct, stability_days, stability_confirmed FROM crash_events")
    rows = c.fetchall()
    conn.close()
    return {(r[0], r[1]): {"crash_low": r[2], "drop_pct": r[3], "stability_days": r[4], "stability_confirmed": r[5]} for r in rows}


def get_vix():
    try:
        vix = yf.Ticker("^VIX")
        hist = vix.history(period="5d")
        if hist.empty:
            return None, "VIX data returned empty results"
        return round(hist["Close"].iloc[-1], 2), None
    except Exception as e:
        return None, f"VIX fetch failed: {str(e)}"


def check_stability(hist, crash_date_str, crash_low):
    after_crash = hist[hist.index > crash_date_str]
    if len(after_crash) == 0:
        return 0, False

    first_5 = after_crash.head(5)
    consecutive = 0
    for j in range(len(first_5)):
        if first_5["Close"].iloc[j] >= crash_low:
            consecutive += 1
        else:
            consecutive = 0

    stability_confirmed = consecutive >= 5 and len(first_5) >= 5
    return min(consecutive, len(first_5)), stability_confirmed


def scan_ticker(ticker, stored_events):
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period="1y")
        if hist.empty or len(hist) < 200:
            return None, None

        last_30 = hist.tail(30)
        current_price = hist["Close"].iloc[-1]
        ma_200 = hist["Close"].rolling(window=200).mean().iloc[-1]

        new_crash_events = []
        for i in range(1, len(last_30)):
            prev_close = last_30["Close"].iloc[i - 1]
            day_close = last_30["Close"].iloc[i]
            day_low = last_30["Low"].iloc[i]
            drop_pct = ((day_close - prev_close) / prev_close) * 100

            if drop_pct <= -10:
                crash_date = last_30.index[i].strftime("%Y-%m-%d")
                new_crash_events.append({
                    "crash_date": crash_date,
                    "crash_low": round(day_low, 2),
                    "drop_pct": round(drop_pct, 2)
                })

        all_events = {}
        for key, val in stored_events.items():
            if key[0] == ticker:
                all_events[key[1]] = {"crash_low": val["crash_low"], "drop_pct": val["drop_pct"]}

        for event in new_crash_events:
            if event["crash_date"] not in all_events:
                all_events[event["crash_date"]] = {"crash_low": event["crash_low"], "drop_pct": event["drop_pct"]}
                save_crash_event(ticker, event["crash_date"], event["crash_low"], event["drop_pct"])

        if not all_events:
            return None, None

        results = []
        for crash_date_str, event_data in all_events.items():
            crash_low = event_data["crash_low"]

            stability_days, stability_confirmed = check_stability(hist, crash_date_str, crash_low)
            update_stability(ticker, crash_date_str, stability_days, stability_confirmed)

            within_200ma = abs(current_price - ma_200) / ma_200 <= 0.03

            results.append({
                "ticker": ticker,
                "current_price": round(current_price, 2),
                "crash_date": crash_date_str,
                "crash_low": crash_low,
                "drop_pct": event_data["drop_pct"],
                "stability_days": stability_days,
                "stability_confirmed": stability_confirmed,
                "ma_200": round(ma_200, 2),
                "within_200ma": within_200ma
            })

        return results, None

    except Exception as e:
        return None, f"{ticker}: {str(e)}"


def run_scan():
    init_db()

    progress_bar = st.progress(0, text="Initializing scan...")
    status_text = st.empty()

    status_text.markdown("**Checking market volatility (VIX)...**")
    vix_value, vix_error = get_vix()
    time.sleep(0.3)

    stored_events = get_stored_crash_events()

    all_signals = []
    all_pending = []
    errors = []

    if vix_error:
        errors.append(vix_error)

    total = len(TOP_SP500)
    for idx, ticker in enumerate(TOP_SP500):
        progress = (idx + 1) / total
        progress_bar.progress(progress, text=f"Scanning {ticker}... ({idx + 1}/{total})")
        status_text.markdown(f"**Analyzing {ticker}**")

        result, error = scan_ticker(ticker, stored_events)
        if error:
            errors.append(error)
        if result:
            for r in result:
                r["vix"] = vix_value
                r["vix_above_25"] = vix_value is not None and vix_value >= 25

                if r["stability_confirmed"] and r["within_200ma"] and r["vix_above_25"]:
                    all_signals.append(r)
                else:
                    all_pending.append(r)

    progress_bar.progress(1.0, text="Scan complete!")
    status_text.empty()

    return all_signals, all_pending, vix_value, errors


st.set_page_config(
    page_title="Recovery Signal Bot",
    page_icon="🚀",
    layout="centered",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    .stApp {
        background-color: #0a0a0f;
        font-family: 'Inter', sans-serif;
    }

    .main-header {
        text-align: center;
        padding: 1.5rem 0 0.5rem 0;
    }

    .main-header h1 {
        font-size: 1.6rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00d4ff, #7b2ff7);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }

    .main-header p {
        color: #6b7280;
        font-size: 0.85rem;
    }

    .signal-card {
        background: linear-gradient(135deg, #0d2818 0%, #0a1f14 100%);
        border: 1px solid #166534;
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 0.75rem;
    }

    .signal-card .ticker {
        font-size: 1.3rem;
        font-weight: 800;
        color: #4ade80;
    }

    .signal-card .price {
        font-size: 1.1rem;
        font-weight: 600;
        color: #ffffff;
    }

    .signal-card .detail {
        font-size: 0.78rem;
        color: #9ca3af;
        margin-top: 0.3rem;
    }

    .signal-card .badge {
        display: inline-block;
        background: #166534;
        color: #4ade80;
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 0.7rem;
        font-weight: 600;
        margin-top: 0.3rem;
    }

    .pending-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16162a 100%);
        border: 1px solid #374151;
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 0.75rem;
    }

    .pending-card .ticker {
        font-size: 1.2rem;
        font-weight: 700;
        color: #fbbf24;
    }

    .pending-card .price {
        font-size: 1rem;
        font-weight: 600;
        color: #e5e7eb;
    }

    .pending-card .detail {
        font-size: 0.78rem;
        color: #6b7280;
        margin-top: 0.3rem;
    }

    .pending-card .badge-pending {
        display: inline-block;
        background: #78350f;
        color: #fbbf24;
        padding: 2px 8px;
        border-radius: 6px;
        font-size: 0.7rem;
        font-weight: 600;
        margin-top: 0.3rem;
    }

    .section-title {
        font-size: 1rem;
        font-weight: 700;
        margin: 1.5rem 0 0.75rem 0;
        padding-bottom: 0.4rem;
        border-bottom: 2px solid;
    }

    .section-title.green {
        color: #4ade80;
        border-color: #166534;
    }

    .section-title.yellow {
        color: #fbbf24;
        border-color: #78350f;
    }

    .vix-box {
        background: #1a1a2e;
        border: 1px solid #374151;
        border-radius: 10px;
        padding: 0.8rem;
        text-align: center;
        margin: 0.75rem 0;
    }

    .vix-box .label {
        color: #6b7280;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    .vix-box .value {
        font-size: 1.5rem;
        font-weight: 800;
        margin-top: 0.2rem;
    }

    .vix-high { color: #ef4444; }
    .vix-low { color: #4ade80; }

    .no-signals {
        text-align: center;
        color: #6b7280;
        padding: 2rem 1rem;
        font-size: 0.9rem;
    }

    .scan-btn-wrap {
        text-align: center;
        margin: 1.5rem 0;
    }

    div.stButton > button {
        background: linear-gradient(135deg, #7b2ff7 0%, #00d4ff 100%);
        color: white;
        font-size: 1.1rem;
        font-weight: 700;
        padding: 0.9rem 2rem;
        border: none;
        border-radius: 12px;
        width: 100%;
        max-width: 400px;
        cursor: pointer;
        transition: all 0.3s ease;
    }

    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(123, 47, 247, 0.4);
    }

    .info-bar {
        background: #111827;
        border: 1px solid #1f2937;
        border-radius: 8px;
        padding: 0.6rem 0.8rem;
        margin: 0.5rem 0;
        font-size: 0.78rem;
        color: #9ca3af;
    }

    .stProgress > div > div > div {
        background: linear-gradient(90deg, #7b2ff7, #00d4ff);
    }

    header[data-testid="stHeader"] {
        background-color: #0a0a0f;
    }

    .block-container {
        padding-top: 1rem;
        max-width: 480px;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="main-header">
    <h1>RECOVERY SIGNAL BOT</h1>
    <p>Mega-Cap Crash Recovery Scanner</p>
</div>
""", unsafe_allow_html=True)

if "scan_results" not in st.session_state:
    st.session_state.scan_results = None
if "last_scan" not in st.session_state:
    st.session_state.last_scan = None

col1, col2, col3 = st.columns([0.1, 0.8, 0.1])
with col2:
    scan_clicked = st.button("🚀 SCAN FOR RECOVERY PICKS", use_container_width=True)

if scan_clicked:
    signals, pending, vix, errors = run_scan()
    st.session_state.scan_results = {
        "signals": signals,
        "pending": pending,
        "vix": vix,
        "errors": errors
    }
    st.session_state.last_scan = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

if st.session_state.scan_results:
    results = st.session_state.scan_results
    vix = results["vix"]

    st.markdown(f"""
    <div class="info-bar">
        📊 Last scan: {st.session_state.last_scan} &nbsp;|&nbsp; 
        Scanned: {len(TOP_SP500)} tickers
    </div>
    """, unsafe_allow_html=True)

    if results.get("errors"):
        error_items = "".join([f"<li>{e}</li>" for e in results["errors"]])
        st.markdown(f"""
        <div style="background:#1c1017; border:1px solid #7f1d1d; border-radius:8px; padding:0.6rem 0.8rem; margin:0.5rem 0; font-size:0.78rem; color:#fca5a5;">
            ⚠️ <strong>Warnings:</strong>
            <ul style="margin:0.3rem 0 0 1rem; padding:0;">{error_items}</ul>
        </div>
        """, unsafe_allow_html=True)

    vix_class = "vix-high" if vix and vix >= 25 else "vix-low"
    vix_display = f"{vix}" if vix else "N/A"
    vix_status = "ELEVATED ⚠️" if vix and vix >= 25 else "NORMAL ✅"

    st.markdown(f"""
    <div class="vix-box">
        <div class="label">CBOE Volatility Index (VIX)</div>
        <div class="value {vix_class}">{vix_display}</div>
        <div class="label">{vix_status}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-title green">🟢 ACTIVE BUY SIGNALS</div>', unsafe_allow_html=True)

    if results["signals"]:
        for s in results["signals"]:
            st.markdown(f"""
            <div class="signal-card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span class="ticker">{s['ticker']}</span>
                    <span class="price">${s['current_price']}</span>
                </div>
                <div class="detail">
                    Support: ${s['crash_low']} &nbsp;|&nbsp; 
                    200MA: ${s['ma_200']} &nbsp;|&nbsp; 
                    Drop: {s['drop_pct']}%
                </div>
                <div class="detail">
                    Crash Date: {s['crash_date']}
                </div>
                <span class="badge">✅ ALL CONDITIONS MET</span>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="no-signals">
            No active buy signals at this time.<br>
            <span style="font-size:0.8rem;">All 4 conditions must be met: 10%+ crash, 5-day stability, VIX ≥ 25, within 3% of 200MA</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-title yellow">🟡 PENDING WATCHLIST</div>', unsafe_allow_html=True)

    if results["pending"]:
        for p in results["pending"]:
            reasons = []
            if not p["stability_confirmed"]:
                reasons.append(f"Stability: {p['stability_days']}/5 days")
            if not p["within_200ma"]:
                reasons.append("Not near 200MA")
            if not p["vix_above_25"]:
                reasons.append(f"VIX too low ({p['vix']})")

            reason_text = " · ".join(reasons)

            st.markdown(f"""
            <div class="pending-card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span class="ticker">{p['ticker']}</span>
                    <span class="price">${p['current_price']}</span>
                </div>
                <div class="detail">
                    Crash Low: ${p['crash_low']} &nbsp;|&nbsp; 
                    Drop: {p['drop_pct']}% &nbsp;|&nbsp;
                    {p['crash_date']}
                </div>
                <span class="badge-pending">⏳ {reason_text}</span>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="no-signals">
            No pending watchlist items found.<br>
            <span style="font-size:0.8rem;">Stocks with a 10%+ single-day drop will appear here.</span>
        </div>
        """, unsafe_allow_html=True)

else:
    st.markdown("""
    <div style="text-align:center; color:#6b7280; padding:2rem 1rem; margin-top:1rem;">
        <div style="font-size:2.5rem; margin-bottom:0.5rem;">📈</div>
        <div style="font-size:0.9rem; font-weight:500;">Press the button above to scan the top 200 S&P 500 stocks for crash recovery signals.</div>
        <div style="font-size:0.75rem; margin-top:0.8rem; color:#4b5563;">
            <strong>How it works:</strong><br>
            1️⃣ Detects 10%+ single-day crashes<br>
            2️⃣ Checks for 5-day price stability<br>
            3️⃣ Verifies VIX ≥ 25 (elevated fear)<br>
            4️⃣ Confirms price near 200-day MA
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("""
<div style="text-align:center; color:#374151; font-size:0.65rem; padding:2rem 0 1rem 0;">
    Recovery Signal Bot · For educational purposes only · Not financial advice
</div>
""", unsafe_allow_html=True)
