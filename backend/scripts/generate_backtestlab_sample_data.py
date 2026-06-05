#!/usr/bin/env python3
"""Generate sample data for BacktestLab."""
import os
import sys
import numpy as np
import pandas as pd
from datetime import datetime

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SAMPLE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "samples")
os.makedirs(SAMPLE_DIR, exist_ok=True)


def generate_prices(start_date="2014-01-31", end_date="2025-12-31"):
    """Generate synthetic monthly prices for 5 asset classes."""
    np.random.seed(42)
    dates = pd.date_range(start_date, end_date, freq="ME")

    asset_params = {
        "CSI300": {"drift": 0.005, "vol": 0.05, "name": "沪深300", "cls": "equity"},
        "CGB10Y": {"drift": 0.002, "vol": 0.015, "name": "10年期国债", "cls": "bond"},
        "COMMODITY": {"drift": 0.003, "vol": 0.06, "name": "商品指数", "cls": "commodity"},
        "GOLD": {"drift": 0.004, "vol": 0.04, "name": "黄金", "cls": "gold"},
        "CASH": {"drift": 0.002, "vol": 0.002, "name": "现金", "cls": "cash"},
    }

    # Correlation structure
    corr = np.array([
        [1.0, -0.2, 0.3, -0.1, 0.0],
        [-0.2, 1.0, -0.1, 0.1, 0.3],
        [0.3, -0.1, 1.0, 0.2, 0.0],
        [-0.1, 0.1, 0.2, 1.0, 0.0],
        [0.0, 0.3, 0.0, 0.0, 1.0],
    ])

    assets = list(asset_params.keys())
    n = len(dates)
    returns = np.random.multivariate_normal(
        mean=[asset_params[a]["drift"] for a in assets],
        cov=np.outer([asset_params[a]["vol"] for a in assets], [asset_params[a]["vol"] for a in assets]) * corr,
        size=n,
    )

    rows = []
    prices = {a: 100.0 for a in assets}
    for i, dt in enumerate(dates):
        for j, sym in enumerate(assets):
            ret = returns[i, j]
            prices[sym] *= (1 + ret)
            p = prices[sym]
            rows.append({
                "symbol": sym,
                "date": dt.strftime("%Y-%m-%d"),
                "open": round(p * 0.998, 2),
                "high": round(p * 1.005, 2),
                "low": round(p * 0.995, 2),
                "close": round(p, 2),
                "volume": int(np.random.uniform(1e6, 1e7)),
                "amount": round(p * np.random.uniform(1e6, 1e7), 0),
                "asset_name": asset_params[sym]["name"],
                "asset_class": asset_params[sym]["cls"],
                "source": "sample",
            })

    df = pd.DataFrame(rows)
    path = os.path.join(SAMPLE_DIR, "backtestlab_sample_prices.csv")
    df.to_csv(path, index=False)
    print(f"Generated {path}: {len(df)} rows, {len(assets)} assets")
    return df


def generate_benchmark(prices_df):
    """Generate a 60/40 benchmark."""
    assets = ["CSI300", "CGB10Y"]
    weights = {"CSI300": 0.6, "CGB10Y": 0.4}

    pivot = prices_df[prices_df["symbol"].isin(assets)].pivot_table(
        index="date", columns="symbol", values="close"
    )
    rets = pivot.pct_change().dropna()
    bench_ret = sum(rets[a] * weights[a] for a in assets)
    bench_nav = (1 + bench_ret).cumprod() * 1000

    rows = []
    for dt, val in bench_nav.items():
        rows.append({
            "benchmark_symbol": "BENCHMARK",
            "date": dt,
            "close": round(float(val), 2),
            "benchmark_name": "60/40基准",
            "source": "sample",
        })

    df = pd.DataFrame(rows)
    path = os.path.join(SAMPLE_DIR, "backtestlab_sample_benchmark.csv")
    df.to_csv(path, index=False)
    print(f"Generated {path}: {len(df)} rows")
    return df


def generate_momentum_signals(prices_df):
    """Generate momentum rotation signals."""
    pivot = prices_df.pivot_table(index="date", columns="symbol", values="close")
    pivot.index = pd.to_datetime(pivot.index)

    rows = []
    for i in range(12, len(pivot)):
        dt = pivot.index[i]
        lookback = 12
        momentum = pivot.iloc[i] / pivot.iloc[i - lookback] - 1

        # Remove CASH from rotation
        momentum = momentum.drop("CASH", errors="ignore")

        # Rank
        ranked = momentum.rank(ascending=False)
        top_n = 2
        selected = ranked[ranked <= top_n].index.tolist()

        for sym in momentum.index:
            score = float(momentum[sym])
            signal = 1 if sym in selected else 0
            weight = 1.0 / top_n if sym in selected else 0.0
            rows.append({
                "date": dt.strftime("%Y-%m-%d"),
                "symbol": sym,
                "signal": signal,
                "score": round(score, 6),
                "target_weight": round(weight, 4),
                "source": "sample",
            })

    df = pd.DataFrame(rows)
    path = os.path.join(SAMPLE_DIR, "backtestlab_sample_signals.csv")
    df.to_csv(path, index=False)
    print(f"Generated {path}: {len(df)} rows")
    return df


