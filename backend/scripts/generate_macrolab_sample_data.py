#!/usr/bin/env python3
"""
Generate sample data for MacroLab.
This is synthetic data for testing purposes only.
"""
import csv
import math
import random
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)

# Configuration
START_YEAR = 2014
END_YEAR = 2025
SAMPLE_DIR = Path(__file__).parent.parent / "data" / "samples"

# Indicator metadata
INDICATOR_METADATA = [
    {"indicator_code": "PMI", "indicator_name": "制造业PMI", "category": "growth", "frequency": "monthly", "unit": "index", "direction": "positive", "description": "PMI高于50通常表示制造业扩张"},
    {"indicator_code": "CPI_YOY", "indicator_name": "CPI同比", "category": "inflation", "frequency": "monthly", "unit": "percent", "direction": "neutral", "description": "衡量居民消费价格同比变化"},
    {"indicator_code": "PPI_YOY", "indicator_name": "PPI同比", "category": "inflation", "frequency": "monthly", "unit": "percent", "direction": "neutral", "description": "衡量工业生产者出厂价格同比变化"},
    {"indicator_code": "M2_YOY", "indicator_name": "M2同比", "category": "liquidity", "frequency": "monthly", "unit": "percent", "direction": "positive", "description": "广义货币供应量同比增速"},
    {"indicator_code": "TSF_YOY", "indicator_name": "社融存量同比", "category": "credit", "frequency": "monthly", "unit": "percent", "direction": "positive", "description": "社会融资规模存量同比增速"},
    {"indicator_code": "CREDIT_GROWTH", "indicator_name": "信贷增速", "category": "credit", "frequency": "monthly", "unit": "percent", "direction": "positive", "description": "金融机构贷款余额同比增速"},
    {"indicator_code": "CGB_10Y", "indicator_name": "10年期国债收益率", "category": "interest_rate", "frequency": "monthly", "unit": "percent", "direction": "negative", "description": "10年期国债到期收益率"},
    {"indicator_code": "CGB_1Y", "indicator_name": "1年期国债收益率", "category": "interest_rate", "frequency": "monthly", "unit": "percent", "direction": "negative", "description": "1年期国债到期收益率"},
    {"indicator_code": "CREDIT_SPREAD", "indicator_name": "信用利差", "category": "interest_rate", "frequency": "monthly", "unit": "bps", "direction": "negative", "description": "AA+企业债与国债利差"},
    {"indicator_code": "USD_CNY", "indicator_name": "美元兑人民币", "category": "exchange_rate", "frequency": "monthly", "unit": "rate", "direction": "negative", "description": "美元兑人民币汇率"},
    {"indicator_code": "EXPORT_YOY", "indicator_name": "出口同比", "category": "external", "frequency": "monthly", "unit": "percent", "direction": "positive", "description": "出口金额同比增速"},
    {"indicator_code": "IMPORT_YOY", "indicator_name": "进口同比", "category": "external", "frequency": "monthly", "unit": "percent", "direction": "positive", "description": "进口金额同比增速"},
    {"indicator_code": "INDUSTRIAL_PRODUCTION_YOY", "indicator_name": "工业增加值同比", "category": "growth", "frequency": "monthly", "unit": "percent", "direction": "positive", "description": "规模以上工业增加值同比增速"},
    {"indicator_code": "RETAIL_SALES_YOY", "indicator_name": "社会消费品零售同比", "category": "growth", "frequency": "monthly", "unit": "percent", "direction": "positive", "description": "社会消费品零售总额同比增速"},
    {"indicator_code": "FIXED_ASSET_INVESTMENT_YOY", "indicator_name": "固定资产投资同比", "category": "growth", "frequency": "monthly", "unit": "percent", "direction": "positive", "description": "固定资产投资完成额同比增速"},
]

# Asset definitions
ASSETS = [
    {"asset_code": "CSI300", "asset_name": "沪深300", "asset_class": "equity"},
    {"asset_code": "CGB10Y", "asset_name": "10年期国债", "asset_class": "bond"},
    {"asset_code": "COMMODITY", "asset_name": "商品指数", "asset_class": "commodity"},
    {"asset_code": "GOLD", "asset_name": "黄金", "asset_class": "gold"},
    {"asset_code": "CASH", "asset_name": "现金", "asset_class": "cash"},
]


