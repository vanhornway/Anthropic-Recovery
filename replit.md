# Recovery Signal Bot

## Overview
A mobile-responsive "Mega-Cap Recovery Bot" built with Python and Streamlit. Scans the top 200 S&P 500 stocks for crash recovery signals using a 4-stage analysis engine, plus all-time high pattern detection, custom ticker analysis, and persistent signal performance tracking.

## Project Architecture
- **app.py**: Main Streamlit application with UI, scan logic, custom ticker analysis, and performance tracker
- **recovery_bot.db**: SQLite database for persisting crash events and tracked signals (auto-created)
- **.streamlit/config.toml**: Streamlit server configuration (do not modify)

## UI Structure (Tabs)
- **S&P 500 Scanner**: Main scan of top 200 stocks with collapsible result sections
- **Custom Tickers**: User-entered tickers (stocks/ETFs) with same analysis engine
- **Performance Tracker**: All saved signals with live price tracking, sorted by % gain

## Key Features
- 4-stage signal detection: Crash Detection (10%+ drop), 5-Day Stability Floor, VIX check (≥25), 200MA proximity (within 3%)
- All-Time High detection: Pullback Risk (within 3% of ATH) and Post-Pullback Buy Zone (5-15% pullback above 50MA)
- Custom ticker analysis: Enter any stock/ETF tickers for the same analysis
- Signal Performance Tracker: Auto-saves signals to SQLite, fetches live prices, shows % change, sorted by gain, with delete buttons
- Company names displayed next to tickers
- Collapsible sections (expanders) to reduce scrolling
- Dark theme, mobile-first vertical layout
- SQLite persistence for crash events and tracked signals between sessions
- Progress bar during scanning

## Key Functions
- `run_scan_tickers(ticker_list)`: Runs full analysis on a list of tickers
- `render_scan_results(results, count_label)`: Renders scan results with expanders
- `scan_ticker(ticker, stored_events)`: Analyzes a single ticker for crash events and ATH patterns
- `check_ath_pullback(hist)`: Checks if stock is near ATH or in pullback buy zone

## Database Tables
- **crash_events**: Stores detected crash events (ticker, crash_date, crash_low, drop_pct, stability tracking)
- **tracked_signals**: Stores buy signal recommendations (ticker, signal_price, signal_date, signal_type) for performance tracking

## Tech Stack
- Python 3.11, Streamlit, yfinance, SQLite3

## Workflow
- `streamlit run app.py --server.port 5000`
