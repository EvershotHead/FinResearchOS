"""Tests for IC analysis"""
import pytest
import numpy as np
import pandas as pd

from app.services.analytics.factor_ic import ICAnalyzer, ICResult


@pytest.fixture
def ic_analyzer():
    """Create ICAnalyzer instance"""
    return ICAnalyzer(min_cross_section=5)


@pytest.fixture
def positive_correlated_data():
    """Create data where factor is positively correlated with forward returns"""
    np.random.seed(42)
    n_stocks = 20
    n_dates = 50

    factor_data = []
    forward_returns = []

    for date_idx in range(n_dates):
        # Generate factor values
        factor_values = np.random.randn(n_stocks)

        # Generate correlated forward returns (positive correlation)
        noise = np.random.randn(n_stocks) * 0.5
        returns = factor_values * 0.3 + noise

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
def negative_correlated_data():
    """Create data where factor is negatively correlated with forward returns"""
    np.random.seed(42)
    n_stocks = 20
    n_dates = 50

    factor_data = []
    forward_returns = []

    for date_idx in range(n_dates):
        factor_values = np.random.randn(n_stocks)
        noise = np.random.randn(n_stocks) * 0.5
        returns = -factor_values * 0.3 + noise  # Negative correlation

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


class TestICAnalyzer:
    """Test suite for IC analysis"""

    def test_positive_ic(self, ic_analyzer, positive_correlated_data):
        """IC should be positive when factor is positively correlated with returns"""
        factor_df, forward_returns = positive_correlated_data

        result = ic_analyzer.analyze(factor_df, forward_returns, [5])

        assert isinstance(result, ICResult)
        assert len(result.summaries) > 0

        # IC should be positive
        summary = result.summaries[0]
        assert summary.ic_mean > 0, f"Expected positive IC, got {summary.ic_mean}"
        assert summary.rank_ic_mean > 0, f"Expected positive Rank IC, got {summary.rank_ic_mean}"

    def test_negative_ic(self, ic_analyzer, negative_correlated_data):
        """IC should be negative when factor is negatively correlated with returns"""
        factor_df, forward_returns = negative_correlated_data

        result = ic_analyzer.analyze(factor_df, forward_returns, [5])

        assert isinstance(result, ICResult)
        assert len(result.summaries) > 0

        # IC should be negative
        summary = result.summaries[0]
        assert summary.ic_mean < 0, f"Expected negative IC, got {summary.ic_mean}"

    def test_ic_ir_calculation(self, ic_analyzer, positive_correlated_data):
        """ICIR should be IC mean / IC std"""
        factor_df, forward_returns = positive_correlated_data

        result = ic_analyzer.analyze(factor_df, forward_returns, [5])

        summary = result.summaries[0]
        if summary.ic_std > 0:
            expected_ir = summary.ic_mean / summary.ic_std
            assert abs(summary.ic_ir - expected_ir) < 1e-10

    def test_ic_t_stat(self, ic_analyzer, positive_correlated_data):
        """IC t-stat should be IC mean / (IC std / sqrt(n))"""
        factor_df, forward_returns = positive_correlated_data

        result = ic_analyzer.analyze(factor_df, forward_returns, [5])

        summary = result.summaries[0]
        if summary.ic_std > 0:
            expected_t = summary.ic_mean / (summary.ic_std / np.sqrt(summary.n_dates))
            assert abs(summary.ic_t_stat - expected_t) < 1e-10

    def test_ic_positive_ratio(self, ic_analyzer, positive_correlated_data):
        """IC positive ratio should be between 0 and 1"""
        factor_df, forward_returns = positive_correlated_data

        result = ic_analyzer.analyze(factor_df, forward_returns, [5])

        summary = result.summaries[0]
        assert 0 <= summary.ic_positive_ratio <= 1

    def test_multiple_horizons(self, ic_analyzer, positive_correlated_data):
        """Should handle multiple horizons"""
        factor_df, forward_returns = positive_correlated_data

        # Add another horizon
        forward_returns["forward_return_10d"] = forward_returns["forward_return_5d"] * 0.8

        result = ic_analyzer.analyze(factor_df, forward_returns, [5, 10])

        assert len(result.summaries) == 2

    def test_ic_series_generated(self, ic_analyzer, positive_correlated_data):
        """IC series should be generated"""
        factor_df, forward_returns = positive_correlated_data

        result = ic_analyzer.analyze(factor_df, forward_returns, [5])

        assert not result.ic_series.empty
        assert "ic" in result.ic_series.columns
        assert "rank_ic" in result.ic_series.columns

    def test_min_cross_section(self):
        """Should skip dates with insufficient observations"""
        analyzer = ICAnalyzer(min_cross_section=10)

        # Create data with only 5 stocks per date (less than min_cross_section)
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

        result = analyzer.analyze(
            pd.DataFrame(factor_data),
            pd.DataFrame(forward_returns),
            [5],
        )

        # Should have warnings about skipped dates
        assert len(result.warnings) > 0 or len(result.summaries) == 0

    def test_empty_data(self, ic_analyzer):
        """Should handle empty data gracefully"""
        empty_factor = pd.DataFrame(columns=["symbol", "date", "factor_name", "factor_value"])
        empty_returns = pd.DataFrame(columns=["symbol", "date", "forward_return_5d"])

        result = ic_analyzer.analyze(empty_factor, empty_returns, [5])

        assert isinstance(result, ICResult)
        assert len(result.summaries) == 0
