# Recovery Signal Bot

## Overview
A mobile-responsive "Mega-Cap Recovery Bot" built with Python and Streamlit. Scans the top 200 S&P 500 stocks for crash recovery signals using a 4-stage analysis engine, plus all-time high pattern detection and persistent signal performance tracking.

## Project Architecture
- **app.py**: Main Streamlit application with UI, scan logic, and performance tracker
- **recovery_bot.db**: SQLite database for persisting crash events and tracked signals (auto-created)
- **.streamlit/config.toml**: Streamlit server configuration (do not modify)

## Key Features
- 4-stage signal detection: Crash Detection (10%+ drop), 5-Day Stability Floor, VIX check (≥25), 200MA proximity (within 3%)
- All-Time High detection: Pullback Risk (within 3% of ATH) and Post-Pullback Buy Zone (5-15% pullback above 50MA)
- Signal Performance Tracker: Auto-saves buy signals to SQLite, fetches live prices on each page load, shows % change since signal, with delete buttons
- Dark theme, mobile-first vertical layout
- SQLite persistence for crash events and tracked signals between sessions
- Progress bar during scanning
- Section descriptions explaining each signal type's logic

## Database Tables
- **crash_events**: Stores detected crash events (ticker, crash_date, crash_low, drop_pct, stability tracking)
- **tracked_signals**: Stores buy signal recommendations (ticker, signal_price, signal_date, signal_type) for performance tracking

## Tech Stack
- Python 3.11, Streamlit, yfinance, SQLite3

## Workflow
- `streamlit run app.py --server.port 5000`
