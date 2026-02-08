# Recovery Signal Bot

## Overview
A mobile-responsive "Mega-Cap Recovery Bot" built with Python and Streamlit. Scans the top 50 S&P 500 stocks for crash recovery signals using a 4-stage analysis engine.

## Project Architecture
- **app.py**: Main Streamlit application with UI and scan logic
- **recovery_bot.db**: SQLite database for persisting crash events (auto-created)
- **.streamlit/config.toml**: Streamlit server configuration (do not modify)

## Key Features
- 4-stage signal detection: Crash Detection (10%+ drop), 5-Day Stability Floor, VIX check (≥25), 200MA proximity (within 3%)
- Dark theme, mobile-first vertical layout
- SQLite persistence for crash events between sessions
- Progress bar during scanning
- Active Buy Signals and Pending Watchlist sections

## Tech Stack
- Python 3.11, Streamlit, yfinance, SQLite3

## Workflow
- `streamlit run app.py --server.port 5000`
