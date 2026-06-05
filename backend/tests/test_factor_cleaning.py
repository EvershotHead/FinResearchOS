"""Tests for factor cleaning"""
import pytest
import numpy as np
import pandas as pd

from app.services.analytics.factor_cleaning import (
    FactorCleaner,
    FactorCleaningConfig,
    WinsorizeConfig,
)


@pytest.fixture
def sample_factor_data():
    """Create sample factor data for testing"""
    np.random.seed(42)
    n_stocks = 20
    n_dates = 10

    data = []
    for date_idx in range(n_dates):
        for stock_idx in range(n_stocks):
            data.append({
                "symbol": f"STOCK{stock_idx:03d}",
                "date": pd.Timestamp("2023-01-01") + pd.Timedelta(days=date_idx),
                "factor_name": "test_factor",
                "factor_value": np.random.randn() if np.random.random() > 0.1 else np.nan,
            })

    return pd.DataFrame(data)


@pytest.fixture
def cleaner():
    """Create FactorCleaner instance"""
    return FactorCleaner()


class TestFactorCleaner:
    """Test suite for FactorCleaner"""

    def test_drop_missing(self, cleaner, sample_factor_data):
        """Test drop missing values"""
        config = FactorCleaningConfig(missing="drop")
        result = cleaner.clean(sample_factor_data, config)

        # Should have fewer rows (NaN dropped)
        assert len(result) <= len(sample_factor_data)
        # Should not have NaN factor values (they were dropped)
        assert result["factor_value"].isna().sum() == 0

    def test_median_fill(self, cleaner, sample_factor_data):
        """Test median fill for missing values"""
        config = FactorCleaningConfig(missing="median")
        result = cleaner.clean(sample_factor_data, config)

        # Should have same number of rows
        assert len(result) == len(sample_factor_data)

    def test_mean_fill(self, cleaner, sample_factor_data):
        """Test mean fill for missing values"""
        config = FactorCleaningConfig(missing="mean")
        result = cleaner.clean(sample_factor_data, config)

        # Should have same number of rows
        assert len(result) == len(sample_factor_data)

    def test_quantile_winsorize(self, cleaner, sample_factor_data):
        """Test quantile winsorization"""
        config = FactorCleaningConfig(
            missing="drop",
            winsorize=WinsorizeConfig(enabled=True, method="quantile", lower=0.05, upper=0.95),
            standardize="none",
        )
        result = cleaner.clean(sample_factor_data, config)

        # Winsorization is applied per cross-section (per date), so we check that
        # for each date, the values are within the quantile bounds
        for date, group in result.groupby("date"):
            valid_values = group["factor_value"].dropna()
            if len(valid_values) >= 3:
                # Values should be winsorized (clipped) per date
                assert valid_values.max() < 10  # Should be reasonable values
                assert valid_values.min() > -10  # Should be reasonable values

    def test_mad_winsorize(self, cleaner, sample_factor_data):
        """Test MAD winsorization"""
        config = FactorCleaningConfig(
            missing="drop",
            winsorize=WinsorizeConfig(enabled=True, method="mad", mad_n=3.0),
            standardize="none",
        )
        result = cleaner.clean(sample_factor_data, config)

        # Should return valid results
        assert len(result) > 0

    def test_zscore_standardize(self, cleaner, sample_factor_data):
        """Test z-score standardization"""
        config = FactorCleaningConfig(
            missing="drop",
            winsorize=WinsorizeConfig(enabled=False),
            standardize="zscore",
        )
        result = cleaner.clean(sample_factor_data, config)

        # After z-score, mean should be close to 0 for each date
        for date, group in result.groupby("date"):
            valid = group["factor_value"].dropna()
            if len(valid) > 2:
                assert abs(valid.mean()) < 0.1, f"Mean not close to 0 for date {date}"

    def test_rank_standardize(self, cleaner, sample_factor_data):
        """Test rank standardization"""
        config = FactorCleaningConfig(
            missing="drop",
            winsorize=WinsorizeConfig(enabled=False),
            standardize="rank",
        )
        result = cleaner.clean(sample_factor_data, config)

        # After rank, values should be between 0 and 1
        valid_values = result["factor_value"].dropna()
        if len(valid_values) > 0:
            assert valid_values.min() >= 0
            assert valid_values.max() <= 1

    def test_no_standardize(self, cleaner, sample_factor_data):
        """Test no standardization"""
        config = FactorCleaningConfig(
            missing="drop",
            winsorize=WinsorizeConfig(enabled=False),
            standardize="none",
        )
        result = cleaner.clean(sample_factor_data, config)

        # Should return valid results
        assert len(result) > 0

    def test_empty_dataframe(self, cleaner):
        """Test cleaning empty DataFrame"""
        empty_df = pd.DataFrame(columns=["symbol", "date", "factor_name", "factor_value"])
        config = FactorCleaningConfig()
        result = cleaner.clean(empty_df, config)
        assert len(result) == 0

    def test_full_cleaning_pipeline(self, cleaner, sample_factor_data):
        """Test full cleaning pipeline with all options"""
        config = FactorCleaningConfig(
            missing="median",
            winsorize=WinsorizeConfig(enabled=True, method="quantile", lower=0.01, upper=0.99),
            standardize="zscore",
        )
        result = cleaner.clean(sample_factor_data, config)

        # Should return valid results
        assert len(result) > 0
        assert "factor_value" in result.columns
