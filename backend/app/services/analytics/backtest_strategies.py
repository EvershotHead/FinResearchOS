"""Backtest strategy implementations."""
import numpy as np
import pandas as pd
from typing import Optional


class BaseStrategy:
    """Base class for backtest strategies."""

    name: str = "base"

    def generate_signals(self, prices: pd.DataFrame, params: dict) -> pd.DataFrame:
        """Generate trading signals from price data."""
        raise NotImplementedError

    def generate_target_weights(
        self,
        signals: pd.DataFrame,
        date: pd.Timestamp,
        available_symbols: list,
        constraints: dict,
    ) -> pd.Series:
        """Generate target weights for a given date."""
        raise NotImplementedError


class BuyAndHoldStrategy(BaseStrategy):
    """Buy and hold strategy with optional periodic rebalance."""

    name = "buy_and_hold"

    def generate_signals(self, prices: pd.DataFrame, params: dict) -> pd.DataFrame:
        """Buy and hold always signals 1 for all assets."""
        symbols = prices["symbol"].unique()
        dates = sorted(prices["date"].unique())
        weights = params.get("weights", {})

        rows = []
        for dt in dates:
            for sym in symbols:
                w = weights.get(sym, 1.0 / len(symbols)) if weights else 1.0 / len(symbols)
                rows.append({
                    "date": dt,
                    "symbol": sym,
                    "signal": 1,
                    "score": 1.0,
                    "target_weight": w,
                    "source": "generated",
                })
        return pd.DataFrame(rows)

    def generate_target_weights(
        self,
        signals: pd.DataFrame,
        date: pd.Timestamp,
        available_symbols: list,
        constraints: dict,
    ) -> pd.Series:
        """Return equal or configured weights."""
        date_signals = signals[signals["date"] == date]
        if date_signals.empty:
            return pd.Series(dtype=float)

        weights = {}
        for _, row in date_signals.iterrows():
            if row["symbol"] in available_symbols:
                weights[row["symbol"]] = float(row.get("target_weight", 1.0 / len(available_symbols)))

        if not weights:
            return pd.Series(dtype=float)

        s = pd.Series(weights)
        return s / s.sum()


class MovingAverageTimingStrategy(BaseStrategy):
    """Moving average timing strategy."""

    name = "moving_average_timing"

    def generate_signals(self, prices: pd.DataFrame, params: dict) -> pd.DataFrame:
        """Generate signals: 1 if close > MA, else 0."""
        ma_window = params.get("ma_window", 10)
        safe_asset = params.get("safe_asset", "CASH")

        pivot = prices.pivot_table(index="date", columns="symbol", values="close")
        pivot.index = pd.to_datetime(pivot.index)

        # Calculate MA (only use past data)
        ma = pivot.rolling(window=ma_window, min_periods=ma_window).mean()

        rows = []
        for dt in pivot.index:
            for sym in pivot.columns:
                if sym == safe_asset:
                    continue
                close_val = pivot.loc[dt, sym]
                ma_val = ma.loc[dt, sym]
                if pd.isna(ma_val):
                    signal = 0
                else:
                    signal = 1 if close_val > ma_val else 0
                rows.append({
                    "date": dt,
                    "symbol": sym,
                    "signal": signal,
                    "score": float(close_val / ma_val - 1) if not pd.isna(ma_val) and ma_val > 0 else 0.0,
                    "target_weight": 0.0,
                    "source": "generated",
                })

        return pd.DataFrame(rows)

    def generate_target_weights(
        self,
        signals: pd.DataFrame,
        date: pd.Timestamp,
        available_symbols: list,
        constraints: dict,
    ) -> pd.Series:
        """Allocate to assets above MA, rest to safe asset."""
        safe_asset = constraints.get("cash_asset", "CASH")
        date_signals = signals[signals["date"] == date]

        if date_signals.empty:
            return pd.Series(dtype=float)

        active = date_signals[date_signals["signal"] == 1]["symbol"].tolist()
        active = [s for s in active if s in available_symbols and s != safe_asset]

        weights = {}
        if active:
            w = 1.0 / len(active)
            for sym in active:
                weights[sym] = w
        else:
            # All to safe asset
            if safe_asset in available_symbols:
                weights[safe_asset] = 1.0

        return pd.Series(weights)


