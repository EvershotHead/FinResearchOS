"""Macro indicator transformation service"""
import numpy as np
import pandas as pd
from typing import Optional


class MacroTransformService:
    """Transform macro indicators"""

    def transform(
        self,
        indicators: pd.DataFrame,
        transforms: list[str],
        rolling_window: int = 36,
    ) -> pd.DataFrame:
        """
        Apply transformations to macro indicators.

        Args:
            indicators: DataFrame with columns [indicator_code, date, value]
            transforms: List of transform names
            rolling_window: Window for rolling calculations

        Returns:
            DataFrame with transformed values
        """
        result = indicators.copy()
        result["date"] = pd.to_datetime(result["date"])
        result = result.sort_values(["indicator_code", "date"])

        for indicator_code, group in result.groupby("indicator_code"):
            idx = group.index
            values = group["value"]

            for t in transforms:
                col_name = t
                if t == "diff":
                    result.loc[idx, col_name] = values.diff()
                elif t == "pct_change":
                    result.loc[idx, col_name] = values.pct_change()
                elif t == "yoy":
                    result.loc[idx, col_name] = values.pct_change(12)
                elif t == "mom":
                    result.loc[idx, col_name] = values.pct_change(1)
                elif t == "rolling_mean":
                    result.loc[idx, col_name] = values.rolling(rolling_window, min_periods=1).mean()
                elif t == "rolling_std":
                    result.loc[idx, col_name] = values.rolling(rolling_window, min_periods=1).std()
                elif t == "zscore":
                    result.loc[idx, col_name] = self._full_sample_zscore(values)
                elif t == "rolling_zscore":
                    result.loc[idx, col_name] = self._rolling_zscore(values, rolling_window)
                elif t == "percentile_rank":
                    result.loc[idx, col_name] = self._expanding_percentile(values)
                elif t == "level":
                    result.loc[idx, col_name] = values

        return result

    def _full_sample_zscore(self, series: pd.Series) -> pd.Series:
        """Calculate z-score using full sample statistics."""
        mean = series.mean()
        std = series.std()
        if std == 0 or np.isnan(std):
            return pd.Series(0, index=series.index)
        return (series - mean) / std

    def _rolling_zscore(self, series: pd.Series, window: int = 36) -> pd.Series:
        """Calculate rolling z-score."""
        rolling_mean = series.rolling(window, min_periods=max(1, window // 2)).mean()
        rolling_std = series.rolling(window, min_periods=max(1, window // 2)).std()
        rolling_std = rolling_std.replace(0, np.nan)
        return (series - rolling_mean) / rolling_std

    def _expanding_percentile(self, series: pd.Series) -> pd.Series:
        """Calculate expanding percentile rank (no future data)."""
        result = pd.Series(index=series.index, dtype=float)
        for i in range(len(series)):
            historical = series.iloc[:i + 1]
            result.iloc[i] = (historical <= series.iloc[i]).mean()
        return result

    def calculate_yoy(self, series: pd.Series, periods: int = 12) -> pd.Series:
        """Calculate year-over-year change."""
        return series.pct_change(periods)

    def calculate_mom(self, series: pd.Series) -> pd.Series:
        """Calculate month-over-month change."""
        return series.pct_change(1)

    def calculate_diff(self, series: pd.Series) -> pd.Series:
        """Calculate first difference."""
        return series.diff()

    def calculate_rolling_zscore(self, series: pd.Series, window: int = 36) -> pd.Series:
        """Calculate rolling z-score."""
        return self._rolling_zscore(series, window)

    def calculate_expanding_percentile(self, series: pd.Series) -> pd.Series:
        """Calculate expanding percentile rank."""
        return self._expanding_percentile(series)
