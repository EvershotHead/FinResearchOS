"""Backtest trading calendar and rebalance date generation."""
import pandas as pd
from typing import Optional


class BacktestCalendar:
    """Generate trading dates and rebalance dates for backtesting."""

    def get_trading_dates(self, prices: pd.DataFrame) -> list:
        """Extract sorted unique trading dates from price data."""
        dates = sorted(prices["date"].unique())
        return [pd.Timestamp(d) for d in dates]

    def get_rebalance_dates(
        self,
        trading_dates: list,
        frequency: str = "monthly",
    ) -> list:
        """Generate rebalance dates based on frequency.

        Args:
            trading_dates: Sorted list of trading dates.
            frequency: 'daily', 'weekly', 'monthly', or 'quarterly'.

        Returns:
            List of rebalance dates.
        """
        if not trading_dates:
            return []

        if frequency == "daily":
            return list(trading_dates)

        df = pd.DataFrame({"date": pd.to_datetime(trading_dates)})
        df["year"] = df["date"].dt.year
        df["month"] = df["date"].dt.month
        df["week"] = df["date"].dt.isocalendar().week.astype(int)
        df["quarter"] = df["date"].dt.quarter

        if frequency == "weekly":
            # Last trading day of each week
            rebalance = df.groupby(["year", "week"])["date"].max().tolist()
        elif frequency == "monthly":
            # Last trading day of each month
            rebalance = df.groupby(["year", "month"])["date"].max().tolist()
        elif frequency == "quarterly":
            # Last trading day of each quarter
            rebalance = df.groupby(["year", "quarter"])["date"].max().tolist()
        else:
            raise ValueError(f"Unknown frequency: {frequency}")

        return sorted(rebalance)

    def align_to_next_trading_date(
        self,
        target_date: pd.Timestamp,
        trading_dates: list,
    ) -> Optional[pd.Timestamp]:
        """Find the next trading date on or after target_date."""
        for d in trading_dates:
            if d >= target_date:
                return d
        return None

    def get_signal_effective_date(
        self,
        signal_date: pd.Timestamp,
        trading_dates: list,
        signal_lag: int = 1,
    ) -> Optional[pd.Timestamp]:
        """Get the date when a signal becomes effective.

        For signal_lag=1, the signal generated on date t
        becomes effective on the next trading date after t.
        """
        try:
            idx = trading_dates.index(signal_date)
            effective_idx = idx + signal_lag
            if effective_idx < len(trading_dates):
                return trading_dates[effective_idx]
        except ValueError:
            pass
        return None
