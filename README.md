# Recovery Signal Bot

A mobile-responsive stock market scanner built with Python and Streamlit. Scans the top 200 S&P 500 stocks for crash recovery opportunities and all-time high patterns, with support for custom ticker analysis and persistent signal performance tracking.

**DISCLAIMER: This tool is for educational and experimental purposes only. It is NOT financial advice. Do not make investment decisions based solely on this tool. Always do your own research and consult a qualified financial advisor before investing.**

## Features

### 4-Stage Crash Recovery Detection
1. **Crash Detection** — Identifies single-day drops of 10% or more
2. **5-Day Stability Floor** — Confirms the price has stabilized above the crash low for 5 consecutive days
3. **VIX Check** — Verifies market fear is elevated (VIX >= 25)
4. **200-Day Moving Average Proximity** — Checks if the current price is within 3% of the 200MA

### All-Time High Pattern Detection
- **Pullback Risk** — Flags stocks trading within 3% of their all-time high
- **Post-Pullback Buy Zone** — Identifies stocks that have pulled back 5-15% from ATH while remaining above their 50-day moving average

### Custom Ticker Analysis
- Enter any stock or ETF ticker for the same full analysis
- Supports multiple tickers at once (comma or space separated)

### Signal Performance Tracker
- Automatically saves detected buy signals to a local SQLite database
- Fetches live prices on each page load to show current performance
- Displays percentage gain/loss for each tracked signal
- Sorted by % gain (highest first)
- Delete individual signals with one click

## Tech Stack

- **Python 3.11**
- **Streamlit** — Web UI framework
- **yfinance** — Real-time and historical stock market data
- **SQLite** — Local database for persisting crash events and tracked signals

## How to Run

```bash
streamlit run app.py --server.port 5000
```

## Project Structure

| File | Description |
|------|-------------|
| `app.py` | Main application — UI, scan logic, analysis engine, performance tracker |
| `recovery_bot.db` | SQLite database (auto-created on first run) |
| `.streamlit/config.toml` | Streamlit server configuration |

## How It Works

1. The scanner pulls 1 year of daily price history for each ticker using yfinance
2. It checks for single-day crashes (10%+ drops) in the last 30 trading days
3. Crash events are stored in SQLite and monitored for stability (price holding above crash low)
4. Stocks near their all-time high are flagged for pullback risk or identified as buy zone candidates
5. Detected signals are saved and tracked over time with live price updates
