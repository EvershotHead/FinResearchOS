"""Tests for BacktestLab strategies."""
import numpy as np
import pandas as pd
import pytest
from app.services.analytics.backtest_strategies import (
    BuyAndHoldStrategy,
    MovingAverageTimingStrategy,
    MomentumRotationStrategy,
    FactorLongOnlyStrategy,
    MacroRotationStrategy,
    StrategyFactory,
)


class TestBuyAndHoldStrategy:
    """Test buy and hold strategy."""

    def setup_method(self):
        self.strategy = BuyAndHoldStrategy()
        self.prices = pd.DataFrame({
            "symbol": ["A", "B", "C"] * 5,
            "date": pd.to_datetime(["2023-01-31"] * 3 + ["2023-02-28"] * 3 + ["2023-03-31"] * 3 + ["2023-04-30"] * 3 + ["2023-05-31"] * 3),
            "close": [100, 50, 200, 101, 51, 198, 102, 52, 202, 103, 53, 204, 104, 54, 206],
        })

    def test_generate_signals(self):
        """Test signal generation."""
        signals = self.strategy.generate_signals(self.prices, {})
        assert not signals.empty
        assert all(signals["signal"] == 1)

    def test_generate_target_weights(self):
        """Test target weight generation."""
        signals = self.strategy.generate_signals(self.prices, {})
        date = pd.Timestamp("2023-01-31")
        weights = self.strategy.generate_target_weights(signals, date, ["A", "B", "C"], {})
        assert len(weights) == 3
        assert abs(weights.sum() - 1.0) < 0.01


class TestMovingAverageTimingStrategy:
    """Test moving average timing strategy."""

    def setup_method(self):
        self.strategy = MovingAverageTimingStrategy()
        # Create price data where A is above MA and B is below
        dates = pd.to_datetime([f"2023-{m:02d}-28" for m in range(1, 13)])
        self.prices = pd.DataFrame({
            "symbol": ["A"] * 12 + ["B"] * 12 + ["CASH"] * 12,
            "date": list(dates) * 3,
            "close": [100 + i for i in range(12)] + [100 - i for i in range(12)] + [1.0] * 12,
        })

    def test_generate_signals(self):
        """Test signal generation."""
        signals = self.strategy.generate_signals(self.prices, {"ma_window": 3})
        assert not signals.empty
        # A should have signal=1 (above MA), B should have signal=0 (below MA)
        a_signals = signals[signals["symbol"] == "A"]
        b_signals = signals[signals["symbol"] == "B"]
        # After MA period, A should be bullish
        a_active = a_signals[a_signals["signal"] == 1]
        assert len(a_active) > 0


class TestMomentumRotationStrategy:
    """Test momentum rotation strategy."""

    def setup_method(self):
        self.strategy = MomentumRotationStrategy()
        # Create 15 months of data
        dates = pd.to_datetime([f"2023-{m:02d}-28" for m in range(1, 13)] + [f"2024-{m:02d}-28" for m in range(1, 4)])
        self.prices = pd.DataFrame({
            "symbol": ["A"] * 15 + ["B"] * 15 + ["CASH"] * 15,
            "date": list(dates) * 3,
            "close": [100 * (1.02 ** i) for i in range(15)] + [100 * (0.98 ** i) for i in range(15)] + [1.0] * 15,
        })

    def test_generate_signals(self):
        """Test signal generation."""
        signals = self.strategy.generate_signals(self.prices, {"lookback": 3, "top_n": 1, "safe_asset": "CASH"})
        assert not signals.empty
        # A has higher momentum, should be selected
        last_date = signals["date"].max()
        last_signals = signals[signals["date"] == last_date]
        a_signal = last_signals[last_signals["symbol"] == "A"]["signal"].iloc[0]
        assert a_signal == 1


class TestFactorLongOnlyStrategy:
    """Test factor long only strategy."""

    def setup_method(self):
        self.strategy = FactorLongOnlyStrategy()
        dates = pd.to_datetime([f"2023-{m:02d}-28" for m in range(1, 13)] + [f"2024-{m:02d}-28" for m in range(1, 4)])
        self.prices = pd.DataFrame({
            "symbol": ["A"] * 15 + ["B"] * 15,
            "date": list(dates) * 2,
            "close": [100 * (1.03 ** i) for i in range(15)] + [100 * (1.01 ** i) for i in range(15)],
        })

    def test_generate_signals(self):
        """Test signal generation."""
        signals = self.strategy.generate_signals(self.prices, {"lookback": 3, "top_quantile": 0.5})
        assert not signals.empty


class TestMacroRotationStrategy:
    """Test macro rotation strategy."""

    def setup_method(self):
        self.strategy = MacroRotationStrategy()
        self.prices = pd.DataFrame({
            "symbol": ["CSI300", "CGB10Y", "CASH"],
            "date": pd.to_datetime(["2023-01-31"] * 3),
            "close": [4000, 100, 1.0],
        })

    def test_generate_signals(self):
        """Test signal generation."""
        signals = self.strategy.generate_signals(self.prices, {})
        assert not signals.empty
        assert all(signals["signal"] == 1)


class TestStrategyFactory:
    """Test strategy factory."""

    def test_create_known_strategy(self):
        """Test creating a known strategy."""
        strategy = StrategyFactory.create("buy_and_hold")
        assert isinstance(strategy, BuyAndHoldStrategy)

    def test_create_unknown_strategy(self):
        """Test creating an unknown strategy raises error."""
        with pytest.raises(ValueError):
            StrategyFactory.create("unknown_strategy")

    def test_list_strategies(self):
        """Test listing strategies."""
        strategies = StrategyFactory.list_strategies()
        assert "buy_and_hold" in strategies
        assert "momentum_rotation" in strategies
