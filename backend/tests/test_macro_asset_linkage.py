"""Tests for macro asset linkage service"""
import pytest
import numpy as np
import pandas as pd

from app.services.analytics.macro_asset_linkage import MacroAssetLinkageService


@pytest.fixture
def linkage_service():
    return MacroAssetLinkageService()


@pytest.fixture
def sample_asset_prices():
    """Create sample asset price data"""
    dates = pd.date_range("2020-01-01", periods=48, freq="ME")
    data = []
    for asset_code, asset_name, asset_class in [
        ("CSI300", "沪深300", "equity"),
        ("CGB10Y", "10年期国债", "bond"),
        ("GOLD", "黄金", "gold"),
    ]:
        price = 100.0
        for date in dates:
            ret = np.random.randn() * 0.05
            price = price * (1 + ret)
            data.append({
                "asset_code": asset_code,
                "asset_name": asset_name,
                "asset_class": asset_class,
                "date": date,
                "close": price,
            })
    return pd.DataFrame(data)


@pytest.fixture
def sample_regimes():
    """Create sample regime data"""
    dates = pd.date_range("2020-01-01", periods=48, freq="ME")
    regimes = ["recovery", "overheat", "stagflation", "recession"]
    data = []
    for i, date in enumerate(dates):
        data.append({
            "date": date,
            "growth_inflation_regime": regimes[i % 4],
        })
    return pd.DataFrame(data)


class TestMacroAssetLinkage:
    """Test suite for MacroAssetLinkageService"""

    def test_calculate_asset_returns(self, linkage_service, sample_asset_prices):
        """Test asset return calculation"""
        result = linkage_service.calculate_asset_returns(sample_asset_prices, [1, 3, 6])

        assert "return_1m" in result.columns
        assert "return_3m" in result.columns
        assert "return_6m" in result.columns

    def test_calculate_correlations(self, linkage_service, sample_asset_prices):
        """Test correlation calculation"""
        # Create simple macro features
        dates = pd.date_range("2020-01-01", periods=48, freq="ME")
        macro_features = pd.DataFrame({
            "indicator_code": "PMI",
            "date": dates,
            "value": 50 + np.random.randn(48) * 5,
        })

        asset_returns = linkage_service.calculate_asset_returns(sample_asset_prices, [1])

        correlations = linkage_service.calculate_correlations(
            macro_features, asset_returns, "pearson", 12
        )

        assert isinstance(correlations, list)
        if correlations:
            assert "indicator_code" in correlations[0]
            assert "asset_code" in correlations[0]
            assert "correlation" in correlations[0]

    def test_analyze_asset_performance_by_regime(self, linkage_service, sample_asset_prices, sample_regimes):
        """Test asset performance by regime analysis"""
        asset_returns = linkage_service.calculate_asset_returns(sample_asset_prices, [1])

        result = linkage_service.analyze_asset_performance_by_regime(
            asset_returns, sample_regimes
        )

        assert isinstance(result, list)
        if result:
            assert "regime" in result[0]
            assert "asset_code" in result[0]
            assert "mean_return_1m" in result[0]
            assert "n_obs" in result[0]

    def test_returns_with_missing_data(self, linkage_service):
        """Test that missing data doesn't cause crash"""
        # Create data with gaps
        data = pd.DataFrame({
            "asset_code": ["A", "A", "A", "A"],
            "date": pd.to_datetime(["2020-01-01", "2020-02-01", "2020-04-01", "2020-05-01"]),
            "close": [100, 105, 110, 108],
        })

        result = linkage_service.calculate_asset_returns(data, [1])
        assert len(result) == 4

    def test_single_asset(self, linkage_service):
        """Test with single asset"""
        dates = pd.date_range("2020-01-01", periods=24, freq="ME")
        data = pd.DataFrame({
            "asset_code": "TEST",
            "date": dates,
            "close": [100 + i for i in range(24)],
        })

        result = linkage_service.calculate_asset_returns(data, [1, 3])
        assert "return_1m" in result.columns
        assert "return_3m" in result.columns


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
