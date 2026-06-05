"""Tests for asset analysis functions"""
import pytest
import pandas as pd
import numpy as np
from datetime import date, timedelta
from pathlib import Path

from app.services.asset_analysis import AssetAnalyzer, AnalysisResult


@pytest.fixture
def sample_data():
    """Create sample OHLCV data for testing"""
    dates = pd.date_range(start="2023-01-03", periods=100, freq="B")
    np.random.seed(42)

    # Generate realistic price data
    base_price = 10.0
    returns = np.random.normal(0.0005, 0.02, 100)
    prices = [base_price]
    for r in returns:
        prices.append(prices[-1] * (1 + r))

    df = pd.DataFrame({
        "date": dates,
        "open": [p * 0.99 for p in prices[1:]],
        "high": [p * 1.02 for p in prices[1:]],
        "low": [p * 0.98 for p in prices[1:]],
        "close": prices[1:],
        "volume": [1000000] * 100,
        "amount": [p * 1000000 for p in prices[1:]]
    })

    return df


@pytest.fixture
def analyzer():
    """Create AssetAnalyzer instance"""
    return AssetAnalyzer(risk_free_rate=0.03)


class TestAssetAnalyzer:
    """Test suite for AssetAnalyzer"""

    def test_analyze_returns_result(self, analyzer, sample_data):
        """Test that analyze returns a valid AnalysisResult"""
        result = analyzer.analyze(sample_data, symbol="TEST")

        assert isinstance(result, AnalysisResult)
        assert result.symbol == "TEST"
        assert result.trading_days == 100

    def test_total_return_calculation(self, analyzer, sample_data):
        """Test total return calculation"""
        result = analyzer.analyze(sample_data)

        # Manual calculation
        expected = (sample_data["close"].iloc[-1] / sample_data["close"].iloc[0]) - 1
        assert abs(result.total_return - expected) < 1e-10

    def test_annualized_return(self, analyzer, sample_data):
        """Test annualized return calculation"""
        result = analyzer.analyze(sample_data)

        # Should be positive for uptrending data
        assert isinstance(result.annualized_return, float)

    def test_volatility_positive(self, analyzer, sample_data):
        """Test that volatility is always positive"""
        result = analyzer.analyze(sample_data)

        assert result.annualized_volatility >= 0

    def test_max_drawdown_negative(self, analyzer, sample_data):
        """Test that max drawdown is negative or zero"""
        result = analyzer.analyze(sample_data)

        assert result.max_drawdown <= 0

    def test_max_drawdown_duration(self, analyzer, sample_data):
        """Test max drawdown duration is non-negative"""
        result = analyzer.analyze(sample_data)

        assert result.max_drawdown_duration >= 0

    def test_sharpe_ratio(self, analyzer, sample_data):
        """Test Sharpe ratio calculation"""
        result = analyzer.analyze(sample_data)

        # Sharpe should be finite
        assert np.isfinite(result.sharpe_ratio)

    def test_sortino_ratio(self, analyzer, sample_data):
        """Test Sortino ratio calculation"""
        result = analyzer.analyze(sample_data)

        assert np.isfinite(result.sortino_ratio)

    def test_calmar_ratio(self, analyzer, sample_data):
        """Test Calmar ratio calculation"""
        result = analyzer.analyze(sample_data)

        assert np.isfinite(result.calmar_ratio)

    def test_var_95(self, analyzer, sample_data):
        """Test VaR 95% calculation"""
        result = analyzer.analyze(sample_data)

        # VaR should be negative (loss)
        assert result.var_95 <= 0

    def test_var_99_more_extreme(self, analyzer, sample_data):
        """Test that VaR 99% is more extreme than VaR 95%"""
        result = analyzer.analyze(sample_data)

        assert result.var_99 <= result.var_95

    def test_cvar_95(self, analyzer, sample_data):
        """Test CVaR 95% calculation"""
        result = analyzer.analyze(sample_data)

        # CVaR should be more negative than VaR
        assert result.cvar_95 <= result.var_95

    def test_to_dict(self, analyzer, sample_data):
        """Test result serialization"""
        result = analyzer.analyze(sample_data)
        result_dict = result.to_dict()

        assert isinstance(result_dict, dict)
        assert "symbol" in result_dict
        assert "total_return" in result_dict
        assert "sharpe_ratio" in result_dict

    def test_custom_risk_free_rate(self, analyzer, sample_data):
        """Test analysis with custom risk-free rate"""
        result1 = analyzer.analyze(sample_data, risk_free_rate=0.02)
        result2 = analyzer.analyze(sample_data, risk_free_rate=0.05)

        # Higher risk-free rate should result in lower Sharpe
        assert result1.sharpe_ratio > result2.sharpe_ratio

    def test_rolling_metrics(self, analyzer, sample_data):
        """Test rolling metrics calculation"""
        rolling = analyzer.calculate_rolling_metrics(sample_data, window=20)

        assert "rolling_return" in rolling.columns
        assert "rolling_vol" in rolling.columns
        assert "rolling_sharpe" in rolling.columns
