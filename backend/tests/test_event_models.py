"""Tests for event study models"""
import pytest
import numpy as np
import pandas as pd

from app.services.analytics.event_models import EventStudyModels


@pytest.fixture
def models():
    return EventStudyModels()


class TestEventStudyModels:
    """Test suite for event study models"""

    def test_mean_adjusted_basic(self, models):
        """Test Mean Adjusted Model with basic data"""
        np.random.seed(42)

        # Create estimation data with known mean
        estimation_returns = np.random.normal(0.001, 0.02, 100)
        estimation_data = pd.DataFrame({"return": estimation_returns})

        # Create event data
        event_returns = [0.003, 0.005, -0.002]
        event_data = pd.DataFrame({
            "return": event_returns,
            "relative_day": [-1, 0, 1],
        })

        result = models.estimate_mean_adjusted(estimation_data, event_data)

        assert result["status"] == "success"
        assert result["model"] == "mean_adjusted"
        assert abs(result["mean_return"] - np.mean(estimation_returns)) < 1e-10

        # AR = actual - expected
        expected_ar = [r - np.mean(estimation_returns) for r in event_returns]
        for actual, expected in zip(result["abnormal_return"], expected_ar):
            assert abs(actual - expected) < 1e-10

    def test_market_adjusted_basic(self, models):
        """Test Market Adjusted Model with basic data"""
        estimation_data = pd.DataFrame({
            "return": [0.01, 0.02, -0.01],
            "benchmark_return": [0.005, 0.01, -0.005],
        })

        event_data = pd.DataFrame({
            "return": [0.015, 0.008],
            "benchmark_return": [0.01, 0.006],
            "relative_day": [0, 1],
        })

        result = models.estimate_market_adjusted(estimation_data, event_data)

        assert result["status"] == "success"
        assert result["model"] == "market_adjusted"

        # AR = stock return - benchmark return
        assert abs(result["abnormal_return"][0] - 0.005) < 1e-10
        assert abs(result["abnormal_return"][1] - 0.002) < 1e-10

    def test_market_model_basic(self, models):
        """Test Market Model with known relationship"""
        np.random.seed(42)

        # Create data with known alpha and beta
        n = 100
        alpha = 0.001
        beta = 1.2
        market_returns = np.random.normal(0.0005, 0.015, n)
        noise = np.random.normal(0, 0.01, n)
        stock_returns = alpha + beta * market_returns + noise

        estimation_data = pd.DataFrame({
            "return": stock_returns,
            "benchmark_return": market_returns,
        })

        # Create event data
        event_market = [0.01, 0.005, -0.008]
        event_stock = [alpha + beta * m + np.random.normal(0, 0.005) for m in event_market]
        event_data = pd.DataFrame({
            "return": event_stock,
            "benchmark_return": event_market,
            "relative_day": [-1, 0, 1],
        })

        result = models.estimate_market_model(estimation_data, event_data, min_obs=30)

        assert result["status"] == "success"
        assert result["model"] == "market_model"

        # Check that alpha and beta are approximately correct
        assert abs(result["alpha"] - alpha) < 0.01
        assert abs(result["beta"] - beta) < 0.2

        # Check R-squared is reasonable
        assert result["r_squared"] > 0.1

    def test_market_model_insufficient_data(self, models):
        """Test Market Model with insufficient estimation data"""
        estimation_data = pd.DataFrame({
            "return": [0.01, 0.02],
            "benchmark_return": [0.005, 0.01],
        })

        event_data = pd.DataFrame({
            "return": [0.015],
            "benchmark_return": [0.01],
            "relative_day": [0],
        })

        result = models.estimate_market_model(estimation_data, event_data, min_obs=30)

        assert result["status"] == "error"
        assert "Insufficient" in result["reason"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
