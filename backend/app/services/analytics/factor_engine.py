"""Factor computation engine

Computes factor values from OHLCV data. All computations use only data up to time t
to avoid look-ahead bias.
"""
import numpy as np
import pandas as pd
from typing import Optional

from .factor_definitions import FACTOR_REGISTRY, FactorDefinition


class FactorEngine:
    """Computes factors from OHLCV data"""

    def __init__(self):
        self.registry = FACTOR_REGISTRY

    def compute_factors(
        self,
        ohlcv: pd.DataFrame,
        factor_names: list[str],
    ) -> pd.DataFrame:
        """
        Compute specified factors for all symbols.

        Args:
            ohlcv: DataFrame with columns [symbol, date, open, high, low, close, volume, amount, turnover]
                   Must be sorted by symbol and date.
            factor_names: List of factor names to compute

        Returns:
            DataFrame with columns [symbol, date, factor_name, factor_value]
        """
        # Validate input
        required_cols = ["symbol", "date", "close"]
        missing_cols = [c for c in required_cols if c not in ohlcv.columns]
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")

        # Validate factor names
        invalid_factors = [f for f in factor_names if f not in self.registry]
        if invalid_factors:
            raise ValueError(f"Unknown factors: {invalid_factors}")

        # Sort by symbol and date
        ohlcv = ohlcv.sort_values(["symbol", "date"]).reset_index(drop=True)

        # Compute daily returns (needed for some factors)
        ohlcv = ohlcv.copy()
        ohlcv["daily_return"] = ohlcv.groupby("symbol")["close"].pct_change()

        # Compute each factor
        results = []
        for factor_name in factor_names:
            factor_def = self.registry[factor_name]
            factor_values = self._compute_single_factor(ohlcv, factor_def)
            results.append(factor_values)

        # Combine results
        if not results:
            return pd.DataFrame(columns=["symbol", "date", "factor_name", "factor_value"])

        combined = pd.concat(results, ignore_index=True)
        return combined

    def _compute_single_factor(
        self,
        ohlcv: pd.DataFrame,
        factor_def: FactorDefinition,
    ) -> pd.DataFrame:
        """Compute a single factor for all symbols"""
        compute_fn = getattr(self, f"_compute_{factor_def.name}", None)

        if compute_fn is not None:
            # Use dedicated computation method
            values = compute_fn(ohlcv)
        else:
            # Fall back to generic computation
            values = self._compute_generic(ohlcv, factor_def)

        # Create result DataFrame
        result = pd.DataFrame({
            "symbol": ohlcv["symbol"],
            "date": ohlcv["date"],
            "factor_name": factor_def.name,
            "factor_value": values,
        })

        # Drop NaN values
        result = result.dropna(subset=["factor_value"])

        return result

    def _compute_generic(
        self,
        ohlcv: pd.DataFrame,
        factor_def: FactorDefinition,
    ) -> pd.Series:
        """Generic factor computation using rolling windows"""
        window = factor_def.window or 20

        if factor_def.name.startswith("momentum_"):
            period = int(factor_def.name.split("_")[1])
            return ohlcv.groupby("symbol")["close"].transform(
                lambda x: x / x.shift(period) - 1
            )

        elif factor_def.name.startswith("reversal_"):
            period = int(factor_def.name.split("_")[1])
            return -1 * ohlcv.groupby("symbol")["close"].transform(
                lambda x: x / x.shift(period) - 1
            )

        elif factor_def.name.startswith("volatility_"):
            period = int(factor_def.name.split("_")[1])
            return ohlcv.groupby("symbol")["daily_return"].transform(
                lambda x: x.rolling(window=period, min_periods=period).std()
            )

        elif factor_def.name == "ma_gap_20":
            return ohlcv.groupby("symbol")["close"].transform(
                lambda x: x / x.rolling(window=20, min_periods=20).mean() - 1
            )

        elif factor_def.name == "ma_gap_60":
            return ohlcv.groupby("symbol")["close"].transform(
                lambda x: x / x.rolling(window=60, min_periods=60).mean() - 1
            )

        else:
            raise ValueError(f"No computation method for factor: {factor_def.name}")

    # ============================================================
    # Dedicated factor computation methods
    # ============================================================

    def _compute_momentum_20(self, ohlcv: pd.DataFrame) -> pd.Series:
        """Compute 20-day momentum: close[t] / close[t-20] - 1"""
        return ohlcv.groupby("symbol")["close"].transform(
            lambda x: x / x.shift(20) - 1
        )

    def _compute_momentum_60(self, ohlcv: pd.DataFrame) -> pd.Series:
        """Compute 60-day momentum: close[t] / close[t-60] - 1"""
        return ohlcv.groupby("symbol")["close"].transform(
            lambda x: x / x.shift(60) - 1
        )

    def _compute_momentum_120(self, ohlcv: pd.DataFrame) -> pd.Series:
        """Compute 120-day momentum: close[t] / close[t-120] - 1"""
        return ohlcv.groupby("symbol")["close"].transform(
            lambda x: x / x.shift(120) - 1
        )

    def _compute_reversal_5(self, ohlcv: pd.DataFrame) -> pd.Series:
        """Compute 5-day reversal: -1 * (close[t] / close[t-5] - 1)"""
        return -1 * ohlcv.groupby("symbol")["close"].transform(
            lambda x: x / x.shift(5) - 1
        )

    def _compute_reversal_20(self, ohlcv: pd.DataFrame) -> pd.Series:
        """Compute 20-day reversal: -1 * (close[t] / close[t-20] - 1)"""
        return -1 * ohlcv.groupby("symbol")["close"].transform(
            lambda x: x / x.shift(20) - 1
        )

    def _compute_volatility_20(self, ohlcv: pd.DataFrame) -> pd.Series:
        """Compute 20-day volatility: std(daily_return, 20)"""
        return ohlcv.groupby("symbol")["daily_return"].transform(
            lambda x: x.rolling(window=20, min_periods=20).std()
        )

    def _compute_volatility_60(self, ohlcv: pd.DataFrame) -> pd.Series:
        """Compute 60-day volatility: std(daily_return, 60)"""
        return ohlcv.groupby("symbol")["daily_return"].transform(
            lambda x: x.rolling(window=60, min_periods=60).std()
        )

    def _compute_turnover_proxy(self, ohlcv: pd.DataFrame) -> pd.Series:
        """Compute turnover proxy: rolling mean of turnover/amount/volume over 20 days"""
        # Priority: turnover > amount > volume
        if "turnover" in ohlcv.columns and ohlcv["turnover"].notna().any():
            col = "turnover"
            self._turnover_fallback = "turnover"
        elif "amount" in ohlcv.columns:
            col = "amount"
            self._turnover_fallback = "amount"
        else:
            col = "volume"
            self._turnover_fallback = "volume"

        return ohlcv.groupby("symbol")[col].transform(
            lambda x: x.rolling(window=20, min_periods=20).mean()
        )

    def _compute_amihud_illiquidity(self, ohlcv: pd.DataFrame) -> pd.Series:
        """Compute Amihud illiquidity: mean(|return| / amount, 20)"""
        # Use amount if available, otherwise volume
        if "amount" in ohlcv.columns:
            denom_col = "amount"
        else:
            denom_col = "volume"

        # Avoid division by zero
        ohlcv = ohlcv.copy()
        ohlcv["abs_return"] = ohlcv["daily_return"].abs()
        ohlcv["amihud_daily"] = ohlcv["abs_return"] / ohlcv[denom_col].replace(0, np.nan)

        return ohlcv.groupby("symbol")["amihud_daily"].transform(
            lambda x: x.rolling(window=20, min_periods=20).mean()
        )

    def _compute_volume_momentum_20(self, ohlcv: pd.DataFrame) -> pd.Series:
        """Compute volume momentum: mean(volume, 20) / mean(volume[t-39:t-20], 20) - 1"""
        def _vol_mom(x):
            recent = x.rolling(window=20, min_periods=20).mean()
            lagged = x.shift(20).rolling(window=20, min_periods=20).mean()
            return recent / lagged - 1

        return ohlcv.groupby("symbol")["volume"].transform(_vol_mom)

    def _compute_ma_gap_20(self, ohlcv: pd.DataFrame) -> pd.Series:
        """Compute MA gap 20: close / mean(close, 20) - 1"""
        return ohlcv.groupby("symbol")["close"].transform(
            lambda x: x / x.rolling(window=20, min_periods=20).mean() - 1
        )

    def _compute_ma_gap_60(self, ohlcv: pd.DataFrame) -> pd.Series:
        """Compute MA gap 60: close / mean(close, 60) - 1"""
        return ohlcv.groupby("symbol")["close"].transform(
            lambda x: x / x.rolling(window=60, min_periods=60).mean() - 1
        )
