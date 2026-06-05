"""Factor definitions for FactorLab

All factors are computed using only data up to time t (no look-ahead bias).
"""
from dataclasses import dataclass, field
from typing import Literal, Optional


@dataclass
class FactorDefinition:
    """Definition of a factor"""
    name: str
    display_name: str
    category: str
    description: str
    formula: str
    required_fields: list[str]
    default_direction: Literal["positive", "negative", "neutral"]
    window: Optional[int] = None
    min_periods: Optional[int] = None


# Factor Registry
FACTOR_REGISTRY: dict[str, FactorDefinition] = {}


def register_factor(factor: FactorDefinition):
    """Register a factor in the registry"""
    FACTOR_REGISTRY[factor.name] = factor
    return factor


# ============================================================
# Momentum Factors
# ============================================================

register_factor(FactorDefinition(
    name="momentum_20",
    display_name="20日动量",
    category="momentum",
    description="过去20个交易日价格涨跌幅",
    formula="close[t] / close[t-20] - 1",
    required_fields=["close"],
    default_direction="positive",
    window=20,
    min_periods=20,
))

register_factor(FactorDefinition(
    name="momentum_60",
    display_name="60日动量",
    category="momentum",
    description="过去60个交易日价格涨跌幅",
    formula="close[t] / close[t-60] - 1",
    required_fields=["close"],
    default_direction="positive",
    window=60,
    min_periods=60,
))

register_factor(FactorDefinition(
    name="momentum_120",
    display_name="120日动量",
    category="momentum",
    description="过去120个交易日价格涨跌幅",
    formula="close[t] / close[t-120] - 1",
    required_fields=["close"],
    default_direction="positive",
    window=120,
    min_periods=120,
))

# ============================================================
# Reversal Factors
# ============================================================

register_factor(FactorDefinition(
    name="reversal_5",
    display_name="5日反转",
    category="reversal",
    description="过去5个交易日价格涨跌幅的相反数",
    formula="-1 * (close[t] / close[t-5] - 1)",
    required_fields=["close"],
    default_direction="negative",
    window=5,
    min_periods=5,
))

register_factor(FactorDefinition(
    name="reversal_20",
    display_name="20日反转",
    category="reversal",
    description="过去20个交易日价格涨跌幅的相反数",
    formula="-1 * (close[t] / close[t-20] - 1)",
    required_fields=["close"],
    default_direction="negative",
    window=20,
    min_periods=20,
))

# ============================================================
# Volatility Factors
# ============================================================

register_factor(FactorDefinition(
    name="volatility_20",
    display_name="20日波动率",
    category="volatility",
    description="过去20个交易日收益率的标准差（未年化）",
    formula="std(daily_return[t-19:t])",
    required_fields=["close"],
    default_direction="negative",
    window=20,
    min_periods=20,
))

register_factor(FactorDefinition(
    name="volatility_60",
    display_name="60日波动率",
    category="volatility",
    description="过去60个交易日收益率的标准差（未年化）",
    formula="std(daily_return[t-59:t])",
    required_fields=["close"],
    default_direction="negative",
    window=60,
    min_periods=60,
))

# ============================================================
# Liquidity / Turnover Factors
# ============================================================

register_factor(FactorDefinition(
    name="turnover_proxy",
    display_name="换手率代理",
    category="liquidity",
    description="过去20个交易日换手率均值（如有turnover字段则使用turnover，否则使用amount或volume）",
    formula="rolling_mean(turnover, 20) or rolling_mean(amount, 20)",
    required_fields=["close"],  # Will use turnover/amount/volume as available
    default_direction="neutral",
    window=20,
    min_periods=20,
))

register_factor(FactorDefinition(
    name="amihud_illiquidity",
    display_name="Amihud非流动性",
    category="liquidity",
    description="Amihud非流动性指标：过去20个交易日|日收益率|/成交额的均值",
    formula="mean(abs(daily_return) / amount, window=20)",
    required_fields=["close", "amount"],
    default_direction="negative",
    window=20,
    min_periods=20,
))

register_factor(FactorDefinition(
    name="volume_momentum_20",
    display_name="20日成交量动量",
    category="liquidity",
    description="过去20日成交量均值相对于前20日的变化",
    formula="mean(volume[t-19:t]) / mean(volume[t-39:t-20]) - 1",
    required_fields=["volume"],
    default_direction="positive",
    window=40,
    min_periods=40,
))

# ============================================================
# Technical Factors
# ============================================================

register_factor(FactorDefinition(
    name="ma_gap_20",
    display_name="20日均线偏离",
    category="technical",
    description="当前价格相对20日均线的偏离程度",
    formula="close[t] / mean(close[t-19:t]) - 1",
    required_fields=["close"],
    default_direction="neutral",
    window=20,
    min_periods=20,
))

register_factor(FactorDefinition(
    name="ma_gap_60",
    display_name="60日均线偏离",
    category="technical",
    description="当前价格相对60日均线的偏离程度",
    formula="close[t] / mean(close[t-59:t]) - 1",
    required_fields=["close"],
    default_direction="neutral",
    window=60,
    min_periods=60,
))


def get_factor_list() -> list[dict]:
    """Get list of all available factors as dicts"""
    return [
        {
            "name": f.name,
            "display_name": f.display_name,
            "category": f.category,
            "description": f.description,
            "formula": f.formula,
            "required_fields": f.required_fields,
            "default_direction": f.default_direction,
            "window": f.window,
        }
        for f in FACTOR_REGISTRY.values()
    ]


def get_factor_definition(name: str) -> Optional[FactorDefinition]:
    """Get a specific factor definition"""
    return FACTOR_REGISTRY.get(name)
