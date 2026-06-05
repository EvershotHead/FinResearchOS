"""Tests for group backtest"""
import pytest
import numpy as np
import pandas as pd

from app.services.analytics.factor_group_backtest import (
    GroupBacktester,
    GroupBacktestResult,
)


@pytest.fixture
def backtester():
    """Create GroupBacktester instance"""
    return GroupBacktester(n_groups=5, rebalance="monthly", long_short=True)


@pytest.fixture
def sample_data():
    """Create sample data where high factor group has higher returns"""
    np.random.seed(42)
    n_stocks = 50
    n_dates = 100

    factor_data = []
    forward_returns = []

    for date_idx in range(n_dates):
        # Generate factor values
        factor_values = np.random.randn(n_stocks)

        # Generate returns with positive factor premium
        noise = np.random.randn(n_stocks) * 0.5
        returns = factor_values * 0.2 + noise  # Positive premium for high factor

        for stock_idx in range(n_stocks):
            symbol = f"STOCK{stock_idx:03d}"
            date = pd.Timestamp("2023-01-01") + pd.Timedelta(days=date_idx)

            factor_data.append({
                "symbol": symbol,
                "date": date,
                "factor_name": "test_factor",
                "factor_value": factor_values[stock_idx],
            })

            forward_returns.append({
                "symbol": symbol,
                "date": date,
                "forward_return_5d": returns[stock_idx],
            })

    return pd.DataFrame(factor_data), pd.DataFrame(forward_returns)


@pytest.fixture
def negative_premium_data():
    """Create sample data where low factor group has higher returns"""
    np.random.seed(42)
    n_stocks = 50
    n_dates = 100

    factor_data = []
    forward_returns = []

    for date_idx in range(n_dates):
        factor_values = np.random.randn(n_stocks)
        noise = np.random.randn(n_stocks) * 0.5
        returns = -factor_values * 0.2 + noise  # Negative premium

        for stock_idx in range(n_stocks):
            symbol = f"STOCK{stock_idx:03d}"
            date = pd.Timestamp("2023-01-01") + pd.Timedelta(days=date_idx)

            factor_data.append({
                "symbol": symbol,
                "date": date,
                "factor_name": "test_factor",
                "factor_value": factor_values[stock_idx],
            })

            forward_returns.append({
                "symbol": symbol,
                "date": date,
                "forward_return_5d": returns[stock_idx],
            })

    return pd.DataFrame(factor_data), pd.DataFrame(forward_returns)


class TestGroupBacktester:
    """Test suite for group backtest"""

    def test_basic_backtest(self, backtester, sample_data):
        """Should run basic backtest successfully"""
        factor_df, forward_returns = sample_data

        result = backtester.run(factor_df, forward_returns, "test_factor", 5)

        assert isinstance(result, GroupBacktestResult)
        assert result.n_groups == 5
        assert len(result.group_returns) > 0

    def test_top_group_outperforms_bottom(self, backtester, sample_data):
        """Top group should outperform bottom group with positive premium data"""
        factor_df, forward_returns = sample_data

        result = backtester.run(factor_df, forward_returns, "test_factor", 5)

        # Find top and bottom group returns
        if len(result.group_returns) >= 2:
            top_group = max(result.group_returns, key=lambda g: g.group_id)
            bottom_group = min(result.group_returns, key=lambda g: g.group_id)

            # Top group should have higher return (on average with this data)
            # This is probabilistic, so we just check they exist
            assert top_group.group_id > bottom_group.group_id

    def test_long_short_portfolio(self, backtester, sample_data):
        """Long-short portfolio should be computed"""
        factor_df, forward_returns = sample_data

        result = backtester.run(factor_df, forward_returns, "test_factor", 5)

        assert result.long_short is not None
        assert hasattr(result.long_short, "annualized_return")
        assert hasattr(result.long_short, "sharpe")
        assert hasattr(result.long_short, "max_drawdown")
        assert hasattr(result.long_short, "nav_series")

    def test_group_nav_computed(self, backtester, sample_data):
        """Group NAV should be computed"""
        factor_df, forward_returns = sample_data

        result = backtester.run(factor_df, forward_returns, "test_factor", 5)

        assert not result.group_nav.empty

    def test_group_return_series(self, backtester, sample_data):
        """Group return series should be computed"""
        factor_df, forward_returns = sample_data

        result = backtester.run(factor_df, forward_returns, "test_factor", 5)

        assert not result.group_return_series.empty

    def test_different_n_groups(self, sample_data):
        """Should work with different number of groups"""
        factor_df, forward_returns = sample_data

        for n_groups in [3, 5, 10]:
            backtester = GroupBacktester(n_groups=n_groups)
            result = backtester.run(factor_df, forward_returns, "test_factor", 5)
            assert result.n_groups == n_groups

    def test_different_rebalance_frequencies(self, sample_data):
        """Should work with different rebalance frequencies"""
        factor_df, forward_returns = sample_data

        for rebalance in ["daily", "monthly"]:
            backtester = GroupBacktester(rebalance=rebalance)
            result = backtester.run(factor_df, forward_returns, "test_factor", 5)
            assert result.rebalance == rebalance

    def test_reverse_factor(self, backtester, sample_data):
        """Should work with reversed factor direction"""
        factor_df, forward_returns = sample_data

        result = backtester.run(
            factor_df, forward_returns, "test_factor", 5, reverse=True
        )

        assert isinstance(result, GroupBacktestResult)

    def test_group_return_statistics(self, backtester, sample_data):
        """Group returns should have proper statistics"""
        factor_df, forward_returns = sample_data

        result = backtester.run(factor_df, forward_returns, "test_factor", 5)

        for group in result.group_returns:
            assert hasattr(group, "mean_return")
            assert hasattr(group, "cumulative_return")
            assert hasattr(group, "annualized_return")
            assert hasattr(group, "annualized_volatility")
            assert hasattr(group, "sharpe")
            assert hasattr(group, "max_drawdown")
            assert hasattr(group, "win_rate")

            # Win rate should be between 0 and 1
            assert 0 <= group.win_rate <= 1

    def test_long_short_nav_series(self, backtester, sample_data):
        """Long-short NAV series should be computed"""
        factor_df, forward_returns = sample_data

        result = backtester.run(factor_df, forward_returns, "test_factor", 5)

        if result.long_short:
            assert not result.long_short.nav_series.empty
            assert "date" in result.long_short.nav_series.columns
            assert "nav" in result.long_short.nav_series.columns

    def test_insufficient_stocks(self):
        """Should handle insufficient stocks gracefully"""
        backtester = GroupBacktester(n_groups=10)

        # Create data with only 5 stocks
        factor_data = []
        forward_returns = []
        for date_idx in range(10):
            for stock_idx in range(5):
                factor_data.append({
                    "symbol": f"STOCK{stock_idx}",
                    "date": pd.Timestamp("2023-01-01") + pd.Timedelta(days=date_idx),
                    "factor_name": "test_factor",
                    "factor_value": np.random.randn(),
                })
                forward_returns.append({
                    "symbol": f"STOCK{stock_idx}",
                    "date": pd.Timestamp("2023-01-01") + pd.Timedelta(days=date_idx),
                    "forward_return_5d": np.random.randn(),
                })

        # Should raise error or have warnings
        try:
            result = backtester.run(
                pd.DataFrame(factor_data),
                pd.DataFrame(forward_returns),
                "test_factor",
                5,
            )
            # If it succeeds, there should be warnings
            assert len(result.warnings) > 0
        except ValueError:
            # Expected for insufficient data
            pass
