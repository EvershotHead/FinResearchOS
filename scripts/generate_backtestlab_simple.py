#!/usr/bin/env python3
"""Generate sample data for BacktestLab using only standard library."""
import os
import csv
import random
import math
from datetime import datetime, timedelta

SAMPLE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend", "data", "samples")
os.makedirs(SAMPLE_DIR, exist_ok=True)

random.seed(42)


def get_month_end(year, month):
    """Get the last day of a given month."""
    if month == 12:
        return datetime(year, 12, 31)
    return datetime(year, month + 1, 1) - timedelta(days=1)


def generate_prices():
    """Generate synthetic monthly prices."""
    # Generate dates (month-end)
    dates = []
    for year in range(2014, 2026):
        for month in range(1, 13):
            dt = get_month_end(year, month)
            dates.append(dt.strftime("%Y-%m-%d"))

    assets = {
        "CSI300": {"name": "沪深300", "cls": "equity", "drift": 0.005, "vol": 0.05},
        "CGB10Y": {"name": "10年期国债", "cls": "bond", "drift": 0.002, "vol": 0.015},
        "COMMODITY": {"name": "商品指数", "cls": "commodity", "drift": 0.003, "vol": 0.06},
        "GOLD": {"name": "黄金", "cls": "gold", "drift": 0.004, "vol": 0.04},
        "CASH": {"name": "现金", "cls": "cash", "drift": 0.002, "vol": 0.002},
    }

    rows = []
    prices = {a: 100.0 for a in assets}

    for dt_str in dates:
        for sym, params in assets.items():
            # Random return
            ret = random.gauss(params["drift"], params["vol"])
            prices[sym] *= (1 + ret)
            p = prices[sym]
            rows.append({
                "symbol": sym,
                "date": dt_str,
                "open": round(p * 0.998, 2),
                "high": round(p * 1.005, 2),
                "low": round(p * 0.995, 2),
                "close": round(p, 2),
                "volume": int(random.uniform(1e6, 1e7)),
                "amount": round(p * random.uniform(1e6, 1e7), 0),
                "asset_name": params["name"],
                "asset_class": params["cls"],
                "source": "sample",
            })

    return rows, dates


def generate_benchmark(prices_rows):
    """Generate 60/40 benchmark."""
    # Group by date
    by_date = {}
    for row in prices_rows:
        dt = row["date"]
        if dt not in by_date:
            by_date[dt] = {}
        by_date[dt][row["symbol"]] = row["close"]

    dates = sorted(by_date.keys())
    rows = []
    bench_val = 1000.0

    for i in range(1, len(dates)):
        dt = dates[i]
        prev_dt = dates[i - 1]
        curr = by_date[dt]
        prev = by_date[prev_dt]

        # 60% CSI300 + 40% CGB10Y
        ret = 0.0
        if "CSI300" in curr and "CSI300" in prev:
            ret += 0.6 * (curr["CSI300"] / prev["CSI300"] - 1)
        if "CGB10Y" in curr and "CGB10Y" in prev:
            ret += 0.4 * (curr["CGB10Y"] / prev["CGB10Y"] - 1)

        bench_val *= (1 + ret)
        rows.append({
            "benchmark_symbol": "BENCHMARK",
            "date": dt,
            "close": round(bench_val, 2),
            "benchmark_name": "60/40基准",
            "source": "sample",
        })

    return rows


def generate_signals(prices_rows):
    """Generate momentum rotation signals."""
    # Group by symbol and date
    by_sym = {}
    for row in prices_rows:
        sym = row["symbol"]
        if sym not in by_sym:
            by_sym[sym] = {}
        by_sym[sym][row["date"]] = row["close"]

    dates = sorted(set(row["date"] for row in prices_rows))
    symbols = [s for s in by_sym.keys() if s != "CASH"]

    rows = []
    for i in range(12, len(dates)):
        dt = dates[i]
        dt_prev = dates[i - 12]

        # Calculate momentum
        momentum = {}
        for sym in symbols:
            if dt in by_sym[sym] and dt_prev in by_sym[sym]:
                momentum[sym] = by_sym[sym][dt] / by_sym[sym][dt_prev] - 1

        # Rank and select top 2
        ranked = sorted(momentum.items(), key=lambda x: x[1], reverse=True)
        selected = [s for s, m in ranked[:2] if m > 0]

        for sym in symbols:
            score = momentum.get(sym, 0)
            signal = 1 if sym in selected else 0
            weight = 0.5 if sym in selected else 0.0
            rows.append({
                "date": dt,
                "symbol": sym,
                "signal": signal,
                "score": round(score, 6),
                "target_weight": round(weight, 4),
                "source": "sample",
            })

    return rows


