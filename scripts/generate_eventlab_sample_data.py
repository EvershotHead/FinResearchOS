#!/usr/bin/env python3
"""Generate sample data for EventLab event study platform.

This script generates synthetic event, price, and benchmark data for testing.
WARNING: This is synthetic sample data for testing purposes only.
"""
import csv
import random
import math
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

# Configuration
SYMBOLS = [f"SAMPLE{i:03d}" for i in range(1, 21)]
INDUSTRIES = ["银行", "电子", "医药", "食品饮料", "计算机", "机械", "汽车", "家电"]
MARKET_CAP_GROUPS = ["large", "mid", "small"]
EVENT_TYPES = ["earnings", "buyback", "penalty", "policy"]
START_DATE = datetime(2022, 1, 4)
END_DATE = datetime(2024, 12, 31)
N_TRADING_DAYS = 700


def generate_trading_days(start: datetime, end: datetime) -> list:
    """Generate trading days (weekdays only)"""
    days = []
    current = start
    while current <= end:
        if current.weekday() < 5:
            days.append(current)
        current += timedelta(days=1)
    return days


def generate_benchmark(trading_days: list) -> list:
    """Generate benchmark index data"""
    rows = []
    price = 3000.0
    for day in trading_days:
        ret = random.gauss(0.0002, 0.012)
        price *= (1 + ret)
        rows.append({
            "benchmark_symbol": "SAMPLE_INDEX",
            "date": day.strftime("%Y-%m-%d"),
            "close": round(price, 2),
        })
    return rows


def generate_prices(trading_days: list) -> list:
    """Generate stock price data"""
    rows = []
    for symbol in SYMBOLS:
        price = random.uniform(10, 100)
        drift = random.gauss(0.0001, 0.0003)
        vol = random.uniform(0.015, 0.035)
        for day in trading_days:
            ret = random.gauss(drift, vol)
            price *= (1 + ret)
            price = max(price, 1.0)
            high = price * (1 + abs(random.gauss(0, 0.01)))
            low = price * (1 - abs(random.gauss(0, 0.01)))
            opn = price * (1 + random.gauss(0, 0.005))
            high = max(high, price, opn)
            low = min(low, price, opn)
            volume = int(random.uniform(500000, 3000000))
            amount = round(volume * price, 2)
            rows.append({
                "symbol": symbol,
                "date": day.strftime("%Y-%m-%d"),
                "open": round(opn, 2),
                "high": round(high, 2),
                "low": round(low, 2),
                "close": round(price, 2),
                "volume": volume,
                "amount": amount,
            })
    return rows


def generate_events(trading_days: list) -> list:
    """Generate sample events with different characteristics"""
    events = []
    event_id = 1

    # Generate ~80 events across symbols and types
    for i, symbol in enumerate(SYMBOLS):
        industry = INDUSTRIES[i % len(INDUSTRIES)]
        cap_group = MARKET_CAP_GROUPS[i % len(MARKET_CAP_GROUPS)]

        # 4-6 events per symbol to reach 80+ total
        n_events = random.randint(4, 6)
        event_indices = sorted(random.sample(range(150, len(trading_days) - 50), min(n_events, len(trading_days) - 200)))

        for idx in event_indices:
            event_type = random.choice(EVENT_TYPES)
            event_date = trading_days[idx]

            # Adjust stock returns around event to create realistic patterns
            events.append({
                "event_id": f"EVT{event_id:03d}",
                "symbol": symbol,
                "event_date": event_date.strftime("%Y-%m-%d"),
                "event_type": event_type,
                "event_name": f"{event_type} event for {symbol}",
                "description": f"Sample {event_type} event",
                "industry": industry,
                "market_cap_group": cap_group,
                "source": "sample",
            })
            event_id += 1

    return events


def main():
    output_dir = Path(__file__).parent.parent / "backend" / "data" / "samples"
    output_dir.mkdir(parents=True, exist_ok=True)

    print("Generating EventLab sample data...")

    # Generate trading days
    trading_days = generate_trading_days(START_DATE, END_DATE)
    print(f"Generated {len(trading_days)} trading days")

    # Generate benchmark
    benchmark = generate_benchmark(trading_days)
    benchmark_path = output_dir / "eventlab_sample_benchmark.csv"
    with open(benchmark_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["benchmark_symbol", "date", "close"])
        writer.writeheader()
        writer.writerows(benchmark)
    print(f"Generated benchmark data: {len(benchmark)} rows -> {benchmark_path}")

    # Generate prices
    prices = generate_prices(trading_days)
    prices_path = output_dir / "eventlab_sample_prices.csv"
    with open(prices_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["symbol", "date", "open", "high", "low", "close", "volume", "amount"])
        writer.writeheader()
        writer.writerows(prices)
    print(f"Generated price data: {len(prices)} rows -> {prices_path}")

    # Generate events
    events = generate_events(trading_days)
    events_path = output_dir / "eventlab_sample_events.csv"
    with open(events_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["event_id", "symbol", "event_date", "event_type", "event_name", "description", "industry", "market_cap_group", "source"])
        writer.writeheader()
        writer.writerows(events)
    print(f"Generated event data: {len(events)} rows -> {events_path}")

    print("\nDone! EventLab sample data generated successfully.")


if __name__ == "__main__":
    main()