def generate_monthly_dates(start_year, end_year):
    """Generate end-of-month dates."""
    dates = []
    for year in range(start_year, end_year + 1):
        for month in range(1, 13):
            # Last day of month
            if month == 12:
                next_month = datetime(year + 1, 1, 1)
            else:
                next_month = datetime(year, month + 1, 1)
            last_day = next_month - timedelta(days=1)
            dates.append(last_day.strftime("%Y-%m-%d"))
    return dates


def get_macro_cycle_phase(date_str):
    """Get approximate macro cycle phase for synthetic data."""
    year = int(date_str[:4])
    month = int(date_str[5:7])
    t = year + (month - 1) / 12.0

    # Simplified cycle phases
    if t < 2015.5:  # 2014-2015H1: weak growth, easy liquidity
        return "recession", 0.3
    elif t < 2017.5:  # 2015H2-2017: recovery/reflation
        return "recovery", 0.7
    elif t < 2019.5:  # 2018-2019H1: credit contraction
        return "stagflation", 0.4
    elif t < 2020.5:  # 2019H2-2020H1: shock
        return "recession", 0.2
    elif t < 2021.5:  # 2020H2-2021H1: reflation
        return "recovery", 0.8
    elif t < 2022.5:  # 2021H2-2022: inflation/commodity up
        return "overheat", 0.6
    elif t < 2023.5:  # 2022H2-2023: growth down
        return "recession", 0.35
    else:  # 2024-2025: mild recovery
        return "recovery", 0.55


def generate_indicator_value(indicator_code, date_str, phase, intensity):
    """Generate synthetic indicator value based on macro cycle."""
    year = int(date_str[:4])
    month = int(date_str[5:7])
    t = year + (month - 1) / 12.0

    # Base values and cycle sensitivities
    configs = {
        "PMI": {"base": 50.0, "cycle_sens": 3.0, "noise": 1.0},
        "CPI_YOY": {"base": 2.0, "cycle_sens": 1.0, "noise": 0.5},
        "PPI_YOY": {"base": 0.0, "cycle_sens": 4.0, "noise": 1.5},
        "M2_YOY": {"base": 10.0, "cycle_sens": 2.0, "noise": 1.0},
        "TSF_YOY": {"base": 11.0, "cycle_sens": 3.0, "noise": 1.5},
        "CREDIT_GROWTH": {"base": 12.0, "cycle_sens": 2.5, "noise": 1.0},
        "CGB_10Y": {"base": 3.2, "cycle_sens": 0.5, "noise": 0.2},
        "CGB_1Y": {"base": 2.5, "cycle_sens": 0.4, "noise": 0.15},
        "CREDIT_SPREAD": {"base": 100, "cycle_sens": 30, "noise": 15},
        "USD_CNY": {"base": 6.8, "cycle_sens": 0.3, "noise": 0.1},
        "EXPORT_YOY": {"base": 5.0, "cycle_sens": 8.0, "noise": 3.0},
        "IMPORT_YOY": {"base": 4.0, "cycle_sens": 6.0, "noise": 3.0},
        "INDUSTRIAL_PRODUCTION_YOY": {"base": 6.0, "cycle_sens": 3.0, "noise": 1.5},
        "RETAIL_SALES_YOY": {"base": 8.0, "cycle_sens": 2.5, "noise": 1.5},
        "FIXED_ASSET_INVESTMENT_YOY": {"base": 6.0, "cycle_sens": 3.0, "noise": 1.5},
    }

    cfg = configs.get(indicator_code, {"base": 0, "cycle_sens": 1, "noise": 1})

    # Phase adjustment
    phase_adj = {
        "recovery": 1.0,
        "overheat": 0.5,
        "stagflation": -0.5,
        "recession": -1.0,
    }.get(phase, 0)

    value = cfg["base"] + phase_adj * cfg["cycle_sens"] * intensity + random.gauss(0, cfg["noise"])

    # Special adjustments for specific periods
    if indicator_code == "PMI":
        if phase == "recession":
            value = min(value, 49.5)
        elif phase == "recovery":
            value = max(value, 50.5)
    elif indicator_code == "CPI_YOY":
        if phase == "overheat":
            value = max(value, 2.5)
    elif indicator_code == "PPI_YOY":
        if phase == "overheat":
            value = max(value, 3.0)
        elif phase == "recession":
            value = min(value, -1.0)

    return round(value, 2)