if __name__ == "__main__":
    print("Generating BacktestLab sample data...")

    # Generate prices
    prices_rows, dates = generate_prices()
    path = os.path.join(SAMPLE_DIR, "backtestlab_sample_prices.csv")
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=prices_rows[0].keys())
        writer.writeheader()
        writer.writerows(prices_rows)
    print(f"Generated {path}: {len(prices_rows)} rows")

    # Generate benchmark
    bench_rows = generate_benchmark(prices_rows)
    path = os.path.join(SAMPLE_DIR, "backtestlab_sample_benchmark.csv")
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=bench_rows[0].keys())
        writer.writeheader()
        writer.writerows(bench_rows)
    print(f"Generated {path}: {len(bench_rows)} rows")

    # Generate signals
    signal_rows = generate_signals(prices_rows)
    path = os.path.join(SAMPLE_DIR, "backtestlab_sample_signals.csv")
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=signal_rows[0].keys())
        writer.writeheader()
        writer.writerows(signal_rows)
    print(f"Generated {path}: {len(signal_rows)} rows")

    # Generate factor signals (same as momentum for simplicity)
    path = os.path.join(SAMPLE_DIR, "backtestlab_sample_factor_signals.csv")
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["date", "symbol", "factor_name", "factor_value", "rank", "quantile", "signal", "target_weight"])
        writer.writeheader()
        for row in signal_rows:
            writer.writerow({
                "date": row["date"],
                "symbol": row["symbol"],
                "factor_name": "momentum_12m",
                "factor_value": row["score"],
                "rank": 0,
                "quantile": 0.0,
                "signal": row["signal"],
                "target_weight": row["target_weight"],
            })
    print(f"Generated {path}")

    # Generate macro signals
    macro_rows = []
    regimes = ["recovery", "overheat", "stagflation", "recession"]
    regime_weights = {
        "recovery": {"equity": 0.40, "bond": 0.25, "commodity": 0.15, "gold": 0.10, "cash": 0.10},
        "overheat": {"equity": 0.25, "bond": 0.15, "commodity": 0.30, "gold": 0.20, "cash": 0.10},
        "stagflation": {"equity": 0.15, "bond": 0.20, "commodity": 0.25, "gold": 0.30, "cash": 0.10},
        "recession": {"equity": 0.15, "bond": 0.35, "commodity": 0.10, "gold": 0.15, "cash": 0.25},
    }
    regime_idx = 0
    for i, dt in enumerate(dates):
        if i > 0 and i % 24 == 0:
            regime_idx = (regime_idx + 1) % len(regimes)
        regime = regimes[regime_idx]
        for asset_class in ["equity", "bond", "commodity", "gold", "cash"]:
            macro_rows.append({
                "date": dt,
                "asset_class": asset_class,
                "signal": "positive" if regime_weights[regime][asset_class] > 0.2 else "neutral",
                "score": round(regime_weights[regime][asset_class] * 100, 1),
                "target_weight": regime_weights[regime][asset_class],
                "reason": f"样本内{regime}阶段{asset_class}研究权重",
            })

    path = os.path.join(SAMPLE_DIR, "backtestlab_sample_macro_signals.csv")
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=macro_rows[0].keys())
        writer.writeheader()
        writer.writerows(macro_rows)
    print(f"Generated {path}: {len(macro_rows)} rows")

    print("All BacktestLab sample data generated.")
