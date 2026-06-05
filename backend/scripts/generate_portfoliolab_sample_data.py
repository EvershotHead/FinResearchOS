#!/usr/bin/env python3
"""Generate sample data for PortfolioLab."""
import csv
import os
import random
import math
from datetime import datetime, timedelta

random.seed(42)

SAMPLE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "samples")
os.makedirs(SAMPLE_DIR, exist_ok=True)


def generate_monthly_dates(start_year=2014, end_year=2025):
    """Generate end-of-month dates."""
    dates = []
    for year in range(start_year, end_year + 1):
        for month in range(1, 13):
            if year == end_year and month == 12:
                last_day = 31
            elif month == 12:
                last_day = 31
            else:
                next_month = datetime(year, month + 1, 1)
                last_day = (next_month - timedelta(days=1)).day
            dates.append(f"{year}-{month:02d}-{last_day:02d}")
    return dates


def generate_asset_prices(dates):
    """Generate synthetic asset prices with realistic characteristics."""
    assets = {
        "CSI300": {"name": "沪深300", "class": "equity", "start": 3500, "drift": 0.004, "vol": 0.06},
        "CGB10Y": {"name": "10年期国债", "class": "bond", "start": 100, "drift": 0.002, "vol": 0.015},
        "COMMODITY": {"name": "商品指数", "class": "commodity", "start": 1500, "drift": 0.003, "vol": 0.05},
        "GOLD": {"name": "黄金", "class": "gold", "start": 300, "drift": 0.005, "vol": 0.04},
        "CASH": {"name": "现金", "class": "cash", "start": 1.0, "drift": 0.002, "vol": 0.001},
    }

    prices = {}
    for sym, cfg in assets.items():
        prices[sym] = [cfg["start"]]

    for i in range(1, len(dates)):
        # Generate correlated returns (equity and commodity somewhat correlated)
        equity_shock = random.gauss(0, 1)

        for sym, cfg in assets.items():
            if sym == "CASH":
                # Cash has very stable returns
                ret = cfg["drift"] + random.gauss(0, cfg["vol"])
            elif sym == "CSI300":
                ret = cfg["drift"] + equity_shock * cfg["vol"] * 0.7 + random.gauss(0, cfg["vol"] * 0.3)
            elif sym == "COMMODITY":
                ret = cfg["drift"] + equity_shock * cfg["vol"] * 0.4 + random.gauss(0, cfg["vol"] * 0.6)
            elif sym == "GOLD":
                # Gold often negatively correlated with equity in stress
                ret = cfg["drift"] - equity_shock * cfg["vol"] * 0.2 + random.gauss(0, cfg["vol"] * 0.8)
            elif sym == "CGB10Y":
                # Bond somewhat negatively correlated with equity
                ret = cfg["drift"] - equity_shock * cfg["vol"] * 0.3 + random.gauss(0, cfg["vol"] * 0.7)
            else:
                ret = cfg["drift"] + random.gauss(0, cfg["vol"])

            prev_price = prices[sym][-1]
            new_price = prev_price * (1 + ret)
            prices[sym].append(round(new_price, 4))

    return assets, prices


def generate_portfolio(assets):
    """Generate sample portfolio holdings."""
    holdings = [
        {"symbol": "CSI300", "asset_name": "沪深300", "asset_class": "equity", "weight": 0.35, "currency": "CNY"},
        {"symbol": "CGB10Y", "asset_name": "10年期国债", "asset_class": "bond", "weight": 0.30, "currency": "CNY"},
        {"symbol": "COMMODITY", "asset_name": "商品指数", "asset_class": "commodity", "weight": 0.15, "currency": "CNY"},
        {"symbol": "GOLD", "asset_name": "黄金", "asset_class": "gold", "weight": 0.10, "currency": "CNY"},
        {"symbol": "CASH", "asset_name": "现金", "asset_class": "cash", "weight": 0.10, "currency": "CNY"},
    ]
    return holdings


