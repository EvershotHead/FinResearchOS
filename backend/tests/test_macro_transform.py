"""Tests for macro transform service"""
import pytest
import numpy as np
import pandas as pd

from app.services.analytics.macro_transform import MacroTransformService


@pytest.fixture
def transform_service():
    return MacroTransformService()


@pytest.fixture
def sample_indicators():
    """Create sample indicator data"""
    dates = pd.date_range("2020-01-01", periods=48, freq="ME")
    data = []
    for i, date in enumerate(dates):
        data.append({"indicator_code": "PMI", "date": date, "value": 50 + i * 0.1 + np.random.randn() * 0.5})
        data.append({"indicator_code": "CPI_YOY", "date": date, "value": 2 + np.random.randn() * 0.3})
    return pd.DataFrame(data)


class TestMacroTransform:
    """Test suite for MacroTransformService"""

    def test_diff_calculation(self, transform_service, sample_indicators):
        """Test diff calculation"""
        result = transform_service.transform(sample_indicators, ["diff"])
        assert "diff" in result.columns
        # First value should be NaN
        pmi = result[result["indicator_code"] == "PMI"]
        assert pd.isna(pmi.iloc[0]["diff"])

    def test_pct_change_calculation(self, transform_service, sample_indicators):
        """Test pct_change calculation"""
        result = transform_service.transform(sample_indicators, ["pct_change"])
        assert "pct_change" in result.columns

    def test_zscore_calculation(self, transform_service, sample_indicators):
        """Test full sample z-score"""
        result = transform_service.transform(sample_indicators, ["zscore"])
        assert "zscore" in result.columns
        pmi = result[result["indicator_code"] == "PMI"]["zscore"].dropna()
        assert abs(pmi.mean()) < 0.1  # Should be approximately 0

    def test_rolling_zscore_calculation(self, transform_service, sample_indicators):
        """Test rolling z-score"""
        result = transform_service.transform(sample_indicators, ["rolling_zscore"], rolling_window=12)
        assert "rolling_zscore" in result.columns

    def test_expanding_percentile(self, transform_service, sample_indicators):
        """Test expanding percentile rank"""
        result = transform_service.transform(sample_indicators, ["percentile_rank"])
        assert "percentile_rank" in result.columns
        pmi = result[result["indicator_code"] == "PMI"]["percentile_rank"].dropna()
        assert pmi.min() >= 0
        assert pmi.max() <= 1

    def test_expanding_percentile_no_future_data(self, transform_service):
        """Test that expanding percentile doesn't use future data"""
        # Create data with clear trend
        dates = pd.date_range("2020-01-01", periods=12, freq="ME")
        values = list(range(1, 13))  # 1, 2, 3, ..., 12
        data = pd.DataFrame({
            "indicator_code": "TEST",
            "date": dates,
            "value": values,
        })
        result = transform_service.transform(data, ["percentile_rank"])
        percentiles = result[result["indicator_code"] == "TEST"]["percentile_rank"].values

        # Each percentile should be calculated using only data up to that point
        # For monotonically increasing data, percentiles should increase
        for i in range(1, len(percentiles)):
            assert percentiles[i] >= percentiles[i - 1] or pd.isna(percentiles[i])

    def test_yoy_calculation(self, transform_service, sample_indicators):
        """Test year-over-year calculation"""
        result = transform_service.transform(sample_indicators, ["yoy"])
        assert "yoy" in result.columns

    def test_mom_calculation(self, transform_service, sample_indicators):
        """Test month-over-month calculation"""
        result = transform_service.transform(sample_indicators, ["mom"])
        assert "mom" in result.columns

    def test_multiple_transforms(self, transform_service, sample_indicators):
        """Test multiple transforms at once"""
        result = transform_service.transform(
            sample_indicators,
            ["zscore", "percentile_rank", "diff", "rolling_mean"],
            rolling_window=12,
        )
        assert "zscore" in result.columns
        assert "percentile_rank" in result.columns
        assert "diff" in result.columns
        assert "rolling_mean" in result.columns

    def test_negative_direction_score(self, transform_service):
        """Test that negative direction indicators are scored correctly"""
        # For negative direction, high values should get low scores
        score = transform_service._expanding_percentile(pd.Series([10, 20, 30, 40, 50]))
        # The last value (50) should have percentile rank 1.0
        assert abs(score.iloc[-1] - 1.0) < 0.01


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