class MomentumRotationStrategy(BaseStrategy):
    """Momentum rotation strategy."""

    name = "momentum_rotation"

    def generate_signals(self, prices: pd.DataFrame, params: dict) -> pd.DataFrame:
        """Generate momentum-based rotation signals."""
        lookback = params.get("lookback", 12)
        top_n = params.get("top_n", 2)
        safe_asset = params.get("safe_asset", "CASH")
        require_positive = params.get("require_positive_momentum", True)

        pivot = prices.pivot_table(index="date", columns="symbol", values="close")
        pivot.index = pd.to_datetime(pivot.index)

        rows = []
        for i in range(lookback, len(pivot)):
            dt = pivot.index[i]
            momentum = pivot.iloc[i] / pivot.iloc[i - lookback] - 1

            # Remove safe asset from ranking
            candidates = momentum.drop(safe_asset, errors="ignore")

            # Filter positive momentum if required
            if require_positive:
                candidates = candidates[candidates > 0]

            # Select top_n
            if len(candidates) >= top_n:
                selected = candidates.nlargest(top_n).index.tolist()
            elif len(candidates) > 0:
                selected = candidates.index.tolist()
            else:
                selected = []

            for sym in momentum.index:
                if sym == safe_asset:
                    continue
                score = float(momentum[sym])
                signal = 1 if sym in selected else 0
                weight = 1.0 / max(1, len(selected)) if sym in selected else 0.0
                rows.append({
                    "date": dt,
                    "symbol": sym,
                    "signal": signal,
                    "score": round(score, 6),
                    "target_weight": round(weight, 4),
                    "source": "generated",
                })

        return pd.DataFrame(rows)

    def generate_target_weights(
        self,
        signals: pd.DataFrame,
        date: pd.Timestamp,
        available_symbols: list,
        constraints: dict,
    ) -> pd.Series:
        """Allocate to top momentum assets."""
        safe_asset = constraints.get("cash_asset", "CASH")
        date_signals = signals[signals["date"] == date]

        if date_signals.empty:
            return pd.Series(dtype=float)

        selected = date_signals[date_signals["signal"] == 1]
        weights = {}

        for _, row in selected.iterrows():
            sym = row["symbol"]
            if sym in available_symbols:
                weights[sym] = float(row.get("target_weight", 0.0))

        if not weights:
            if safe_asset in available_symbols:
                weights[safe_asset] = 1.0

        s = pd.Series(weights)
        if s.sum() > 0:
            return s / s.sum()
        return s


