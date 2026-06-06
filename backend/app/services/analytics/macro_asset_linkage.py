"""Macro-asset linkage analysis service"""
import numpy as np
import pandas as pd
from typing import Optional


class MacroAssetLinkageService:
    """Analyze linkage between macro indicators and asset returns"""

    def calculate_asset_returns(
        self,
        asset_prices: pd.DataFrame,
        horizons: list[int],
    ) -> pd.DataFrame:
        """
        Calculate asset returns for different horizons.

        Args:
            asset_prices: DataFrame with [asset_code, date, close]
            horizons: List of horizons in months

        Returns:
            DataFrame with asset returns
        """
        result = asset_prices.copy()
        result["date"] = pd.to_datetime(result["date"])
        result = result.sort_values(["asset_code", "date"])

        for horizon in horizons:
            col_name = f"return_{horizon}m"
            result[col_name] = result.groupby("asset_code")["close"].pct_change(horizon)

        return result

    def calculate_correlations(
        self,
        macro_features: pd.DataFrame,
        asset_returns: pd.DataFrame,
        method: str = "pearson",
        rolling_window: int = 36,
    ) -> list[dict]:
        """
        Calculate correlations between macro indicators and asset returns.

        Args:
            macro_features: DataFrame with macro indicators
            asset_returns: DataFrame with asset returns
            method: Correlation method ('pearson' or 'spearman')
            rolling_window: Window for rolling correlation

        Returns:
            List of correlation results
        """
        results = []

        # Get return columns
        return_cols = [c for c in asset_returns.columns if c.startswith("return_")]
        if not return_cols:
            return results

        # Pivot asset returns
        asset_pivot = asset_returns.pivot_table(
            index="date",
            columns="asset_code",
            values=return_cols,
            aggfunc="first",
        )

        # Get indicator columns (non-date, non-indicator_code)
        indicator_cols = [c for c in macro_features.columns if c not in ["date", "indicator_code", "indicator_name", "frequency", "category", "source", "value"]]

        for indicator_code, group in macro_features.groupby("indicator_code"):
            indicator_data = group.set_index("date").sort_index()

            for return_col in return_cols:
                for asset_code in asset_returns["asset_code"].unique():
                    if (return_col, asset_code) not in asset_pivot.columns:
                        continue

                    # Align data
                    aligned = pd.DataFrame({
                        "indicator": indicator_data.get("value"),
                        "asset_return": asset_pivot[(return_col, asset_code)],
                    }).dropna()

                    if len(aligned) < 12:
                        continue

                    # A correlation is undefined when either series is constant
                    # (zero variance). Skip those to avoid spurious NaN results
                    # and numpy "invalid value encountered in divide" warnings.
                    if aligned["indicator"].std() == 0 or aligned["asset_return"].std() == 0:
                        continue

                    # Calculate correlation
                    if method == "pearson":
                        corr = aligned["indicator"].corr(aligned["asset_return"])
                    else:
                        corr = aligned["indicator"].corr(aligned["asset_return"], method="spearman")

                    horizon = return_col.replace("return_", "")

                    results.append({
                        "indicator_code": indicator_code,
                        "asset_code": asset_code,
                        "horizon": horizon,
                        "correlation": float(corr) if not np.isnan(corr) else None,
                        "n_obs": len(aligned),
                    })

        return results

    def analyze_asset_performance_by_regime(
        self,
        asset_returns: pd.DataFrame,
        regimes: pd.DataFrame,
    ) -> list[dict]:
        """
        Analyze asset performance under different macro regimes.

        Args:
            asset_returns: DataFrame with asset returns
            regimes: DataFrame with regime classifications

        Returns:
            List of performance statistics by regime
        """
        # Merge returns with regimes
        merged = asset_returns.merge(
            regimes[["date", "growth_inflation_regime"]],
            on="date",
            how="inner",
        )

        results = []
        return_col = "return_1m"

        if return_col not in merged.columns:
            return results

        for (regime, asset_code), group in merged.groupby(["growth_inflation_regime", "asset_code"]):
            returns = group[return_col].dropna()
            if len(returns) < 3:
                continue

            results.append({
                "regime": regime,
                "asset_code": asset_code,
                "asset_name": group["asset_name"].iloc[0] if "asset_name" in group.columns else asset_code,
                "asset_class": group["asset_class"].iloc[0] if "asset_class" in group.columns else "unknown",
                "mean_return_1m": float(returns.mean()),
                "median_return_1m": float(returns.median()),
                "volatility_1m": float(returns.std()),
                "positive_ratio": float((returns > 0).mean()),
                "n_obs": len(returns),
            })

        return results
