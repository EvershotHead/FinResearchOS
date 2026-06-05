"""Tests for event study alignment"""
import pytest
import pandas as pd
import numpy as np

from app.services.analytics.event_alignment import TradingDayAligner


@pytest.fixture
def aligner():
    return TradingDayAligner()


@pytest.fixture
def trading_days():
    """Create sample trading days (weekdays only)"""
    dates = pd.date_range("2023-01-02", "2023-12-29", freq="B")
    return dates


@pytest.fixture
def sample_events():
    """Create sample events including non-trading days"""
    return pd.DataFrame({
        "event_id": ["EVT001", "EVT002", "EVT003", "EVT004"],
        "symbol": ["SAMPLE001", "SAMPLE002", "SAMPLE003", "SAMPLE004"],
        "event_date": ["2023-01-07", "2023-03-15", "2023-06-10", "2023-09-04"],
        "event_type": ["earnings", "buyback", "penalty", "policy"],
    })


class TestTradingDayAligner:
    """Test suite for TradingDayAligner"""

    def test_next_trading_day(self, aligner, sample_events, trading_days):
        """Test alignment to next trading day"""
        result = aligner.align(sample_events, trading_days, "next_trading_day")

        assert "adjusted_event_date" in result.columns
        assert "is_original_trading_day" in result.columns
        assert "adjustment_method" in result.columns

        # All events should have adjusted dates
        assert result["adjusted_event_date"].notna().all()

        # 2023-01-07 is Saturday, should be adjusted to Monday 2023-01-09
        event1 = result[result["event_id"] == "EVT001"].iloc[0]
        assert pd.to_datetime(event1["adjusted_event_date"]) == pd.to_datetime("2023-01-09")
        assert event1["adjustment_method"] == "next_trading_day"

    def test_previous_trading_day(self, aligner, sample_events, trading_days):
        """Test alignment to previous trading day"""
        result = aligner.align(sample_events, trading_days, "previous_trading_day")

        # 2023-01-07 is Saturday, should be adjusted to Friday 2023-01-06
        event1 = result[result["event_id"] == "EVT001"].iloc[0]
        assert pd.to_datetime(event1["adjusted_event_date"]) == pd.to_datetime("2023-01-06")

    def test_nearest_trading_day(self, aligner, sample_events, trading_days):
        """Test alignment to nearest trading day"""
        result = aligner.align(sample_events, trading_days, "nearest_trading_day")

        # 2023-01-07 is Saturday, nearest is Friday 2023-01-06 (1 day away)
        event1 = result[result["event_id"] == "EVT001"].iloc[0]
        assert pd.to_datetime(event1["adjusted_event_date"]) == pd.to_datetime("2023-01-06")

    def test_drop_non_trading_day(self, aligner, sample_events, trading_days):
        """Test dropping non-trading day events"""
        result = aligner.align(sample_events, trading_days, "drop_non_trading_day")

        # Should have fewer events (non-trading days dropped)
        assert len(result) < len(sample_events)

        # 2023-01-07 (Saturday) and 2023-06-10 (Saturday) should be dropped
        remaining_ids = result["event_id"].tolist()
        assert "EVT001" not in remaining_ids
        assert "EVT003" not in remaining_ids

    def test_trading_day_not_adjusted(self, aligner, trading_days):
        """Test that trading days are not adjusted"""
        events = pd.DataFrame({
            "event_id": ["EVT001"],
            "symbol": ["SAMPLE001"],
            "event_date": ["2023-03-15"],  # Wednesday - trading day
            "event_type": ["earnings"],
        })

        result = aligner.align(events, trading_days, "next_trading_day")

        event = result.iloc[0]
        assert event["is_original_trading_day"] == True
        assert event["adjustment_method"] == "none"
        assert pd.to_datetime(event["adjusted_event_date"]) == pd.to_datetime("2023-03-15")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
