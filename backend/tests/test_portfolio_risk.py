"""Tests for portfolio risk services."""
import pytest
import pandas as pd
import numpy as np
from app.services.analytics.portfolio_risk import PortfolioRiskService


@pytest.fixture
def risk_service():
    return PortfolioRiskService()


@pytest.fixture
def sample_returns():
    np.random.seed(42)
    dates = pd.date_range("2020-01-01", periods=60, freq="ME")
    returns = pd.Series(np.random.normal(0.005, 0.03, 60), index=dates)
    return returns


@pytest.fixture
def sample_nav(sample_returns):
    return (1 + sample_returns).cumprod()


@pytest.fixture
def sample_drawdown_stats():
    return {
        "max_drawdown": -0.15,
        "drawdown_start_date": "2020-03-31",
        "drawdown_end_date": "2020-06-30",
        "recovery_date": "2020-09-30",
    }


class TestRiskMetrics:
    def test_basic_metrics(self, risk_service, sample_returns, sample_nav, sample_drawdown_stats):
        metrics = risk_service.calculate_risk_metrics(
            sample_returns, sample_nav, sample_drawdown_stats
        )
        assert "total_return" in metrics
        assert "annual_return" in metrics
        assert "annual_volatility" in metrics
        assert "sharpe_ratio" in metrics

    def test_var_cvar(self, risk_service, sample_returns, sample_nav, sample_drawdown_stats):
        metrics = risk_service.calculate_risk_metrics(
            sample_returns, sample_nav, sample_drawdown_stats, confidence_levels=[0.95, 0.99]
        )
        assert "var_95" in metrics
        assert "var_99" in metrics
        assert "cvar_95" in metrics
        assert "cvar_99" in metrics

    def test_sortino_calmar(self, risk_service, sample_returns, sample_nav, sample_drawdown_stats):
        metrics = risk_service.calculate_risk_metrics(
            sample_returns, sample_nav, sample_drawdown_stats
        )
        assert "sortino_ratio" in metrics
        assert "calmar_ratio" in metrics

    def test_win_rate(self, risk_service, sample_returns, sample_nav, sample_drawdown_stats):
        metrics = risk_service.calculate_risk_metrics(
            sample_returns, sample_nav, sample_drawdown_stats
        )
        assert 0 <= metrics["win_rate"] <= 1

    def test_skewness_kurtosis(self, risk_service, sample_returns, sample_nav, sample_drawdown_stats):
        metrics = risk_service.calculate_risk_metrics(
            sample_returns, sample_nav, sample_drawdown_stats
        )
        assert "skewness" in metrics
        assert "kurtosis" in metrics

    def test_empty_returns(self, risk_service):
        empty = pd.Series(dtype=float)
        nav = pd.Series(dtype=float)
        metrics = risk_service.calculate_risk_metrics(empty, nav, {})
        assert metrics["total_return"] is None


class TestRollingMetrics:
    def test_rolling_metrics(self, risk_service, sample_returns):
        rolling = risk_service.calculate_rolling_metrics(sample_returns, window=12)
        assert len(rolling) > 0
        assert "rolling_return" in rolling.columns
        assert "rolling_volatility" in rolling.columns
        assert "rolling_sharpe" in rolling.columns


class TestCorrelation:
    def test_correlation_matrix(self, risk_service):
        returns = pd.DataFrame({
            "A": [0.01, 0.02, -0.01, 0.015],
            "B": [0.005, 0.01, -0.005, 0.01],
        })
        corr = risk_service.calculate_correlation_matrix(returns)
        assert corr.shape == (2, 2)
        assert abs(corr.loc["A", "A"] - 1.0) < 0.001

    def test_covariance_matrix(self, risk_service):
        returns = pd.DataFrame({
            "A": [0.01, 0.02, -0.01, 0.015],
            "B": [0.005, 0.01, -0.005, 0.01],
        })
        cov = risk_service.calculate_covariance_matrix(returns, periods_per_year=12)
        assert cov.shape == (2, 2)
