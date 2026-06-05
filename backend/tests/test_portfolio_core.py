"""Tests for portfolio core services."""
import pytest
import pandas as pd
import numpy as np
from app.services.analytics.portfolio_core import PortfolioCoreService


@pytest.fixture
def core_service():
    return PortfolioCoreService()


@pytest.fixture
def sample_holdings():
    return pd.DataFrame({
        "symbol": ["A", "B", "C"],
        "weight": [0.5, 0.3, 0.2],
        "asset_name": ["Asset A", "Asset B", "Asset C"],
        "asset_class": ["equity", "bond", "cash"],
    })


@pytest.fixture
def sample_prices():
    dates = pd.date_range("2020-01-01", periods=13, freq="ME")
    records = []
    for sym, start in [("A", 100), ("B", 50), ("C", 10)]:
        price = start
        for d in dates:
            price *= (1 + np.random.normal(0.005, 0.02))
            records.append({"symbol": sym, "date": d, "close": price})
    return pd.DataFrame(records)


class TestWeightValidation:
    def test_valid_weights(self, core_service, sample_holdings):
        df, result = core_service.validate_weights(sample_holdings)
        assert result["passed"]
        assert abs(result["weight_sum_after"] - 1.0) < 0.01

    def test_normalize_weights(self, core_service):
        holdings = pd.DataFrame({"symbol": ["A", "B"], "weight": [0.6, 0.6]})
        df, result = core_service.validate_weights(holdings, normalize_weights=True)
        assert result["normalized"]
        assert abs(df["weight"].sum() - 1.0) < 0.01

    def test_reject_negative_weights(self, core_service):
        holdings = pd.DataFrame({"symbol": ["A", "B"], "weight": [0.5, -0.2]})
        df, result = core_service.validate_weights(holdings, allow_short=False)
        assert not result["passed"]

    def test_allow_negative_weights(self, core_service):
        holdings = pd.DataFrame({"symbol": ["A", "B"], "weight": [1.2, -0.2]})
        df, result = core_service.validate_weights(holdings, allow_short=True, normalize_weights=True)
        assert result["passed"]

    def test_duplicate_symbols(self, core_service):
        holdings = pd.DataFrame({"symbol": ["A", "A", "B"], "weight": [0.3, 0.3, 0.4]})
        df, result = core_service.validate_weights(holdings)
        assert len(df) == 2
        assert any("Duplicate" in w for w in result["warnings"])


class TestAssetReturns:
    def test_simple_returns(self, core_service, sample_prices):
        returns = core_service.calculate_asset_returns(sample_prices, "simple")
        assert "return" in returns.columns
        assert len(returns) > 0

    def test_log_returns(self, core_service, sample_prices):
        returns = core_service.calculate_asset_returns(sample_prices, "log")
        assert "return" in returns.columns


class TestPortfolioReturns:
    def test_portfolio_returns(self, core_service, sample_prices):
        returns = core_service.calculate_asset_returns(sample_prices)
        aligned = core_service.align_returns(returns)
        weights = pd.Series({"A": 0.5, "B": 0.3, "C": 0.2})
        port_ret = core_service.calculate_portfolio_returns(aligned, weights)
        assert len(port_ret) > 0
        assert isinstance(port_ret, pd.Series)

    def test_nav(self, core_service):
        returns = pd.Series([0.01, 0.02, -0.01, 0.015])
        nav = core_service.calculate_nav(returns)
        assert nav.iloc[0] > 0
        assert len(nav) == 4

    def test_drawdown(self, core_service):
        nav = pd.Series([1.0, 1.05, 1.02, 1.08, 1.03], index=pd.date_range("2020-01-01", periods=5))
        dd_df, dd_stats = core_service.calculate_drawdown(nav)
        assert "drawdown" in dd_df.columns
        assert dd_stats["max_drawdown"] <= 0


class TestValidateWeights:
    def test_weight_sum_not_one(self, core_service):
        holdings = pd.DataFrame({"symbol": ["A", "B"], "weight": [0.4, 0.4]})
        df, result = core_service.validate_weights(holdings, normalize_weights=True)
        assert result["normalized"]
        assert abs(df["weight"].sum() - 1.0) < 0.001
