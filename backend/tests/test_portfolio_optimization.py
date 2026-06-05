"""Tests for portfolio optimization services."""
import pytest
import pandas as pd
import numpy as np
from app.services.analytics.portfolio_optimization import PortfolioOptimizationService


@pytest.fixture
def opt_service():
    return PortfolioOptimizationService()


@pytest.fixture
def sample_data():
    np.random.seed(42)
    returns = pd.DataFrame({
        "A": np.random.normal(0.01, 0.05, 60),
        "B": np.random.normal(0.005, 0.03, 60),
        "C": np.random.normal(0.003, 0.02, 60),
    })
    expected_returns = returns.mean() * 12
    cov_matrix = returns.cov() * 12
    return expected_returns, cov_matrix


class TestEqualWeight:
    def test_equal_weight(self, opt_service):
        result = opt_service.equal_weight(3)
        assert result["optimization_status"] == "success"
        weights = list(result["weights"].values())
        assert abs(sum(weights) - 1.0) < 0.001
        assert all(abs(w - 1/3) < 0.001 for w in weights)


class TestMinimumVariance:
    def test_minimum_variance(self, opt_service, sample_data):
        expected_returns, cov_matrix = sample_data
        result = opt_service.minimum_variance(expected_returns, cov_matrix, bounds=(0.0, 1.0))
        weights = list(result["weights"].values())
        assert abs(sum(weights) - 1.0) < 0.01
        assert result["optimization_status"] in ["success", "fallback_inverse_volatility"]


class TestMaximumSharpe:
    def test_maximum_sharpe(self, opt_service, sample_data):
        expected_returns, cov_matrix = sample_data
        result = opt_service.maximum_sharpe(expected_returns, cov_matrix, risk_free_rate=0.02)
        weights = list(result["weights"].values())
        assert abs(sum(weights) - 1.0) < 0.01
        assert result["optimization_status"] in ["success", "fallback_inverse_volatility"]


class TestRiskParity:
    def test_risk_parity(self, opt_service, sample_data):
        _, cov_matrix = sample_data
        result = opt_service.risk_parity(cov_matrix)
        weights = list(result["weights"].values())
        assert abs(sum(weights) - 1.0) < 0.01
        assert result["optimization_status"] in ["success", "fallback_inverse_volatility"]


class TestVolatilityTarget:
    def test_volatility_target(self, opt_service, sample_data):
        _, cov_matrix = sample_data
        weights = pd.Series({"A": 0.5, "B": 0.3, "C": 0.2})
        result = opt_service.volatility_target(weights, cov_matrix, target_volatility=0.10)
        assert result["optimization_status"] == "success"
        assert "leverage" in result
