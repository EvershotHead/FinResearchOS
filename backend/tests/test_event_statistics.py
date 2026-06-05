"""Tests for event study statistics"""
import pytest
import numpy as np
import pandas as pd

from app.services.analytics.event_statistics import EventStatistics


@pytest.fixture
def stats():
    return EventStatistics()


class TestEventStatistics:
    """Test suite for EventStatistics"""

    def test_calculate_aar_basic(self, stats):
        """Test AAR calculation with basic data"""
        ar_data = [
            {"relative_days": [-1, 0, 1], "abnormal_return": [0.01, 0.02, 0.005]},
            {"relative_days": [-1, 0, 1], "abnormal_return": [0.005, 0.015, -0.003]},
            {"relative_days": [-1, 0, 1], "abnormal_return": [-0.002, 0.01, 0.008]},
        ]

        result = stats.calculate_aar(ar_data)

        assert not result.empty
        assert len(result) == 3  # 3 relative days

        # Check AAR for day 0
        day_0 = result[result["relative_day"] == 0].iloc[0]
        expected_aar_0 = (0.02 + 0.015 + 0.01) / 3
        assert abs(day_0["aar"] - expected_aar_0) < 1e-10

        # Check AAR for day -1
        day_m1 = result[result["relative_day"] == -1].iloc[0]
        expected_aar_m1 = (0.01 + 0.005 - 0.002) / 3
        assert abs(day_m1["aar"] - expected_aar_m1) < 1e-10

    def test_calculate_aar_empty(self, stats):
        """Test AAR calculation with empty data"""
        result = stats.calculate_aar([])
        assert result.empty

    def test_calculate_caar_basic(self, stats):
        """Test CAAR calculation"""
        aar_data = [
            {"relative_day": -2, "aar": 0.005, "n_events": 3, "std": 0.01, "t_stat": 1.0, "p_value": 0.3},
            {"relative_day": -1, "aar": 0.008, "n_events": 3, "std": 0.01, "t_stat": 1.5, "p_value": 0.2},
            {"relative_day": 0, "aar": 0.015, "n_events": 3, "std": 0.01, "t_stat": 2.5, "p_value": 0.05},
            {"relative_day": 1, "aar": 0.003, "n_events": 3, "std": 0.01, "t_stat": 0.5, "p_value": 0.6},
        ]
        aar_df = pd.DataFrame(aar_data)

        result = stats.calculate_caar(aar_df)

        assert not result.empty
        assert len(result) == 4

        # Check CAAR is cumulative sum
        assert abs(result.iloc[0]["caar"] - 0.005) < 1e-10
        assert abs(result.iloc[1]["caar"] - 0.013) < 1e-10
        assert abs(result.iloc[2]["caar"] - 0.028) < 1e-10
        assert abs(result.iloc[3]["caar"] - 0.031) < 1e-10

    def test_calculate_car_windows(self, stats):
        """Test CAR window calculation"""
        ar_data = [
            {"relative_days": [-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5],
             "abnormal_return": [0.001, 0.002, 0.003, 0.004, 0.005, 0.01, 0.008, 0.006, 0.004, 0.002, 0.001]},
            {"relative_days": [-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5],
             "abnormal_return": [-0.001, 0.001, 0.002, 0.003, 0.004, 0.008, 0.006, 0.004, 0.002, 0.001, 0.0]},
        ]

        car_windows = [(-1, 1), (-3, 3), (0, 1)]
        result = stats.calculate_car_windows(ar_data, car_windows)

        assert len(result) == 3

        # Check CAR [-1, 1] for first event
        car_1_1 = next(r for r in result if r["window"] == "[-1, 1]")
        expected_car = 0.005 + 0.01 + 0.008  # AR[-1] + AR[0] + AR[1]
        assert abs(car_1_1["mean_car"] - (expected_car + 0.004 + 0.008 + 0.006) / 2) < 1e-10

    def test_sign_test(self, stats):
        """Test sign test"""
        # Create values with mostly positive
        values = np.array([0.01, 0.02, -0.005, 0.015, 0.008, 0.003, -0.002, 0.012, 0.007, 0.009])

        result = stats.sign_test(values)

        assert "positive_count" in result
        assert "negative_count" in result
        assert "positive_ratio" in result
        assert "p_value" in result

        assert result["positive_count"] == 8
        assert result["negative_count"] == 2
        assert abs(result["positive_ratio"] - 0.8) < 1e-10

    def test_wilcoxon_test(self, stats):
        """Test Wilcoxon signed-rank test"""
        values = np.array([0.01, 0.02, -0.005, 0.015, 0.008, 0.003, -0.002, 0.012, 0.007, 0.009])

        result = stats.wilcoxon_test(values)

        assert "p_value" in result
        assert result["p_value"] is not None
        assert 0 <= result["p_value"] <= 1

    def test_bootstrap_ci(self, stats):
        """Test bootstrap confidence interval"""
        np.random.seed(42)
        values = np.random.normal(0.01, 0.02, 50)

        result = stats.bootstrap_ci(values, n_bootstrap=1000, confidence_level=0.95, seed=42)

        assert "bootstrap_mean" in result
        assert "ci_lower" in result
        assert "ci_upper" in result

        # CI should contain the true mean (approximately)
        assert result["ci_lower"] < np.mean(values) < result["ci_upper"]

    def test_calculate_car_distribution(self, stats):
        """Test CAR distribution calculation"""
        ar_data = [
            {"relative_days": [-1, 0, 1], "abnormal_return": [0.01, 0.02, 0.005]},
            {"relative_days": [-1, 0, 1], "abnormal_return": [0.005, 0.015, -0.003]},
            {"relative_days": [-1, 0, 1], "abnormal_return": [-0.002, 0.01, 0.008]},
        ]

        result = stats.calculate_car_distribution(ar_data, (-1, 1))

        assert "mean" in result
        assert "std" in result
        assert "min" in result
        assert "max" in result
        assert "median" in result
        assert "positive_ratio" in result

        # Check that positive_ratio is correct
        assert 0 <= result["positive_ratio"] <= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
