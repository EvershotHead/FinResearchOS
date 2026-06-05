#!/usr/bin/env python3
"""Generate sample data for FactorLab

This script generates synthetic OHLCV data for 20 stocks with different
characteristics (momentum, mean-reversion, high/low volatility, liquidity).

WARNING: This is synthetic sample data for testing purposes only.
"""

import random
import math
from datetime import datetime, timedelta
from pathlib import Path

# Set random seed for reproducibility
random.seed(42)

# Configuration
NUM_STOCKS = 20
TRADING_DAYS = 300
START_DATE = datetime(2023, 1, 3)

# Stock characteristics
STOCK_PROFILES = [
    {"id": "SAMPLE001", "name": "样例股票001", "industry": "银行", "market_cap": 100e9, "style": "low_vol"},
    {"id": "SAMPLE002", "name": "样例股票002", "industry": "电子", "market_cap": 150e9, "style": "momentum"},
    {"id": "SAMPLE003", "name": "样例股票003", "industry": "食品饮料", "market_cap": 200e9, "style": "low_vol"},
    {"id": "SAMPLE004", "name": "样例股票004", "industry": "医药", "market_cap": 80e9, "style": "high_vol"},
    {"id": "SAMPLE005", "name": "样例股票005", "industry": "房地产", "market_cap": 120e9, "style": "mean_revert"},
    {"id": "SAMPLE006", "name": "样例股票006", "industry": "计算机", "market_cap": 90e9, "style": "momentum"},
    {"id": "SAMPLE007", "name": "样例股票007", "industry": "传媒", "market_cap": 60e9, "style": "high_vol"},
    {"id": "SAMPLE008", "name": "样例股票008", "industry": "机械", "market_cap": 70e9, "style": "mean_revert"},
    {"id": "SAMPLE009", "name": "样例股票009", "industry": "汽车", "market_cap": 110e9, "style": "momentum"},
    {"id": "SAMPLE010", "name": "样例股票010", "industry": "家电", "market_cap": 130e9, "style": "low_vol"},
    {"id": "SAMPLE011", "name": "样例股票011", "industry": "纺织服装", "market_cap": 40e9, "style": "high_vol"},
    {"id": "SAMPLE012", "name": "样例股票012", "industry": "化工", "market_cap": 85e9, "style": "mean_revert"},
    {"id": "SAMPLE013", "name": "样例股票013", "industry": "钢铁", "market_cap": 95e9, "style": "low_vol"},
    {"id": "SAMPLE014", "name": "样例股票014", "industry": "有色金属", "market_cap": 75e9, "style": "high_vol"},
    {"id": "SAMPLE015", "name": "样例股票015", "industry": "建筑材料", "market_cap": 55e9, "style": "mean_revert"},
    {"id": "SAMPLE016", "name": "样例股票016", "industry": "交通运输", "market_cap": 140e9, "style": "low_vol"},
    {"id": "SAMPLE017", "name": "样例股票017", "industry": "公用事业", "market_cap": 160e9, "style": "low_vol"},
    {"id": "SAMPLE018", "name": "样例股票018", "industry": "农林牧渔", "market_cap": 50e9, "style": "high_vol"},
    {"id": "SAMPLE019", "name": "样例股票019", "industry": "商业贸易", "market_cap": 65e9, "style": "mean_revert"},
    {"id": "SAMPLE020", "name": "样例股票020", "industry": "休闲服务", "market_cap": 45e9, "style": "momentum"},
]


def get_style_params(style: str) -> dict:
    """Get parameters for different stock styles"""
    params = {
        "momentum": {
            "drift": 0.0008,  # Positive drift
            "volatility": 0.018,
            "mean_reversion": 0.0,
            "volume_base": 1500000,
        },
        "mean_revert": {
            "drift": 0.0002,
            "volatility": 0.020,
            "mean_reversion": 0.05,  # Strong mean reversion
            "volume_base": 1000000,
        },
        "high_vol": {
            "drift": 0.0003,
            "volatility": 0.035,  # High volatility
            "mean_reversion": 0.01,
            "volume_base": 800000,
        },
        "low_vol": {
            "drift": 0.0004,
            "volatility": 0.010,  # Low volatility
            "mean_reversion": 0.02,
            "volume_base": 2000000,
        },
    }
    return params.get(style, params["momentum"])


