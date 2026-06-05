"""Tests for BacktestLab metrics service."""
import numpy as np
import pandas as pd
import pytest
from app.services.analytics.backtest_metrics import BacktestMetricsService


class TestBacktestMetricsService:
    """Test backtest metrics calculations."""

    def setup_method(self):
        self.service = BacktestMetricsService()
        # Create sample returns and nav with datetime index
        np.random.seed(42)
        dates = pd.date_range("2020-01-31", periods=60, freq="ME")
        returns = pd.Series(np.random.normal(0.01, 0.03, 60), index=dates)
        nav = (1 + returns).cumprod() * 1000000
        self.returns = returns
        self.nav = nav

    def test_calculate_absolute_metrics(self):
        """Test absolute metrics calculation."""
        metrics = self.service.calculate_absolute_metrics(
            self.returns, self.nav, risk_free_rate=0.02, periods_per_year=12
        )
        assert "total_return" in metrics
        assert "annual_return" in metrics
        assert "annual_volatility" in metrics
        assert "sharpe_ratio" in metrics
        assert "max_drawdown" in metrics
        assert metrics["max_drawdown"] <= 0

    def test_calculate_relative_metrics(self):
        """Test relative metrics calculation."""
        benchmark_returns = pd.Series(np.random.normal(0.005, 0.02, 60), index=self.returns.index)
        metrics = self.service.calculate_relative_metrics(
            self.returns, benchmark_returns, risk_free_rate=0.02, periods_per_year=12
        )
        assert "tracking_error" in metrics
        assert "information_ratio" in metrics
        assert "alpha" in metrics
        assert "beta" in metrics

    def test_calculate_annual_returns(self):
        """Test annual returns calculation."""
        dates = pd.to_datetime([f"2023-{m:02d}-28" for m in range(1, 13)])
        returns = pd.Series(np.random.normal(0.01, 0.03, 12), index=dates)
        annual = self.service.calculate_annual_returns(returns)
        assert len(annual) > 0
        assert "year" in annual[0]
        assert "strategy_return" in annual[0]

    def test_calculate_monthly_returns(self):
        """Test monthly returns calculation."""
        dates = pd.to_datetime([f"2023-{m:02d}-28" for m in range(1, 13)])
        returns = pd.Series(np.random.normal(0.01, 0.03, 12), index=dates)
        monthly = self.service.calculate_monthly_returns(returns)
        assert len(monthly) == 12
        assert "year" in monthly[0]
        assert "month" in monthly[0]

    def test_calculate_drawdown_series(self):
        """Test drawdown series calculation."""
        dd = self.service.calculate_drawdown_series(self.nav)
        assert len(dd) > 0
        assert "date" in dd[0]
        assert "drawdown" in dd[0]
        # All drawdowns should be <= 0
        assert all(d["drawdown"] <= 0 for d in dd)

    def test_calculate_turnover_stats(self):
        """Test turnover statistics."""
        turnover_series = [
            {"date": "2023-01-31", "turnover": 0.1},
            {"date": "2023-02-28", "turnover": 0.05},
            {"date": "2023-03-31", "turnover": 0.0},
        ]
        stats = self.service.calculate_turnover_stats(turnover_series)
        assert "total_turnover" in stats
        assert "annualized_turnover" in stats
        assert stats["n_rebalances"] == 2