def generate_factor_signals(prices_df):
    """Generate factor-based signals (momentum factor)."""
    pivot = prices_df.pivot_table(index="date", columns="symbol", values="close")
    pivot.index = pd.to_datetime(pivot.index)

    rows = []
    for i in range(12, len(pivot)):
        dt = pivot.index[i]
        # 12-month momentum
        factor_value = pivot.iloc[i] / pivot.iloc[i - 12] - 1

        ranked = factor_value.rank(ascending=False)
        n = len(factor_value)
        quantile = ranked / n

        for sym in factor_value.index:
            fv = float(factor_value[sym])
            q = float(quantile[sym])
            signal = 1 if q <= 0.2 else 0
            weight = 1.0 / max(1, int(n * 0.2)) if signal == 1 else 0.0
            rows.append({
                "date": dt.strftime("%Y-%m-%d"),
                "symbol": sym,
                "factor_name": "momentum_12m",
                "factor_value": round(fv, 6),
                "rank": int(ranked[sym]),
                "quantile": round(q, 4),
                "signal": signal,
                "target_weight": round(weight, 4),
            })

    df = pd.DataFrame(rows)
    path = os.path.join(SAMPLE_DIR, "backtestlab_sample_factor_signals.csv")
    df.to_csv(path, index=False)
    print(f"Generated {path}: {len(df)} rows")
    return df


def generate_macro_signals():
    """Generate macro rotation signals aligned with regime cycles."""
    dates = pd.date_range("2014-01-31", "2025-12-31", freq="ME")

    # Define regime cycle: recovery -> overheat -> stagflation -> recession
    regime_cycle = ["recovery", "overheat", "stagflation", "recession"]
    regime_weights = {
        "recovery": {"equity": 0.40, "bond": 0.25, "commodity": 0.15, "gold": 0.10, "cash": 0.10},
        "overheat": {"equity": 0.25, "bond": 0.15, "commodity": 0.30, "gold": 0.20, "cash": 0.10},
        "stagflation": {"equity": 0.15, "bond": 0.20, "commodity": 0.25, "gold": 0.30, "cash": 0.10},
        "recession": {"equity": 0.15, "bond": 0.35, "commodity": 0.10, "gold": 0.15, "cash": 0.25},
    }
    regime_signals = {
        "recovery": {"equity": "positive", "bond": "neutral", "commodity": "neutral", "gold": "neutral", "cash": "negative"},
        "overheat": {"equity": "neutral", "bond": "negative", "commodity": "positive", "gold": "positive", "cash": "neutral"},
        "stagflation": {"equity": "negative", "bond": "neutral", "commodity": "positive", "gold": "positive", "cash": "neutral"},
        "recession": {"equity": "negative", "bond": "positive", "commodity": "negative", "gold": "neutral", "cash": "positive"},
    }

    rows = []
    regime_idx = 0
    for i, dt in enumerate(dates):
        if i > 0 and i % 24 == 0:
            regime_idx = (regime_idx + 1) % len(regime_cycle)
        regime = regime_cycle[regime_idx]

        for asset_class in ["equity", "bond", "commodity", "gold", "cash"]:
            rows.append({
                "date": dt.strftime("%Y-%m-%d"),
                "asset_class": asset_class,
                "signal": regime_signals[regime][asset_class],
                "score": round(regime_weights[regime][asset_class] * 100, 1),
                "target_weight": regime_weights[regime][asset_class],
                "reason": f"样本内{regime}阶段{asset_class}研究权重",
            })

    df = pd.DataFrame(rows)
    path = os.path.join(SAMPLE_DIR, "backtestlab_sample_macro_signals.csv")
    df.to_csv(path, index=False)
    print(f"Generated {path}: {len(df)} rows")
    return df


if __name__ == "__main__":
    prices_df = generate_prices()
    generate_benchmark(prices_df)
    generate_momentum_signals(prices_df)
    generate_factor_signals(prices_df)
    generate_macro_signals()
    print("All BacktestLab sample data generated.")