def generate_trading_days(start_date: datetime, num_days: int) -> list:
    """Generate list of trading days (skip weekends)"""
    dates = []
    current = start_date
    while len(dates) < num_days:
        if current.weekday() < 5:  # Monday to Friday
            dates.append(current)
        current += timedelta(days=1)
    return dates


def generate_stock_data(profile: dict, dates: list) -> list:
    """Generate OHLCV data for a single stock"""
    params = get_style_params(profile["style"])

    # Starting price between 10 and 100
    base_price = random.uniform(10, 100)

    data = []
    price = base_price
    volume_history = []

    for i, date in enumerate(dates):
        # Generate daily return
        # Random component
        random_return = random.gauss(params["drift"], params["volatility"])

        # Mean reversion component
        if params["mean_reversion"] > 0 and i > 20:
            # Calculate distance from 20-day moving average
            if len(data) >= 20:
                recent_closes = [d["close"] for d in data[-20:]]
                ma20 = sum(recent_closes) / len(recent_closes)
                mean_revert = params["mean_reversion"] * (ma20 - price) / price
                random_return += mean_revert

        # Update price
        price = price * (1 + random_return)
        price = max(price, 1.0)  # Ensure price stays positive

        # Generate OHLC from close
        daily_vol = abs(random.gauss(0, params["volatility"] / 2))
        high = price * (1 + daily_vol)
        low = price * (1 - daily_vol)
        open_price = price * (1 + random.gauss(0, params["volatility"] / 4))

        # Ensure high >= max(open, close) and low <= min(open, close)
        high = max(high, price, open_price)
        low = min(low, price, open_price)

        # Generate volume with some autocorrelation
        if i == 0:
            volume = params["volume_base"]
        else:
            # Volume autocorrelation
            volume_shock = random.gauss(0, 0.3)
            volume = volume_history[-1] * (1 + volume_shock)
            volume = max(volume, params["volume_base"] * 0.3)

        volume = int(volume)
        volume_history.append(volume)

        # Amount = volume * average price
        amount = volume * (high + low) / 2

        # Turnover proxy (random but somewhat persistent)
        turnover = random.uniform(0.005, 0.03)

        data.append({
            "symbol": profile["id"],
            "date": date.strftime("%Y-%m-%d"),
            "open": round(open_price, 2),
            "high": round(high, 2),
            "low": round(low, 2),
            "close": round(price, 2),
            "volume": volume,
            "amount": round(amount, 2),
            "turnover": round(turnover, 4),
        })

    return data


def main():
    """Generate sample data files"""
    print("Generating FactorLab sample data...")

    # Generate trading days
    dates = generate_trading_days(START_DATE, TRADING_DAYS)
    print(f"Generated {len(dates)} trading days from {dates[0].strftime('%Y-%m-%d')} to {dates[-1].strftime('%Y-%m-%d')}")

    # Generate OHLCV data for all stocks
    all_data = []
    for profile in STOCK_PROFILES:
        stock_data = generate_stock_data(profile, dates)
        all_data.extend(stock_data)
        print(f"  Generated {len(stock_data)} rows for {profile['id']} ({profile['style']})")

    # Write OHLCV CSV
    output_dir = Path(__file__).parent.parent / "backend" / "data" / "samples"
    output_dir.mkdir(parents=True, exist_ok=True)

    ohlcv_path = output_dir / "factorlab_sample_ohlcv.csv"
    with open(ohlcv_path, "w") as f:
        # Header
        f.write("symbol,date,open,high,low,close,volume,amount,turnover\n")
        # Data
        for row in all_data:
            f.write(f"{row['symbol']},{row['date']},{row['open']},{row['high']},{row['low']},{row['close']},{row['volume']},{row['amount']},{row['turnover']}\n")

    print(f"\nWrote OHLCV data to: {ohlcv_path}")
    print(f"Total rows: {len(all_data)}")

    # Write universe CSV
    universe_path = output_dir / "factorlab_sample_universe.csv"
    with open(universe_path, "w") as f:
        f.write("symbol,name,industry,market_cap\n")
        for profile in STOCK_PROFILES:
            f.write(f"{profile['id']},{profile['name']},{profile['industry']},{int(profile['market_cap'])}\n")

    print(f"Wrote universe data to: {universe_path}")
    print(f"Total stocks: {len(STOCK_PROFILES)}")

    print("\nDone! Sample data generated successfully.")
    print("\nStock styles:")
    for profile in STOCK_PROFILES:
        print(f"  {profile['id']}: {profile['style']} ({profile['industry']})")


if __name__ == "__main__":
    main()
