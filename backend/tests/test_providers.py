"""Tests for data providers"""
import pytest
import pandas as pd
from datetime import date
from pathlib import Path

from app.providers.csv_provider import CSVProvider


@pytest.fixture
def csv_provider():
    """Create CSVProvider instance"""
    return CSVProvider()


@pytest.fixture
def sample_csv_path():
    """Path to sample CSV file"""
    return Path(__file__).parent.parent / "data" / "samples" / "sample_ohlcv.csv"


class TestCSVProvider:
    """Test suite for CSVProvider"""

    def test_provider_initialization(self, csv_provider):
        """Test that CSVProvider initializes correctly"""
        assert csv_provider.name == "csv"
        assert csv_provider.is_available()

    def test_get_ohlcv_sample_data(self, csv_provider):
        """Test reading sample OHLCV data"""
        df = csv_provider.get_ohlcv(
            "sample_ohlcv",
            date(2023, 1, 3),
            date(2024, 3, 15)
        )

        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0
        assert "date" in df.columns
        assert "close" in df.columns
        assert "volume" in df.columns

    def test_get_ohlcv_date_filter(self, csv_provider):
        """Test date range filtering"""
        start = date(2023, 6, 1)
        end = date(2023, 12, 31)

        df = csv_provider.get_ohlcv("sample_ohlcv", start, end)

        assert len(df) > 0
        assert df["date"].min() >= pd.Timestamp(start)
        assert df["date"].max() <= pd.Timestamp(end)

    def test_search_symbol(self, csv_provider):
        """Test symbol search"""
        results = csv_provider.search_symbol("sample")

        assert isinstance(results, list)
        assert len(results) > 0

    def test_get_data_quality(self, csv_provider):
        """Test data quality check"""
        quality = csv_provider.get_data_quality("sample_ohlcv")

        assert "total_rows" in quality
        assert "date_range" in quality
        assert quality["total_rows"] > 0

    def test_file_not_found(self, csv_provider):
        """Test handling of missing file - falls back to sample data"""
        # When symbol is not found, CSV provider falls back to sample_ohlcv.csv
        # This is by design for demo/fallback purposes
        df = csv_provider.get_ohlcv("nonexistent", date(2023, 1, 1), date(2023, 12, 31))
        assert isinstance(df, pd.DataFrame)
        # Should have returned sample data as fallback
        assert len(df) > 0

    def test_validate_dataframe(self, csv_provider):
        """Test DataFrame validation"""
        df = pd.DataFrame({
            "date": ["2023-01-01", "2023-01-02"],
            "open": [10.0, 10.5],
            "high": [10.5, 11.0],
            "low": [9.5, 10.0],
            "close": [10.2, 10.8],
            "volume": [1000, 1200]
        })

        validated = csv_provider.validate_dataframe(df)

        assert "amount" in validated.columns
        assert len(validated) == 2

    def test_validate_removes_null_close(self, csv_provider):
        """Test that validation removes rows with null close"""
        df = pd.DataFrame({
            "date": ["2023-01-01", "2023-01-02", "2023-01-03"],
            "open": [10.0, 10.5, 11.0],
            "high": [10.5, 11.0, 11.5],
            "low": [9.5, 10.0, 10.5],
            "close": [10.2, None, 10.8],
            "volume": [1000, 1200, 1100]
        })

        validated = csv_provider.validate_dataframe(df)

        assert len(validated) == 2  # One row removed
