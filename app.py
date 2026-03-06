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

COMPANY_NAMES = {
    "AAPL": "Apple", "MSFT": "Microsoft", "NVDA": "NVIDIA", "AMZN": "Amazon", "META": "Meta Platforms",
    "GOOGL": "Alphabet A", "GOOG": "Alphabet C", "BRK-B": "Berkshire Hathaway", "LLY": "Eli Lilly",
    "AVGO": "Broadcom", "JPM": "JPMorgan Chase", "TSLA": "Tesla", "UNH": "UnitedHealth",
    "XOM": "ExxonMobil", "V": "Visa", "MA": "Mastercard", "PG": "Procter & Gamble",
    "COST": "Costco", "JNJ": "Johnson & Johnson", "HD": "Home Depot", "ABBV": "AbbVie",
    "WMT": "Walmart", "NFLX": "Netflix", "BAC": "Bank of America", "KO": "Coca-Cola",
    "MRK": "Merck", "CVX": "Chevron", "CRM": "Salesforce", "AMD": "AMD", "PEP": "PepsiCo",
    "LIN": "Linde", "TMO": "Thermo Fisher", "ADBE": "Adobe", "ACN": "Accenture",
    "MCD": "McDonald's", "CSCO": "Cisco", "ABT": "Abbott Labs", "DHR": "Danaher",
    "TXN": "Texas Instruments", "WFC": "Wells Fargo", "PM": "Philip Morris",
    "INTC": "Intel", "CMCSA": "Comcast", "VZ": "Verizon", "NEE": "NextEra Energy",
    "RTX": "RTX Corp", "ORCL": "Oracle", "IBM": "IBM", "QCOM": "Qualcomm", "AMGN": "Amgen",
    "ISRG": "Intuitive Surgical", "NOW": "ServiceNow", "GE": "GE Aerospace", "INTU": "Intuit",
    "CAT": "Caterpillar", "BKNG": "Booking Holdings", "AMAT": "Applied Materials", "T": "AT&T",
    "AXP": "American Express", "SPGI": "S&P Global", "GS": "Goldman Sachs", "SYK": "Stryker",
    "BLK": "BlackRock", "UBER": "Uber", "MDLZ": "Mondelez", "PLD": "Prologis",
    "SCHW": "Charles Schwab", "LRCX": "Lam Research", "DE": "Deere & Co", "CB": "Chubb",
    "GILD": "Gilead Sciences", "MMC": "Marsh McLennan", "ADP": "ADP", "CI": "Cigna",
    "BMY": "Bristol-Myers Squibb", "AMT": "American Tower", "VRTX": "Vertex Pharma",
    "MO": "Altria", "SO": "Southern Company", "DUK": "Duke Energy", "REGN": "Regeneron",
    "ICE": "Intercontinental Exchange", "CL": "Colgate-Palmolive", "SHW": "Sherwin-Williams",
    "CME": "CME Group", "PYPL": "PayPal", "PGR": "Progressive", "EOG": "EOG Resources",
    "BSX": "Boston Scientific", "SNPS": "Synopsys", "APD": "Air Products", "ZTS": "Zoetis",
    "ITW": "Illinois Tool Works", "CDNS": "Cadence Design", "NOC": "Northrop Grumman",
    "FDX": "FedEx", "TGT": "Target", "WM": "Waste Management", "CSX": "CSX Corp",
    "EMR": "Emerson Electric", "MCK": "McKesson", "KLAC": "KLA Corp", "USB": "U.S. Bancorp",
    "PNC": "PNC Financial", "MAR": "Marriott", "GD": "General Dynamics", "SLB": "SLB",
    "FCX": "Freeport-McMoRan", "AJG": "Arthur J. Gallagher", "HCA": "HCA Healthcare",
    "WELL": "Welltower", "ROP": "Roper Technologies", "AFL": "Aflac", "GM": "General Motors",
    "TRV": "Travelers", "NSC": "Norfolk Southern", "ORLY": "O'Reilly Auto", "OXY": "Occidental",
    "SPG": "Simon Property", "FTNT": "Fortinet", "DLR": "Digital Realty", "MNST": "Monster Beverage",
    "SRE": "Sempra", "PSA": "Public Storage", "AEP": "American Electric Power", "D": "Dominion Energy",
    "KMB": "Kimberly-Clark", "CTAS": "Cintas", "HLT": "Hilton", "CARR": "Carrier Global",
    "O": "Realty Income", "MCHP": "Microchip Technology", "BK": "Bank of New York Mellon",
    "KMI": "Kinder Morgan", "CCI": "Crown Castle", "TEL": "TE Connectivity", "AIG": "AIG",
    "PAYX": "Paychex", "MPC": "Marathon Petroleum", "ALL": "Allstate", "JCI": "Johnson Controls",
    "A": "Agilent", "DHI": "D.R. Horton", "CMG": "Chipotle", "F": "Ford", "EW": "Edwards Lifesciences",
    "LHX": "L3Harris", "GIS": "General Mills", "COF": "Capital One", "DOW": "Dow Inc",
    "IDXX": "IDEXX Labs", "OKE": "ONEOK", "MSI": "Motorola Solutions", "NUE": "Nucor",
    "PCAR": "PACCAR", "AZO": "AutoZone", "EA": "Electronic Arts", "BKR": "Baker Hughes",
    "STZ": "Constellation Brands", "FAST": "Fastenal", "CTSH": "Cognizant", "PRU": "Prudential",
    "VRSK": "Verisk", "KDP": "Keurig Dr Pepper", "PEG": "PSEG", "MSCI": "MSCI",
    "YUM": "Yum! Brands", "FANG": "Diamondback Energy", "COR": "Cencora", "XEL": "Xcel Energy",
    "HES": "Hess", "ED": "Consolidated Edison", "PCG": "PG&E", "WEC": "WEC Energy",
    "AWK": "American Water Works", "EXC": "Exelon", "GEHC": "GE HealthCare", "OTIS": "Otis Worldwide",
    "DXCM": "DexCom", "DD": "DuPont", "CTVA": "Corteva", "HAL": "Halliburton",
    "ACGL": "Arch Capital", "ON": "ON Semiconductor", "RMD": "ResMed", "CDW": "CDW",
    "BIIB": "Biogen", "MLM": "Martin Marietta", "ANSS": "ANSYS", "HPQ": "HP Inc",
    "KEYS": "Keysight", "TTWO": "Take-Two Interactive", "IFF": "IFF", "DVN": "Devon Energy",
    "PPG": "PPG Industries", "ROK": "Rockwell Automation", "WBD": "Warner Bros Discovery",
    "TDY": "Teledyne", "TRGP": "Targa Resources", "VMC": "Vulcan Materials", "DOV": "Dover",
    "GPN": "Global Payments", "MPWR": "Monolithic Power", "CSGP": "CoStar Group",
    "MTD": "Mettler-Toledo", "CPAY": "Corpay", "EFX": "Equifax", "FTV": "Fortive",
    "WAB": "Westinghouse Air Brake", "CHD": "Church & Dwight", "BR": "Broadridge",
    "HPE": "Hewlett Packard Enterprise", "WST": "West Pharmaceutical", "PHM": "PulteGroup",
    "IR": "Ingersoll Rand", "ZBRA": "Zebra Technologies", "TYL": "Tyler Technologies",
    "STE": "STERIS", "BAX": "Baxter", "ES": "Eversource Energy"
}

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
    c.execute("""
        CREATE TABLE IF NOT EXISTS tracked_signals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticker TEXT NOT NULL,
            signal_price REAL NOT NULL,
            signal_date TEXT NOT NULL,
            signal_type TEXT NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(ticker, signal_date, signal_type)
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


def save_tracked_signal(ticker, signal_price, signal_date, signal_type):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT OR IGNORE INTO tracked_signals (ticker, signal_price, signal_date, signal_type, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (ticker, signal_price, signal_date, signal_type, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def get_tracked_signals():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, ticker, signal_price, signal_date, signal_type, created_at FROM tracked_signals ORDER BY created_at DESC")
    rows = c.fetchall()
    conn.close()
    return [{"id": r[0], "ticker": r[1], "signal_price": r[2], "signal_date": r[3], "signal_type": r[4], "created_at": r[5]} for r in rows]


def delete_tracked_signal(signal_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM tracked_signals WHERE id = ?", (signal_id,))
    conn.commit()
    conn.close()


def get_live_price(ticker):
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period="5d")
        if hist.empty:
            return None
        return round(hist["Close"].iloc[-1], 2)
    except Exception:
        return None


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


def check_ath_pullback(hist):
    if len(hist) < 50:
        return None

    current_price = hist["Close"].iloc[-1]
    ath = hist["Close"].max()
    ath_date = hist["Close"].idxmax().strftime("%Y-%m-%d")
    pct_from_ath = ((current_price - ath) / ath) * 100
    ma_50 = hist["Close"].rolling(window=50).mean().iloc[-1]

    near_ath = pct_from_ath >= -3
    pullback_zone = -15 <= pct_from_ath <= -5
    above_50ma = current_price > ma_50

    if near_ath:
        return {
            "status": "near_ath",
            "ath": round(ath, 2),
            "ath_date": ath_date,
            "pct_from_ath": round(pct_from_ath, 2),
            "ma_50": round(ma_50, 2),
            "above_50ma": above_50ma
        }
    elif pullback_zone and above_50ma:
        return {
            "status": "buy_zone",
            "ath": round(ath, 2),
            "ath_date": ath_date,
            "pct_from_ath": round(pct_from_ath, 2),
            "ma_50": round(ma_50, 2),
            "above_50ma": above_50ma
        }

    return None


def scan_ticker(ticker, stored_events):
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period="1y")
        if hist.empty or len(hist) < 5:
            return None, f"{ticker}: Not enough price data available", None

        current_price = hist["Close"].iloc[-1]

        ath_info = check_ath_pullback(hist)
        if ath_info:
            ath_info["ticker"] = ticker
            ath_info["current_price"] = round(current_price, 2)

        has_enough_for_crash = len(hist) >= 30
        has_enough_for_ma = len(hist) >= 200

        if has_enough_for_ma:
            ma_200 = hist["Close"].rolling(window=200).mean().iloc[-1]
        else:
            ma_200 = None

        if not has_enough_for_crash:
            return None, None, ath_info

        last_30 = hist.tail(30)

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
            return None, None, ath_info

        best_event = None
        best_date = None
        for crash_date_str, event_data in all_events.items():
            if best_date is None or crash_date_str > best_date:
                best_date = crash_date_str
                best_event = event_data

        crash_low = best_event["crash_low"]
        stability_days, stability_confirmed = check_stability(hist, best_date, crash_low)
        update_stability(ticker, best_date, stability_days, stability_confirmed)

        within_200ma = ma_200 is not None and abs(current_price - ma_200) / ma_200 <= 0.03

        results = [{
            "ticker": ticker,
            "current_price": round(current_price, 2),
            "crash_date": best_date,
            "crash_low": crash_low,
            "drop_pct": best_event["drop_pct"],
            "stability_days": stability_days,
            "stability_confirmed": stability_confirmed,
            "ma_200": round(ma_200, 2) if ma_200 is not None else "N/A",
            "within_200ma": within_200ma
        }]

        return results, None, ath_info

    except Exception as e:
        return None, f"{ticker}: {str(e)}", None


def run_scan_tickers(ticker_list, label=""):
    init_db()

    progress_bar = st.progress(0, text="Initializing scan...")
    status_text = st.empty()

    status_text.markdown("**Checking market volatility (VIX)...**")
    vix_value, vix_error = get_vix()
    time.sleep(0.3)

    stored_events = get_stored_crash_events()

    all_signals = []
    all_pending = []
    ath_near = []
    ath_buy_zone = []
    errors = []

    if vix_error:
        errors.append(vix_error)

    total = len(ticker_list)
    for idx, ticker in enumerate(ticker_list):
        progress = (idx + 1) / total
        progress_bar.progress(progress, text=f"Scanning {ticker}... ({idx + 1}/{total})")
        status_text.markdown(f"**Analyzing {ticker}**")

        result, error, ath_info = scan_ticker(ticker, stored_events)
        if error:
            errors.append(error)
        if ath_info:
            if ath_info["status"] == "near_ath":
                ath_near.append(ath_info)
            elif ath_info["status"] == "buy_zone":
                ath_buy_zone.append(ath_info)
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

    return all_signals, all_pending, ath_near, ath_buy_zone, vix_value, errors


def render_scan_results(results, count_label=""):
    vix = results["vix"]

    st.markdown(f"""
    <div class="info-bar">
        📊 Last scan: {results.get('scan_time', 'N/A')} &nbsp;|&nbsp; 
        Scanned: {count_label}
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

    with st.expander(f"🟢 ACTIVE BUY SIGNALS ({len(results['signals'])})", expanded=len(results['signals']) > 0):
        st.markdown("""
        <div style="color:#6b7280; font-size:0.75rem; margin:0 0 0.75rem 0; line-height:1.4;">
            Stocks that pass <strong>all 4 stages</strong>: (1) 10%+ single-day crash, 
            (2) 5-day stability floor, (3) VIX ≥ 25, (4) within 3% of 200MA.
        </div>
        """, unsafe_allow_html=True)
        if results["signals"]:
            for s in results["signals"]:
                company = COMPANY_NAMES.get(s['ticker'], '')
                st.markdown(f"""
                <div class="signal-card">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span class="ticker">{s['ticker']}</span>
                        <span class="price">${s['current_price']}</span>
                    </div>
                    <div style="font-size:0.72rem; color:#6b7280;">{company}</div>
                    <div class="detail">
                        Support: ${s['crash_low']} &nbsp;|&nbsp; 
                        200MA: ${s['ma_200']} &nbsp;|&nbsp; 
                        Drop: {s['drop_pct']}%
                    </div>
                    <div class="detail">Crash Date: {s['crash_date']}</div>
                    <span class="badge">✅ ALL CONDITIONS MET</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown('<div class="no-signals">No active buy signals at this time.</div>', unsafe_allow_html=True)

    with st.expander(f"🟡 PENDING WATCHLIST ({len(results['pending'])})", expanded=False):
        st.markdown("""
        <div style="color:#6b7280; font-size:0.75rem; margin:0 0 0.75rem 0; line-height:1.4;">
            Stocks that had a 10%+ crash but haven't met all conditions yet.
        </div>
        """, unsafe_allow_html=True)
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
                company = COMPANY_NAMES.get(p['ticker'], '')
                st.markdown(f"""
                <div class="pending-card">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span class="ticker">{p['ticker']}</span>
                        <span class="price">${p['current_price']}</span>
                    </div>
                    <div style="font-size:0.72rem; color:#6b7280;">{company}</div>
                    <div class="detail">
                        Crash Low: ${p['crash_low']} &nbsp;|&nbsp; 
                        Drop: {p['drop_pct']}% &nbsp;|&nbsp; {p['crash_date']}
                    </div>
                    <span class="badge-pending">⏳ {reason_text}</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown('<div class="no-signals">No pending watchlist items found.</div>', unsafe_allow_html=True)

    ath_near_list = results.get("ath_near", [])
    with st.expander(f"🔮 ALL-TIME HIGH — PULLBACK RISK ({len(ath_near_list)})", expanded=False):
        st.markdown("""
        <div style="color:#6b7280; font-size:0.75rem; margin:0 0 0.75rem 0; line-height:1.4;">
            Stocks within 3% of their all-time high — caution alerts, not buy signals.
        </div>
        """, unsafe_allow_html=True)
        if ath_near_list:
            for a in ath_near_list:
                company = COMPANY_NAMES.get(a['ticker'], '')
                st.markdown(f"""
                <div class="ath-card">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span class="ticker">{a['ticker']}</span>
                        <span class="price">${a['current_price']}</span>
                    </div>
                    <div style="font-size:0.72rem; color:#6b7280;">{company}</div>
                    <div class="detail">
                        ATH: ${a['ath']} ({a['ath_date']}) &nbsp;|&nbsp;
                        {a['pct_from_ath']}% from ATH &nbsp;|&nbsp; 50MA: ${a['ma_50']}
                    </div>
                    <span class="badge-ath">⚠️ NEAR ALL-TIME HIGH</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown('<div class="no-signals">No stocks near all-time highs.</div>', unsafe_allow_html=True)

    buy_zone_list = results.get("ath_buy_zone", [])
    with st.expander(f"🎯 POST-PULLBACK BUY ZONE ({len(buy_zone_list)})", expanded=len(buy_zone_list) > 0):
        st.markdown("""
        <div style="color:#6b7280; font-size:0.75rem; margin:0 0 0.75rem 0; line-height:1.4;">
            Pulled back 5-15% from ATH but still above 50-day MA — potential buy opportunities.
        </div>
        """, unsafe_allow_html=True)
        if buy_zone_list:
            for b in buy_zone_list:
                company = COMPANY_NAMES.get(b['ticker'], '')
                st.markdown(f"""
                <div class="buyzone-card">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <span class="ticker">{b['ticker']}</span>
                        <span class="price">${b['current_price']}</span>
                    </div>
                    <div style="font-size:0.72rem; color:#6b7280;">{company}</div>
                    <div class="detail">
                        ATH: ${b['ath']} ({b['ath_date']}) &nbsp;|&nbsp;
                        {b['pct_from_ath']}% from ATH &nbsp;|&nbsp; 50MA: ${b['ma_50']}
                    </div>
                    <span class="badge-buy">✅ BUY OPPORTUNITY</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown('<div class="no-signals">No post-pullback buy opportunities detected.</div>', unsafe_allow_html=True)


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
        padding: 1rem 0 0.3rem 0;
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
        padding: 0.85rem;
        margin-bottom: 0.5rem;
    }

    .signal-card .ticker { font-size: 1.2rem; font-weight: 800; color: #4ade80; }
    .signal-card .price { font-size: 1rem; font-weight: 600; color: #ffffff; }
    .signal-card .detail { font-size: 0.75rem; color: #9ca3af; margin-top: 0.25rem; }
    .signal-card .badge {
        display: inline-block; background: #166534; color: #4ade80;
        padding: 2px 8px; border-radius: 6px; font-size: 0.68rem; font-weight: 600; margin-top: 0.25rem;
    }

    .pending-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16162a 100%);
        border: 1px solid #374151;
        border-radius: 12px;
        padding: 0.85rem;
        margin-bottom: 0.5rem;
    }

    .pending-card .ticker { font-size: 1.1rem; font-weight: 700; color: #fbbf24; }
    .pending-card .price { font-size: 1rem; font-weight: 600; color: #e5e7eb; }
    .pending-card .detail { font-size: 0.75rem; color: #6b7280; margin-top: 0.25rem; }
    .pending-card .badge-pending {
        display: inline-block; background: #78350f; color: #fbbf24;
        padding: 2px 8px; border-radius: 6px; font-size: 0.68rem; font-weight: 600; margin-top: 0.25rem;
    }

    .vix-box {
        background: #1a1a2e; border: 1px solid #374151; border-radius: 10px;
        padding: 0.6rem; text-align: center; margin: 0.5rem 0;
    }
    .vix-box .label { color: #6b7280; font-size: 0.72rem; font-weight: 600; text-transform: uppercase; letter-spacing: 1px; }
    .vix-box .value { font-size: 1.4rem; font-weight: 800; margin-top: 0.15rem; }
    .vix-high { color: #ef4444; }
    .vix-low { color: #4ade80; }

    .ath-card {
        background: linear-gradient(135deg, #1a0a2e 0%, #1e0a3a 100%);
        border: 1px solid #6d28d9;
        border-radius: 12px;
        padding: 0.85rem;
        margin-bottom: 0.5rem;
    }
    .ath-card .ticker { font-size: 1.1rem; font-weight: 700; color: #c084fc; }
    .ath-card .price { font-size: 1rem; font-weight: 600; color: #e5e7eb; }
    .ath-card .detail { font-size: 0.75rem; color: #9ca3af; margin-top: 0.25rem; }
    .ath-card .badge-ath {
        display: inline-block; background: #4c1d95; color: #c084fc;
        padding: 2px 8px; border-radius: 6px; font-size: 0.68rem; font-weight: 600; margin-top: 0.25rem;
    }

    .buyzone-card {
        background: linear-gradient(135deg, #0a1e2e 0%, #0a1a2e 100%);
        border: 1px solid #0e7490;
        border-radius: 12px;
        padding: 0.85rem;
        margin-bottom: 0.5rem;
    }
    .buyzone-card .ticker { font-size: 1.1rem; font-weight: 700; color: #22d3ee; }
    .buyzone-card .price { font-size: 1rem; font-weight: 600; color: #e5e7eb; }
    .buyzone-card .detail { font-size: 0.75rem; color: #9ca3af; margin-top: 0.25rem; }
    .buyzone-card .badge-buy {
        display: inline-block; background: #164e63; color: #22d3ee;
        padding: 2px 8px; border-radius: 6px; font-size: 0.68rem; font-weight: 600; margin-top: 0.25rem;
    }

    .no-signals {
        text-align: center; color: #6b7280; padding: 1.5rem 1rem; font-size: 0.85rem;
    }

    div.stButton > button {
        background: linear-gradient(135deg, #7b2ff7 0%, #00d4ff 100%);
        color: white; font-size: 1rem; font-weight: 700;
        padding: 0.75rem 1.5rem; border: none; border-radius: 12px;
        width: 100%; max-width: 400px; cursor: pointer; transition: all 0.3s ease;
    }
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(123, 47, 247, 0.4);
    }

    .info-bar {
        background: #111827; border: 1px solid #1f2937; border-radius: 8px;
        padding: 0.5rem 0.8rem; margin: 0.4rem 0; font-size: 0.75rem; color: #9ca3af;
    }

    .stProgress > div > div > div {
        background: linear-gradient(90deg, #7b2ff7, #00d4ff);
    }

    header[data-testid="stHeader"] { background-color: #0a0a0f; }
    .block-container { padding-top: 1rem; max-width: 520px; }

    .tracker-card {
        background: linear-gradient(135deg, #1a1710 0%, #1a1508 100%);
        border: 1px solid #b45309;
        border-radius: 12px;
        padding: 0.85rem;
        margin-bottom: 0.5rem;
    }
    .tracker-card .ticker { font-size: 1.1rem; font-weight: 700; color: #f59e0b; }
    .tracker-card .detail { font-size: 0.75rem; color: #9ca3af; margin-top: 0.25rem; }
    .tracker-card .pct-up { color: #4ade80; font-weight: 700; font-size: 1.05rem; }
    .tracker-card .pct-down { color: #ef4444; font-weight: 700; font-size: 1.05rem; }
    .tracker-card .pct-flat { color: #9ca3af; font-weight: 700; font-size: 1.05rem; }

    .badge-type {
        display: inline-block; background: #78350f; color: #f59e0b;
        padding: 2px 8px; border-radius: 6px; font-size: 0.62rem; font-weight: 600; margin-top: 0.25rem;
    }

    .custom-card {
        background: linear-gradient(135deg, #1a1a10 0%, #1a1808 100%);
        border: 1px solid #a16207;
        border-radius: 12px;
        padding: 0.85rem;
        margin-bottom: 0.5rem;
    }
    .custom-card .ticker { font-size: 1.1rem; font-weight: 700; color: #fbbf24; }
    .custom-card .price { font-size: 1rem; font-weight: 600; color: #e5e7eb; }
    .custom-card .detail { font-size: 0.75rem; color: #9ca3af; margin-top: 0.25rem; }

    div[data-testid="stTabs"] button[data-baseweb="tab"] {
        font-size: 0.8rem;
        font-weight: 600;
        padding: 0.5rem 0.3rem;
    }

    div[data-testid="stExpander"] summary {
        font-size: 0.9rem;
        font-weight: 700;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="main-header">
    <h1>RECOVERY SIGNAL BOT</h1>
    <p>Mega-Cap Crash Recovery Scanner</p>
</div>
""", unsafe_allow_html=True)

st.warning("⚠️ DISCLAIMER: This tool is for educational and experimental purposes only. It is NOT financial advice. Do not make investment decisions based solely on this tool. Always do your own research and consult a qualified financial advisor before investing.")

init_db()

if "scan_results" not in st.session_state:
    st.session_state.scan_results = None
if "custom_results" not in st.session_state:
    st.session_state.custom_results = None

tab_scan, tab_custom, tab_tracker = st.tabs(["S&P 500 Scanner", "Custom Tickers", "Performance Tracker"])

with tab_scan:
    col1, col2, col3 = st.columns([0.1, 0.8, 0.1])
    with col2:
        scan_clicked = st.button("🚀 SCAN TOP 200 S&P 500", use_container_width=True, key="sp500_scan")

    if scan_clicked:
        signals, pending, ath_near, ath_buy_zone, vix, errors = run_scan_tickers(TOP_SP500)
        scan_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.session_state.scan_results = {
            "signals": signals, "pending": pending,
            "ath_near": ath_near, "ath_buy_zone": ath_buy_zone,
            "vix": vix, "errors": errors, "scan_time": scan_time
        }

        today = datetime.now().strftime("%Y-%m-%d")
        for s in signals:
            save_tracked_signal(s["ticker"], s["current_price"], today, "Crash Recovery")
        for p in pending:
            save_tracked_signal(p["ticker"], p["current_price"], today, "Pending Recovery")
        for a in ath_near:
            save_tracked_signal(a["ticker"], a["current_price"], today, "ATH Pullback Risk")
        for b in ath_buy_zone:
            save_tracked_signal(b["ticker"], b["current_price"], today, "Post-Pullback Buy")

    if st.session_state.scan_results:
        render_scan_results(st.session_state.scan_results, f"{len(TOP_SP500)} S&P 500 tickers")
    else:
        st.markdown("""
        <div style="text-align:center; color:#6b7280; padding:1.5rem 1rem;">
            <div style="font-size:2rem; margin-bottom:0.4rem;">📈</div>
            <div style="font-size:0.85rem;">Scan the top 200 S&P 500 stocks for crash recovery signals and ATH patterns.</div>
            <div style="font-size:0.72rem; margin-top:0.5rem; color:#4b5563;">
                1️⃣ 10%+ crash &nbsp; 2️⃣ 5-day stability &nbsp; 3️⃣ VIX ≥ 25 &nbsp; 4️⃣ Near 200MA
            </div>
        </div>
        """, unsafe_allow_html=True)

with tab_custom:
    st.markdown("""
    <div style="color:#9ca3af; font-size:0.8rem; margin-bottom:0.5rem; line-height:1.4;">
        Enter any stock or ETF tickers to run the same crash recovery and ATH analysis. 
        Separate multiple tickers with commas (e.g. <strong>QQQ, SPY, ARKK, PLTR</strong>).
    </div>
    """, unsafe_allow_html=True)

    custom_input = st.text_input("Enter tickers", placeholder="QQQ, SPY, ARKK, PLTR, SOFI...", label_visibility="collapsed", key="custom_ticker_input")

    col1, col2, col3 = st.columns([0.1, 0.8, 0.1])
    with col2:
        custom_scan = st.button("🔍 ANALYZE CUSTOM TICKERS", use_container_width=True, key="custom_scan")

    if custom_scan and not custom_input.strip():
        st.warning("Please enter at least one ticker symbol above.")

    if custom_scan and custom_input.strip():
        raw_tickers = [t.strip().upper() for t in custom_input.split(",") if t.strip()]
        if raw_tickers:
            signals, pending, ath_near, ath_buy_zone, vix, errors = run_scan_tickers(raw_tickers, "Custom")
            scan_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            st.session_state.custom_results = {
                "signals": signals, "pending": pending,
                "ath_near": ath_near, "ath_buy_zone": ath_buy_zone,
                "vix": vix, "errors": errors, "scan_time": scan_time,
                "tickers": raw_tickers
            }

            today = datetime.now().strftime("%Y-%m-%d")
            for s in signals:
                save_tracked_signal(s["ticker"], s["current_price"], today, "Custom: Crash Recovery")
            for p in pending:
                save_tracked_signal(p["ticker"], p["current_price"], today, "Custom: Pending")
            for a in ath_near:
                save_tracked_signal(a["ticker"], a["current_price"], today, "Custom: ATH Risk")
            for b in ath_buy_zone:
                save_tracked_signal(b["ticker"], b["current_price"], today, "Custom: Buy Zone")

    if st.session_state.custom_results:
        cr = st.session_state.custom_results
        render_scan_results(cr, f"{len(cr['tickers'])} custom tickers")
    elif not custom_scan:
        st.markdown("""
        <div style="text-align:center; color:#6b7280; padding:1.5rem 1rem;">
            <div style="font-size:2rem; margin-bottom:0.4rem;">🔍</div>
            <div style="font-size:0.85rem;">Type in any tickers above and hit analyze.<br>Works with stocks, ETFs, and more.</div>
        </div>
        """, unsafe_allow_html=True)

with tab_tracker:
    st.markdown("""
    <div style="color:#9ca3af; font-size:0.78rem; margin-bottom:0.5rem; line-height:1.4;">
        All signals are automatically saved here. Live prices are fetched each time you open this tab.
        Sorted by highest gain first.
    </div>
    """, unsafe_allow_html=True)

    tracked = get_tracked_signals()

    if tracked:
        unique_tickers = list(set(t["ticker"] for t in tracked))
        live_prices = {}
        with st.spinner("Fetching live prices..."):
            for ticker in unique_tickers:
                live_prices[ticker] = get_live_price(ticker)

        enriched = []
        for t in tracked:
            current = live_prices.get(t["ticker"])
            if current is not None:
                pct_change = ((current - t["signal_price"]) / t["signal_price"]) * 100
            else:
                pct_change = None
            enriched.append({**t, "current_price_live": current, "pct_change": pct_change})

        enriched.sort(key=lambda x: x["pct_change"] if x["pct_change"] is not None else float('-inf'), reverse=True)

        delete_id = None
        for t in enriched:
            current = t["current_price_live"]
            pct_change = t["pct_change"]
            if pct_change is not None:
                pct_change_rounded = round(pct_change, 2)
                if pct_change > 0:
                    pct_class = "pct-up"
                    pct_display = f"+{pct_change_rounded}%"
                    arrow = "▲"
                elif pct_change < 0:
                    pct_class = "pct-down"
                    pct_display = f"{pct_change_rounded}%"
                    arrow = "▼"
                else:
                    pct_class = "pct-flat"
                    pct_display = "0.00%"
                    arrow = "—"
                current_display = f"${current}"
            else:
                pct_class = "pct-flat"
                pct_display = "N/A"
                arrow = "?"
                current_display = "N/A"

            company = COMPANY_NAMES.get(t["ticker"], "")

            st.markdown(f"""
            <div class="tracker-card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span class="ticker">{t['ticker']}</span>
                    <span class="{pct_class}">{arrow} {pct_display}</span>
                </div>
                <div style="font-size:0.7rem; color:#6b7280;">{company}</div>
                <div class="detail">
                    Signal: ${t['signal_price']} ({t['signal_date']}) &nbsp;|&nbsp; Now: {current_display}
                </div>
                <span class="badge-type">{t['signal_type']}</span>
            </div>
            """, unsafe_allow_html=True)

            if st.button(f"🗑️ Remove {t['ticker']} ({t['signal_date']})", key=f"del_{t['id']}"):
                delete_id = t["id"]

        if delete_id is not None:
            delete_tracked_signal(delete_id)
            st.rerun()
    else:
        st.markdown("""
        <div class="no-signals">
            No tracked signals yet.<br>
            <span style="font-size:0.78rem;">Run a scan — signals will be saved here automatically.</span>
        </div>
        """, unsafe_allow_html=True)

st.markdown("""
<div style="text-align:center; color:#374151; font-size:0.62rem; padding:1.5rem 0 0.5rem 0;">
    Recovery Signal Bot · For educational purposes only · Not financial advice
</div>
""", unsafe_allow_html=True)