class FactorLongOnlyStrategy(BaseStrategy):
    """Factor-based long only strategy."""

    name = "factor_long_only"

    def generate_signals(self, prices: pd.DataFrame, params: dict) -> pd.DataFrame:
        """Use factor signals to select top quantile assets."""
        # This strategy expects pre-computed factor signals
        # If no factor signals provided, use momentum as default factor
        lookback = params.get("lookback", 12)
        top_quantile = params.get("top_quantile", 0.2)
        max_positions = params.get("max_positions", 10)

        pivot = prices.pivot_table(index="date", columns="symbol", values="close")
        pivot.index = pd.to_datetime(pivot.index)

        rows = []
        for i in range(lookback, len(pivot)):
            dt = pivot.index[i]
            factor_values = pivot.iloc[i] / pivot.iloc[i - lookback] - 1

            ranked = factor_values.rank(ascending=False, pct=True)
            n_select = max(1, int(len(factor_values) * top_quantile))
            n_select = min(n_select, max_positions)

            selected = ranked[ranked <= top_quantile].index.tolist()[:n_select]

            for sym in factor_values.index:
                fv = float(factor_values[sym])
                signal = 1 if sym in selected else 0
                weight = 1.0 / max(1, len(selected)) if sym in selected else 0.0
                rows.append({
                    "date": dt,
                    "symbol": sym,
                    "signal": signal,
                    "score": round(fv, 6),
                    "target_weight": round(weight, 4),
                    "source": "generated",
                })

        return pd.DataFrame(rows)

    def generate_target_weights(
        self,
        signals: pd.DataFrame,
        date: pd.Timestamp,
        available_symbols: list,
        constraints: dict,
    ) -> pd.Series:
        """Allocate to top factor-ranked assets."""
        date_signals = signals[signals["date"] == date]
        if date_signals.empty:
            return pd.Series(dtype=float)

        selected = date_signals[date_signals["signal"] == 1]
        weights = {}

        for _, row in selected.iterrows():
            sym = row["symbol"]
            if sym in available_symbols:
                weights[sym] = float(row.get("target_weight", 0.0))

        s = pd.Series(weights)
        if s.sum() > 0:
            return s / s.sum()
        return s


class MacroRotationStrategy(BaseStrategy):
    """Macro-based asset rotation strategy."""

    name = "macro_rotation"

    # Asset class to symbol mapping
    ASSET_CLASS_MAP = {
        "equity": "CSI300",
        "bond": "CGB10Y",
        "commodity": "COMMODITY",
        "gold": "GOLD",
        "cash": "CASH",
    }

    def generate_signals(self, prices: pd.DataFrame, params: dict) -> pd.DataFrame:
        """Generate signals from macro regime data.

        For this strategy, signals are pre-computed from macro data.
        If no macro signals provided, generate neutral signals.
        """
        symbols = prices["symbol"].unique()
        dates = sorted(prices["date"].unique())

        # Default neutral weights
        base_weights = params.get("base_weights", {
            "CSI300": 0.35, "CGB10Y": 0.30, "COMMODITY": 0.15,
            "GOLD": 0.10, "CASH": 0.10,
        })

        rows = []
        for dt in dates:
            for sym in symbols:
                w = base_weights.get(sym, 0.0)
                rows.append({
                    "date": dt,
                    "symbol": sym,
                    "signal": 1 if w > 0 else 0,
                    "score": w,
                    "target_weight": w,
                    "source": "generated",
                })

        return pd.DataFrame(rows)

    def generate_target_weights(
        self,
        signals: pd.DataFrame,
        date: pd.Timestamp,
        available_symbols: list,
        constraints: dict,
    ) -> pd.Series:
        """Use macro signal weights."""
        date_signals = signals[signals["date"] == date]
        if date_signals.empty:
            return pd.Series(dtype=float)

        weights = {}
        for _, row in date_signals.iterrows():
            sym = row["symbol"]
            if sym in available_symbols:
                weights[sym] = float(row.get("target_weight", 0.0))

        s = pd.Series(weights)
        if s.sum() > 0:
            return s / s.sum()
        return s


class StrategyFactory:
    """Factory for creating strategy instances."""

    _strategies = {
        "buy_and_hold": BuyAndHoldStrategy,
        "moving_average_timing": MovingAverageTimingStrategy,
        "momentum_rotation": MomentumRotationStrategy,
        "factor_long_only": FactorLongOnlyStrategy,
        "macro_rotation": MacroRotationStrategy,
    }

    @classmethod
    def create(cls, strategy_type: str) -> BaseStrategy:
        """Create a strategy instance by type."""
        strategy_cls = cls._strategies.get(strategy_type)
        if strategy_cls is None:
            raise ValueError(f"Unknown strategy type: {strategy_type}")
        return strategy_cls()

    @classmethod
    def list_strategies(cls) -> list:
        """List all available strategies."""
        return list(cls._strategies.keys())
