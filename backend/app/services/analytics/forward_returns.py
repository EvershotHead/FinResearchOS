"""Forward returns calculator

Computes future returns for factor evaluation. These are used ONLY for evaluation,
never for factor computation (to avoid look-ahead bias).
"""
import pandas as pd
import numpy as np
from typing import Optional


class ForwardReturnCalculator:
    """Computes forward returns for factor evaluation"""

    def __init__(self, horizons: list[int] = None):
        """
        Args:
            horizons: List of forward return horizons in trading days
        """
        self.horizons = horizons or [1, 5, 10, 20]

    def compute(
        self,
        ohlcv: pd.DataFrame,
        horizons: Optional[list[int]] = None,
    ) -> pd.DataFrame:
        """
        Compute forward returns for all symbols.

        Args:
            ohlcv: DataFrame with columns [symbol, date, close]
            horizons: Override default horizons

        Returns:
            DataFrame with columns [symbol, date, forward_return_1d, forward_return_5d, ...]
        """
        h_list = horizons or self.horizons

        # Validate input
        required_cols = ["symbol", "date", "close"]
        missing_cols = [c for c in required_cols if c not in ohlcv.columns]
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")

        # Sort by symbol and date
        ohlcv = ohlcv.sort_values(["symbol", "date"]).reset_index(drop=True)

        # Compute forward returns for each horizon
        result = ohlcv[["symbol", "date"]].copy()

        for h in h_list:
            col_name = f"forward_return_{h}d"
            result[col_name] = ohlcv.groupby("symbol")["close"].transform(
                lambda x: x.shift(-h) / x - 1
            )

        return result

    def get_forward_return_columns(self, horizons: Optional[list[int]] = None) -> list[str]:
        """Get column names for forward returns"""
        h_list = horizons or self.horizons
        return [f"forward_return_{h}d" for h in h_list]
