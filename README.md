# HOYA — Hoya Equal Weight ETF

**[View Live Dashboard](https://nicholastanzi.github.io/hoya-etf/)**

A virtual, automated equal-weight ETF tracking 10 publicly traded companies tied to Georgetown University—built to demonstrate index construction, weekly rebalancing mechanics, and automated data pipelines.

---

## Index Methodology

* **Ticker:** `HOYA` (simulated)
* **Base Value:** **$17.89** (honoring Georgetown University's founding year)
* **Weighting Scheme:** Equal-weight ($10.00\%$ target per constituent)
* **Rebalance Schedule:** Weekly, every **Friday at market close** (4:00 PM EST)
* **Pricing Data:** Daily closing prices sourced via Yahoo Finance (`yfinance`)
* **Benchmarks:** Compared against **SPY** (S&P 500), scaled to a $17.89 starting value for apples-to-apples performance tracking  
Also compared against a **Buy & Hold** of underlyings (no rebalancing)

---

## Constituent Basket

| Ticker | Company | Georgetown Connection | Sector |
| :--- | :--- | :--- | :--- |
| **ARMK** | Aramark | Campus dining & hospitality provider | Consumer Services |
| **NKE** | Nike | Official athletics apparel & Jordan Brand sponsor | Consumer Discretionary |
| **PNC** | PNC Financial | On-campus banking partner (Hoya Card) | Financials |
| **AMZN** | Amazon | Package lockers across campus & main hub (Leavey Center) | Tech / Retail |
| **SBUX** | Starbucks | On-campus coffee locations (Leavey Center) | Consumer Discretionary |
| **FOXA** | Fox Corporation | Big East Conference primary broadcast partner | Communication Services |
| **COF** | Capital One | Capital One Arena (home of Georgetown Men's Basketball) | Financials |
| **NSRGY** | Nestlé (US ADR) | US headquarters across the Potomac in Rosslyn (visible from Vil A) | Consumer Staples |
| **SG** | Sweetgreen | Founded by Georgetown alumni on M Street | Consumer Discretionary |
| **GOOGL** | Alphabet (Class A) | Georgetown's largest public equity holding | Communication Services / Tech |

---

## How It Works (Architecture)

This project runs completely serverless using free GitHub infrastructure:

1. **Data & Rebalance Engine (`scripts/rebalance.py`):** Pulls daily closing prices, computes daily Net Asset Value (NAV) and weight drift, and logs simulated buy/sell trades every Friday to reset all 10 holdings back to $10.00\%$.
2. **Automation (`.github/workflows/daily_update.yml`):** A GitHub Actions cron job executes the Python script Monday–Friday after market close (5:00 PM EST) and automatically commits updated `nav_history.csv`, `holdings.json`, and `rebalance_log.json` files to `data/`.
3. **Frontend Dashboard (`index.html`):** A static dashboard hosted via GitHub Pages that reads the JSON/CSV outputs directly from the repository and visualizes cumulative returns, current weight drift, and recent rebalance trades with Chart.js.

---

## Repository Structure

```text
hoya-etf/
├── README.md                  # Index methodology & documentation
├── index.html                 # Live web dashboard (GitHub Pages)
├── scripts/
│   └── rebalance.py           # Daily pricing, drift & weekly rebalance engine
├── data/
│   ├── holdings.json          # Current share counts, prices & weight drift
│   ├── nav_history.csv        # Daily NAV history vs. SPY and RSP
│   └── rebalance_log.json     # Ledger of recent Friday rebalance trades
└── .github/
    └── workflows/
        └── daily_update.yml   # Automated weekday GitHub Actions workflow
