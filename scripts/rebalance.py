import json
import os
from datetime import datetime, timedelta
import pandas as pd
import yfinance as yf

TICKERS = ["ARMK", "NKE", "PNC", "AMZN", "SBUX", "FOXA", "COF", "NSRGY", "SG", "GOOGL"]
BENCHMARKS = ["SPY", "RSP"]
INITIAL_NAV = 17.89  # Georgetown founding year!

os.makedirs("data", exist_ok=True)
HISTORY_FILE = "data/nav_history.csv"
HOLDINGS_FILE = "data/holdings.json"
LOG_FILE = "data/rebalance_log.json"

def run_simulation():
    # Fetch 1 year of historical daily closing prices
    start_date = (datetime.today() - timedelta(days=365)).strftime("%Y-%m-%d")
    all_symbols = TICKERS + BENCHMARKS
    raw_data = yf.download(all_symbols, start=start_date, progress=False)["Close"].dropna()

    # Initialize equal-weight shares on Day 1
    first_prices = raw_data.iloc[0]
    target_dollar_per_stock = INITIAL_NAV / len(TICKERS)
    shares = {t: target_dollar_per_stock / first_prices[t] for t in TICKERS}

    # Scale benchmarks to start at INITIAL_NAV ($17.89) for an apples-to-apples chart
    spy_scale = INITIAL_NAV / first_prices["SPY"]
    rsp_scale = INITIAL_NAV / first_prices["RSP"]

    history_rows = []
    rebalance_logs = []

    for date, prices in raw_data.iterrows():
        # Calculate current ETF NAV
        nav = sum(shares[t] * prices[t] for t in TICKERS)
        spy_val = prices["SPY"] * spy_scale
        rsp_val = prices["RSP"] * rsp_scale

        history_rows.append({
            "date": date.strftime("%Y-%m-%d"),
            "HOYA": round(nav, 4),
            "SPY": round(spy_val, 4),
            "RSP": round(rsp_val, 4)
        })

        # Rebalance every Friday (weekday == 4)
        if date.weekday() == 4:
            target_val = nav / len(TICKERS)
            trades = []
            for t in TICKERS:
                current_val = shares[t] * prices[t]
                diff_val = target_val - current_val
                diff_shares = diff_val / prices[t]
                shares[t] = target_val / prices[t]
                trades.append({
                    "ticker": t,
                    "action": "BUY" if diff_shares > 0 else "SELL",
                    "shares": round(abs(diff_shares), 4),
                    "value": round(abs(diff_val), 2)
                })
            rebalance_logs.append({
                "date": date.strftime("%Y-%m-%d"),
                "nav": round(nav, 2),
                "trades": trades
            })

    # Save full history CSV
    pd.DataFrame(history_rows).to_csv(HISTORY_FILE, index=False)

    # Save latest holdings & weights snapshot
    latest_prices = raw_data.iloc[-1]
    latest_nav = sum(shares[t] * latest_prices[t] for t in TICKERS)
    holdings_snapshot = []
    for t in TICKERS:
        val = shares[t] * latest_prices[t]
        holdings_snapshot.append({
            "ticker": t,
            "shares": round(shares[t], 5),
            "price": round(float(latest_prices[t]), 2),
            "value": round(val, 2),
            "weight": round((val / latest_nav) * 100, 2),
            "target_weight": round(100 / len(TICKERS), 2)
        })

    with open(HOLDINGS_FILE, "w") as f:
        json.dump({
            "as_of": raw_data.index[-1].strftime("%Y-%m-%d"),
            "nav": round(latest_nav, 2),
            "holdings": holdings_snapshot
        }, f, indent=2)

    with open(LOG_FILE, "w") as f:
        json.dump(rebalance_logs[-10:][::-1], f, indent=2)  # Keep last 10 rebalances, newest first

if __name__ == "__main__":
    run_simulation()