def generate_scenarios():
    """Generate stress test scenarios."""
    scenarios = [
        {
            "scenario_id": "equity_crash",
            "scenario_name": "权益下跌10%",
            "shocks": {"equity": -0.10, "bond": 0.01, "commodity": -0.03, "gold": 0.02, "cash": 0.00},
            "description": "假设权益资产单期下跌10%，债券小幅上涨，商品下跌，黄金避险上涨",
        },
        {
            "scenario_id": "bond_selloff",
            "scenario_name": "债券下跌3%",
            "shocks": {"equity": -0.02, "bond": -0.03, "commodity": 0.01, "gold": 0.01, "cash": 0.001},
            "description": "假设债券收益率大幅上行导致债券价格下跌3%",
        },
        {
            "scenario_id": "commodity_spike",
            "scenario_name": "商品上涨8%",
            "shocks": {"equity": -0.02, "bond": -0.01, "commodity": 0.08, "gold": 0.03, "cash": 0.00},
            "description": "假设大宗商品供给冲击导致商品价格上涨8%",
        },
        {
            "scenario_id": "stagflation_shock",
            "scenario_name": "滞胀冲击",
            "shocks": {"equity": -0.08, "bond": -0.02, "commodity": 0.06, "gold": 0.04, "cash": 0.00},
            "description": "假设经济陷入滞胀：权益下跌8%，债券下跌2%，商品上涨6%，黄金上涨4%",
        },
        {
            "scenario_id": "recession_shock",
            "scenario_name": "衰退冲击",
            "shocks": {"equity": -0.12, "bond": 0.04, "commodity": -0.05, "gold": 0.02, "cash": 0.002},
            "description": "假设经济衰退：权益下跌12%，债券避险上涨4%，商品需求下降5%",
        },
        {
            "scenario_id": "liquidity_tightening",
            "scenario_name": "流动性收紧",
            "shocks": {"equity": -0.07, "bond": -0.02, "commodity": -0.03, "gold": 0.00, "cash": 0.001},
            "description": "假设央行收紧流动性：权益下跌7%，债券下跌2%，商品下跌3%",
        },
    ]
    return scenarios


def generate_macro_regimes(dates):
    """Generate sample macro regime data aligned with dates."""
    regimes = []
    regime_cycle = ["recovery", "overheat", "stagflation", "recession"]
    idx = 0
    for i, d in enumerate(dates):
        # Change regime roughly every 2 years
        if i > 0 and i % 24 == 0:
            idx = (idx + 1) % len(regime_cycle)
        regime = regime_cycle[idx]
        macro_score = {"recovery": 65, "overheat": 55, "stagflation": 35, "recession": 25}[regime]
        macro_score += random.uniform(-5, 5)

        credit_liq = {
            "recovery": "credit_expansion_liquidity_easing",
            "overheat": "credit_expansion_liquidity_tightening",
            "stagflation": "credit_contraction_liquidity_tightening",
            "recession": "credit_contraction_liquidity_easing",
        }[regime]

        regimes.append({
            "date": d,
            "growth_inflation_regime": regime,
            "credit_liquidity_regime": credit_liq,
            "macro_score": round(macro_score, 1),
        })
    return regimes


def main():
    print("Generating PortfolioLab sample data...")

    dates = generate_monthly_dates(2014, 2025)
    assets, prices = generate_asset_prices(dates)
    holdings = generate_portfolio(assets)
    scenarios = generate_scenarios()
    macro_regimes = generate_macro_regimes(dates)

    # Write portfolio CSV
    portfolio_path = os.path.join(SAMPLE_DIR, "portfoliolab_sample_portfolio.csv")
    with open(portfolio_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["portfolio_id", "portfolio_name", "symbol", "asset_name", "asset_class", "weight", "currency"])
        for h in holdings:
            writer.writerow(["P001", "样例多资产组合", h["symbol"], h["asset_name"], h["asset_class"], h["weight"], h["currency"]])
    print(f"  Portfolio: {portfolio_path}")

    # Write prices CSV
    prices_path = os.path.join(SAMPLE_DIR, "portfoliolab_sample_prices.csv")
    with open(prices_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["symbol", "date", "close", "asset_name", "asset_class", "source"])
        for sym, cfg in assets.items():
            for i, d in enumerate(dates):
                writer.writerow([sym, d, prices[sym][i], cfg["name"], cfg["class"], "sample"])
    print(f"  Prices: {prices_path} ({len(dates) * len(assets)} rows)")

    # Write scenarios CSV
    scenarios_path = os.path.join(SAMPLE_DIR, "portfoliolab_sample_scenarios.csv")
    with open(scenarios_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["scenario_id", "scenario_name", "asset_class", "shock_type", "shock_value", "description"])
        for s in scenarios:
            for asset_class, shock_val in s["shocks"].items():
                writer.writerow([s["scenario_id"], s["scenario_name"], asset_class, "return_shock", shock_val, s["description"]])
    print(f"  Scenarios: {scenarios_path}")

    # Write macro regimes CSV
    regimes_path = os.path.join(SAMPLE_DIR, "portfoliolab_sample_macro_regimes.csv")
    with open(regimes_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["date", "growth_inflation_regime", "credit_liquidity_regime", "macro_score"])
        writer.writeheader()
        writer.writerows(macro_regimes)
    print(f"  Macro Regimes: {regimes_path}")

    print("Done!")


if __name__ == "__main__":
    main()