def generate_asset_returns(date_str, phase, intensity):
    """Generate synthetic asset returns based on macro cycle."""
    # Return adjustments by phase
    phase_returns = {
        "recovery": {"CSI300": 0.015, "CGB10Y": 0.003, "COMMODITY": 0.008, "GOLD": 0.002, "CASH": 0.002},
        "overheat": {"CSI300": 0.005, "CGB10Y": -0.003, "COMMODITY": 0.020, "GOLD": 0.010, "CASH": 0.002},
        "stagflation": {"CSI300": -0.010, "CGB10Y": 0.001, "COMMODITY": 0.005, "GOLD": 0.012, "CASH": 0.002},
        "recession": {"CSI300": -0.015, "CGB10Y": 0.008, "COMMODITY": -0.010, "GOLD": 0.005, "CASH": 0.002},
    }

    base_returns = phase_returns.get(phase, phase_returns["recovery"])

    # Add noise
    returns = {}
    for asset, base_ret in base_returns.items():
        noise = random.gauss(0, 0.03)
        returns[asset] = round(base_ret + noise * intensity, 4)

    return returns


def main():
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    dates = generate_monthly_dates(START_YEAR, END_YEAR)

    # Generate indicators
    print("Generating macro indicators...")
    indicator_rows = []
    for date_str in dates:
        phase, intensity = get_macro_cycle_phase(date_str)
        for meta in INDICATOR_METADATA:
            value = generate_indicator_value(meta["indicator_code"], date_str, phase, intensity)
            indicator_rows.append({
                "indicator_code": meta["indicator_code"],
                "indicator_name": meta["indicator_name"],
                "date": date_str,
                "value": value,
                "frequency": "monthly",
                "category": meta["category"],
                "source": "sample",
            })

    with open(SAMPLE_DIR / "macrolab_sample_indicators.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["indicator_code", "indicator_name", "date", "value", "frequency", "category", "source"])
        writer.writeheader()
        writer.writerows(indicator_rows)
    print(f"  Generated {len(indicator_rows)} indicator rows")

    # Generate indicator metadata
    print("Generating indicator metadata...")
    with open(SAMPLE_DIR / "macrolab_sample_indicator_metadata.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["indicator_code", "indicator_name", "category", "frequency", "unit", "direction", "description"])
        writer.writeheader()
        writer.writerows(INDICATOR_METADATA)
    print(f"  Generated {len(INDICATOR_METADATA)} metadata rows")

    # Generate asset prices
    print("Generating asset prices...")
    asset_rows = []
    prices = {a["asset_code"]: 100.0 for a in ASSETS}  # Starting prices

    for date_str in dates:
        phase, intensity = get_macro_cycle_phase(date_str)
        returns = generate_asset_returns(date_str, phase, intensity)

        for asset in ASSETS:
            code = asset["asset_code"]
            ret = returns[code]
            prices[code] = prices[code] * (1 + ret)
            if code == "CASH":
                prices[code] = 1.0  # Cash stays at 1

            asset_rows.append({
                "asset_code": code,
                "asset_name": asset["asset_name"],
                "asset_class": asset["asset_class"],
                "date": date_str,
                "close": round(prices[code], 2),
                "source": "sample",
            })

    with open(SAMPLE_DIR / "macrolab_sample_assets.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["asset_code", "asset_name", "asset_class", "date", "close", "source"])
        writer.writeheader()
        writer.writerows(asset_rows)
    print(f"  Generated {len(asset_rows)} asset price rows")

    print("\nDone! Sample data generated in", SAMPLE_DIR)


if __name__ == "__main__":
    main()
