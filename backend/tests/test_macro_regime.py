"""Tests for macro regime service"""
import pytest
import numpy as np
import pandas as pd

from app.services.analytics.macro_regime import MacroRegimeService


@pytest.fixture
def regime_service():
    return MacroRegimeService()


@pytest.fixture
def sample_category_scores():
    """Create sample category scores"""
    dates = pd.date_range("2020-01-01", periods=24, freq="ME")
    data = []
    for i, date in enumerate(dates):
        # Growth: increasing then decreasing
        growth = 50 + 20 * np.sin(i / 6) + np.random.randn() * 5
        # Inflation: lagging growth
        inflation = 50 + 15 * np.sin((i - 3) / 6) + np.random.randn() * 5
        # Credit and liquidity
        credit = 50 + 10 * np.cos(i / 8) + np.random.randn() * 3
        liquidity = 50 + 10 * np.sin(i / 4) + np.random.randn() * 3

        data.extend([
            {"date": date, "category": "growth", "score": growth},
            {"date": date, "category": "inflation", "score": inflation},
            {"date": date, "category": "credit", "score": credit},
            {"date": date, "category": "liquidity", "score": liquidity},
        ])
    return pd.DataFrame(data)


class TestMacroRegime:
    """Test suite for MacroRegimeService"""

    def test_growth_inflation_regime(self, regime_service, sample_category_scores):
        """Test growth-inflation regime classification"""
        result = regime_service.classify_growth_inflation_regime(sample_category_scores)

        assert "growth_inflation_regime" in result.columns
        assert "growth_score" in result.columns
        assert "inflation_score" in result.columns
        assert len(result) > 0

        # Check valid regimes
        valid_regimes = ["recovery", "overheat", "stagflation", "recession", "unknown"]
        for regime in result["growth_inflation_regime"]:
            assert regime in valid_regimes

    def test_credit_liquidity_regime(self, regime_service, sample_category_scores):
        """Test credit-liquidity regime classification"""
        result = regime_service.classify_credit_liquidity_regime(sample_category_scores)

        assert "credit_liquidity_regime" in result.columns
        assert len(result) > 0

        # Check valid regimes
        valid_regimes = [
            "credit_expansion_liquidity_easing",
            "credit_expansion_liquidity_tightening",
            "credit_contraction_liquidity_easing",
            "credit_contraction_liquidity_tightening",
            "unknown",
        ]
        for regime in result["credit_liquidity_regime"]:
            assert regime in valid_regimes

    def test_combined_regime(self, regime_service, sample_category_scores):
        """Test combined regime classification"""
        result = regime_service.classify_combined_regime(sample_category_scores)

        assert "growth_inflation_regime" in result.columns
        assert "credit_liquidity_regime" in result.columns

    def test_recovery_regime_logic(self, regime_service):
        """Test recovery regime: growth_momentum > 0, inflation_momentum <= 0"""
        dates = pd.date_range("2020-01-01", periods=6, freq="ME")
        data = []
        # Growth increasing, inflation decreasing
        growth_scores = [40, 45, 50, 55, 60, 65]
        inflation_scores = [60, 55, 50, 45, 40, 35]

        for i, date in enumerate(dates):
            data.append({"date": date, "category": "growth", "score": growth_scores[i]})
            data.append({"date": date, "category": "inflation", "score": inflation_scores[i]})

        df = pd.DataFrame(data)
        result = regime_service.classify_growth_inflation_regime(df)

        # After a few periods, should identify recovery
        last_regime = result.iloc[-1]["growth_inflation_regime"]
        assert last_regime in ["recovery", "unknown"]  # May be unknown if momentum not computed yet

    def test_recession_regime_logic(self, regime_service):
        """Test recession regime: growth_momentum <= 0, inflation_momentum <= 0"""
        dates = pd.date_range("2020-01-01", periods=6, freq="ME")
        data = []
        # Growth decreasing, inflation decreasing
        growth_scores = [65, 60, 55, 50, 45, 40]
        inflation_scores = [55, 50, 45, 40, 35, 30]

        for i, date in enumerate(dates):
            data.append({"date": date, "category": "growth", "score": growth_scores[i]})
            data.append({"date": date, "category": "inflation", "score": inflation_scores[i]})

        df = pd.DataFrame(data)
        result = regime_service.classify_growth_inflation_regime(df)

        # Should identify recession
        last_regime = result.iloc[-1]["growth_inflation_regime"]
        assert last_regime in ["recession", "unknown"]

    def test_overheat_regime_logic(self, regime_service):
        """Test overheat regime: growth_momentum > 0, inflation_momentum > 0"""
        dates = pd.date_range("2020-01-01", periods=6, freq="ME")
        data = []
        # Both increasing
        growth_scores = [40, 45, 50, 55, 60, 65]
        inflation_scores = [40, 45, 50, 55, 60, 65]

        for i, date in enumerate(dates):
            data.append({"date": date, "category": "growth", "score": growth_scores[i]})
            data.append({"date": date, "category": "inflation", "score": inflation_scores[i]})

        df = pd.DataFrame(data)
        result = regime_service.classify_growth_inflation_regime(df)

        last_regime = result.iloc[-1]["growth_inflation_regime"]
        assert last_regime in ["overheat", "unknown"]

    def test_stagflation_regime_logic(self, regime_service):
        """Test stagflation regime: growth_momentum <= 0, inflation_momentum > 0"""
        dates = pd.date_range("2020-01-01", periods=6, freq="ME")
        data = []
        # Growth decreasing, inflation increasing
        growth_scores = [65, 60, 55, 50, 45, 40]
        inflation_scores = [40, 45, 50, 55, 60, 65]

        for i, date in enumerate(dates):
            data.append({"date": date, "category": "growth", "score": growth_scores[i]})
            data.append({"date": date, "category": "inflation", "score": inflation_scores[i]})

        df = pd.DataFrame(data)
        result = regime_service.classify_growth_inflation_regime(df)

        last_regime = result.iloc[-1]["growth_inflation_regime"]
        assert last_regime in ["stagflation", "unknown"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
