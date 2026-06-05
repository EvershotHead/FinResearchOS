"""Tests for BacktestLab calendar service."""
import pandas as pd
import pytest
from app.services.analytics.backtest_calendar import BacktestCalendar


class TestBacktestCalendar:
    """Test backtest calendar functionality."""

    def setup_method(self):
        self.calendar = BacktestCalendar()
        # Create sample trading dates
        self.trading_dates = [
            pd.Timestamp("2023-01-31"),
            pd.Timestamp("2023-02-28"),
            pd.Timestamp("2023-03-31"),
            pd.Timestamp("2023-04-28"),
            pd.Timestamp("2023-05-31"),
        ]

    def test_get_trading_dates(self):
        """Test extracting trading dates from prices."""
        prices = pd.DataFrame({
            "symbol": ["A", "A", "B", "B"],
            "date": pd.to_datetime(["2023-01-31", "2023-02-28", "2023-01-31", "2023-02-28"]),
            "close": [100, 101, 50, 51],
        })
        dates = self.calendar.get_trading_dates(prices)
        assert len(dates) == 2
        assert dates[0] == pd.Timestamp("2023-01-31")

    def test_get_rebalance_dates_monthly(self):
        """Test monthly rebalance dates."""
        dates = self.calendar.get_rebalance_dates(self.trading_dates, "monthly")
        assert len(dates) == 5
        assert pd.Timestamp("2023-01-31") in dates

    def test_get_rebalance_dates_daily(self):
        """Test daily rebalance dates."""
        dates = self.calendar.get_rebalance_dates(self.trading_dates, "daily")
        assert len(dates) == 5

    def test_align_to_next_trading_date(self):
        """Test aligning to next trading date."""
        target = pd.Timestamp("2023-02-15")
        result = self.calendar.align_to_next_trading_date(target, self.trading_dates)
        assert result == pd.Timestamp("2023-02-28")

    def test_get_signal_effective_date(self):
        """Test signal effective date with lag."""
        signal_date = pd.Timestamp("2023-01-31")
        effective = self.calendar.get_signal_effective_date(signal_date, self.trading_dates, signal_lag=1)
        assert effective == pd.Timestamp("2023-02-28")

    def test_empty_trading_dates(self):
        """Test with empty trading dates."""
        dates = self.calendar.get_rebalance_dates([], "monthly")
        assert dates == []
