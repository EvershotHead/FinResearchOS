"""Trading day alignment for event study"""
import pandas as pd
from typing import Literal


class TradingDayAligner:
    """Aligns event dates to trading days"""

    def align(
        self,
        events: pd.DataFrame,
        trading_days: pd.DatetimeIndex,
        adjustment: Literal["next_trading_day", "previous_trading_day", "nearest_trading_day", "drop_non_trading_day"] = "next_trading_day",
    ) -> pd.DataFrame:
        """
        Align event dates to trading days.

        Args:
            events: DataFrame with at least 'event_date' column
            trading_days: Sorted DatetimeIndex of valid trading days
            adjustment: Adjustment method

        Returns:
            DataFrame with added columns: adjusted_event_date, is_original_trading_day, adjustment_method
        """
        events = events.copy()
        events["event_date"] = pd.to_datetime(events["event_date"])

        trading_days_set = set(trading_days)
        trading_days_sorted = sorted(trading_days)

        adjusted_dates = []
        is_trading_day = []
        adjustment_methods = []

        for _, row in events.iterrows():
            event_date = row["event_date"]

            if event_date in trading_days_set:
                adjusted_dates.append(event_date)
                is_trading_day.append(True)
                adjustment_methods.append("none")
            elif adjustment == "drop_non_trading_day":
                adjusted_dates.append(None)
                is_trading_day.append(False)
                adjustment_methods.append("dropped")
            elif adjustment == "next_trading_day":
                next_day = self._find_next_trading_day(event_date, trading_days_sorted)
                adjusted_dates.append(next_day)
                is_trading_day.append(False)
                adjustment_methods.append("next_trading_day")
            elif adjustment == "previous_trading_day":
                prev_day = self._find_previous_trading_day(event_date, trading_days_sorted)
                adjusted_dates.append(prev_day)
                is_trading_day.append(False)
                adjustment_methods.append("previous_trading_day")
            elif adjustment == "nearest_trading_day":
                nearest = self._find_nearest_trading_day(event_date, trading_days_sorted)
                adjusted_dates.append(nearest)
                is_trading_day.append(False)
                adjustment_methods.append("nearest_trading_day")
            else:
                adjusted_dates.append(event_date)
                is_trading_day.append(False)
                adjustment_methods.append("unknown")

        events["adjusted_event_date"] = adjusted_dates
        events["is_original_trading_day"] = is_trading_day
        events["adjustment_method"] = adjustment_methods

        # Drop events where adjustment resulted in None
        if adjustment == "drop_non_trading_day":
            events = events.dropna(subset=["adjusted_event_date"])

        return events

    def _find_next_trading_day(self, date: pd.Timestamp, trading_days: list) -> pd.Timestamp:
        """Find next trading day after given date"""
        for td in trading_days:
            if td >= date:
                return td
        return trading_days[-1] if trading_days else date

    def _find_previous_trading_day(self, date: pd.Timestamp, trading_days: list) -> pd.Timestamp:
        """Find previous trading day before given date"""
        for td in reversed(trading_days):
            if td <= date:
                return td
        return trading_days[0] if trading_days else date

    def _find_nearest_trading_day(self, date: pd.Timestamp, trading_days: list) -> pd.Timestamp:
        """Find nearest trading day to given date"""
        if not trading_days:
            return date

        # Binary search for nearest
        left, right = 0, len(trading_days) - 1
        while left < right:
            mid = (left + right) // 2
            if trading_days[mid] < date:
                left = mid + 1
            else:
                right = mid

        # Check left and left-1
        candidates = []
        if left < len(trading_days):
            candidates.append((abs((trading_days[left] - date).days), trading_days[left]))
        if left > 0:
            candidates.append((abs((trading_days[left - 1] - date).days), trading_days[left - 1]))

        if not candidates:
            return date

        # Prefer next trading day if tie
        candidates.sort(key=lambda x: (x[0], x[1]))
        return candidates[0][1]

    def build_event_panel(
        self,
        events: pd.DataFrame,
        prices: pd.DataFrame,
        benchmark: pd.DataFrame,
        event_window: tuple[int, int],
        estimation_window: tuple[int, int],
    ) -> list[dict]:
        """
        Build event panel with relative day data.

        Args:
            events: Events with adjusted_event_date
            prices: Price data with symbol, date, close
            benchmark: Benchmark data with date, close
            event_window: (start, end) relative days
            estimation_window: (start, end) relative days

        Returns:
            List of event panel dictionaries
        """
        panels = []
        skipped = []

        # Prepare benchmark returns
        benchmark = benchmark.copy()
        benchmark["date"] = pd.to_datetime(benchmark["date"])
        benchmark = benchmark.sort_values("date")
        benchmark["benchmark_return"] = benchmark["close"].pct_change()
        benchmark_returns = benchmark.set_index("date")["benchmark_return"]

        # Get all trading days
        all_trading_days = sorted(benchmark["date"].unique())

        for _, event in events.iterrows():
            symbol = event["symbol"]
            adj_date = event["adjusted_event_date"]

            if pd.isna(adj_date):
                skipped.append({
                    "event_id": event.get("event_id", "unknown"),
                    "symbol": symbol,
                    "event_date": str(event["event_date"]),
                    "reason": "No adjusted event date",
                })
                continue

            # Get price data for this symbol
            symbol_prices = prices[prices["symbol"] == symbol].copy()
            if symbol_prices.empty:
                skipped.append({
                    "event_id": event.get("event_id", "unknown"),
                    "symbol": symbol,
                    "event_date": str(event["event_date"]),
                    "reason": "No price data",
                })
                continue

            symbol_prices["date"] = pd.to_datetime(symbol_prices["date"])
            symbol_prices = symbol_prices.sort_values("date")
            symbol_prices["return"] = symbol_prices["close"].pct_change()

            # Find event index in trading days
            try:
                event_idx = all_trading_days.index(adj_date)
            except ValueError:
                skipped.append({
                    "event_id": event.get("event_id", "unknown"),
                    "symbol": symbol,
                    "event_date": str(event["event_date"]),
                    "reason": "Adjusted date not in trading days",
                })
                continue

            # Calculate window boundaries
            est_start_idx = event_idx + estimation_window[0]
            est_end_idx = event_idx + estimation_window[1]
            evt_start_idx = event_idx + event_window[0]
            evt_end_idx = event_idx + event_window[1]

            # Check bounds
            if est_start_idx < 0 or evt_end_idx >= len(all_trading_days):
                skipped.append({
                    "event_id": event.get("event_id", "unknown"),
                    "symbol": symbol,
                    "event_date": str(event["event_date"]),
                    "reason": "Insufficient data for windows",
                })
                continue

            # Build data for estimation and event windows
            panel_rows = []

            # Estimation window
            for i in range(est_start_idx, est_end_idx + 1):
                day = all_trading_days[i]
                rel_day = i - event_idx

                price_row = symbol_prices[symbol_prices["date"] == day]
                if price_row.empty:
                    continue

                stock_return = price_row["return"].values[0]
                bench_return = benchmark_returns.get(day, None)

                panel_rows.append({
                    "event_id": event.get("event_id", "unknown"),
                    "symbol": symbol,
                    "event_date": str(event["event_date"]),
                    "adjusted_event_date": str(adj_date),
                    "event_type": event.get("event_type", "unknown"),
                    "industry": event.get("industry"),
                    "market_cap_group": event.get("market_cap_group"),
                    "date": str(day),
                    "relative_day": rel_day,
                    "return": stock_return if pd.notna(stock_return) else None,
                    "benchmark_return": float(bench_return) if pd.notna(bench_return) else None,
                    "window": "estimation",
                })

            # Event window
            for i in range(evt_start_idx, evt_end_idx + 1):
                day = all_trading_days[i]
                rel_day = i - event_idx

                price_row = symbol_prices[symbol_prices["date"] == day]
                if price_row.empty:
                    continue

                stock_return = price_row["return"].values[0]
                bench_return = benchmark_returns.get(day, None)

                panel_rows.append({
                    "event_id": event.get("event_id", "unknown"),
                    "symbol": symbol,
                    "event_date": str(event["event_date"]),
                    "adjusted_event_date": str(adj_date),
                    "event_type": event.get("event_type", "unknown"),
                    "industry": event.get("industry"),
                    "market_cap_group": event.get("market_cap_group"),
                    "date": str(day),
                    "relative_day": rel_day,
                    "return": stock_return if pd.notna(stock_return) else None,
                    "benchmark_return": float(bench_return) if pd.notna(bench_return) else None,
                    "window": "event",
                })

            panels.append({
                "event_id": event.get("event_id", "unknown"),
                "symbol": symbol,
                "event_date": str(event["event_date"]),
                "adjusted_event_date": str(adj_date),
                "event_type": event.get("event_type", "unknown"),
                "industry": event.get("industry"),
                "market_cap_group": event.get("market_cap_group"),
                "panel_data": panel_rows,
            })

        return panels, skipped
