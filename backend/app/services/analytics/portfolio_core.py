"""Portfolio core services: weight validation, returns, NAV, drawdown."""
import numpy as np
import pandas as pd
from typing import Optional


class PortfolioCoreService:
    """Core portfolio calculation services."""

    def validate_weights(
        self,
        holdings: pd.DataFrame,
        normalize_weights: bool = True,
        allow_short: bool = False,
        min_weight: float = 0.0,
        max_weight: float = 1.0,
    ) -> tuple[pd.DataFrame, dict]:
        """
        Validate and optionally normalize portfolio weights.

        Returns:
            (validated_holdings, validation_result)
        """
        result = {
            "passed": True,
            "normalized": False,
            "weight_sum_before": 0.0,
            "weight_sum_after": 0.0,
            "warnings": [],
            "errors": [],
        }

        df = holdings.copy()

        # Ensure required columns
        if "symbol" not in df.columns or "weight" not in df.columns:
            result["passed"] = False
            result["errors"].append("Missing required columns: symbol, weight")
            return df, result

        # Convert weight to numeric
        df["weight"] = pd.to_numeric(df["weight"], errors="coerce")
        if df["weight"].isna().any():
            bad_rows = df[df["weight"].isna()]["symbol"].tolist()
            result["errors"].append(f"Non-numeric weights for: {bad_rows}")
            result["passed"] = False
            return df, result

        # Check for duplicates
        if df["symbol"].duplicated().any():
            dupes = df[df["symbol"].duplicated()]["symbol"].tolist()
            result["warnings"].append(f"Duplicate symbols found: {dupes}, keeping first occurrence")
            df = df.drop_duplicates(subset="symbol", keep="first")

        # Check negative weights
        if not allow_short and (df["weight"] < 0).any():
            neg_symbols = df[df["weight"] < 0]["symbol"].tolist()
            result["errors"].append(f"Negative weights not allowed: {neg_symbols}")
            result["passed"] = False
            return df, result

        # Check weight bounds
        if (df["weight"] > max_weight).any():
            over = df[df["weight"] > max_weight][["symbol", "weight"]].to_dict("records")
            result["warnings"].append(f"Assets exceed max_weight {max_weight}: {over}")

        if (df["weight"] < min_weight).any():
            under = df[df["weight"] < min_weight][["symbol", "weight"]].to_dict("records")
            result["warnings"].append(f"Assets below min_weight {min_weight}: {under}")

        weight_sum = df["weight"].sum()
        result["weight_sum_before"] = float(weight_sum)

        # Normalize if needed
        if normalize_weights and abs(weight_sum - 1.0) > 1e-6:
            df["weight"] = df["weight"] / weight_sum
            result["normalized"] = True
            result["warnings"].append(
                f"Weight sum was {weight_sum:.4f}, normalized to 1.0"
            )

        result["weight_sum_after"] = float(df["weight"].sum())

        # Ensure asset_name and asset_class columns exist
        if "asset_name" not in df.columns:
            df["asset_name"] = df["symbol"]
        if "asset_class" not in df.columns:
            df["asset_class"] = "other"

        return df, result

    def calculate_asset_returns(
        self,
        prices: pd.DataFrame,
        return_type: str = "simple",
    ) -> pd.DataFrame:
        """
        Calculate asset returns from prices.

        Args:
            prices: DataFrame with columns [symbol, date, close]
            return_type: 'simple' or 'log'

        Returns:
            DataFrame with columns [symbol, date, return]
        """
        df = prices.copy()
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values(["symbol", "date"])

        if return_type == "log":
            df["return"] = df.groupby("symbol")["close"].transform(
                lambda x: np.log(x / x.shift(1))
            )
        else:
            df["return"] = df.groupby("symbol")["close"].transform(
                lambda x: x.pct_change()
            )

        # Keep relevant columns
        result = df[["symbol", "date", "return"]].dropna(subset=["return"])

        # Merge back asset info if available
        if "asset_name" in df.columns:
            asset_info = df[["symbol", "asset_name"]].drop_duplicates()
            result = result.merge(asset_info, on="symbol", how="left")
        if "asset_class" in df.columns:
            asset_info = df[["symbol", "asset_class"]].drop_duplicates()
            result = result.merge(asset_info, on="symbol", how="left")

        return result

    def align_returns(
        self,
        returns: pd.DataFrame,
        method: str = "inner_join",
    ) -> pd.DataFrame:
        """
        Align returns across assets by date.

        Args:
            returns: DataFrame with [symbol, date, return]
            method: 'inner_join' or 'outer_join_ffill'

        Returns:
            Pivot DataFrame with dates as index, symbols as columns
        """
        pivot = returns.pivot_table(
            index="date",
            columns="symbol",
            values="return",
            aggfunc="first",
        )

        if method == "inner_join":
            pivot = pivot.dropna()
        elif method == "outer_join_ffill":
            pivot = pivot.ffill().dropna()

        return pivot

    def calculate_portfolio_returns(
        self,
        aligned_returns: pd.DataFrame,
        weights: pd.Series,
        rebalance_method: str = "fixed_weight_rebalanced",
    ) -> pd.Series:
        """
        Calculate portfolio returns.

        Args:
            aligned_returns: Pivot DataFrame [date x symbol]
            weights: Series with symbol -> weight mapping
            rebalance_method: 'fixed_weight_rebalanced' or 'buy_and_hold'

        Returns:
            Series of portfolio returns
        """
        # Align weights with available symbols
        common_symbols = [s for s in aligned_returns.columns if s in weights.index]
        if not common_symbols:
            raise ValueError("No common symbols between returns and weights")

        w = weights[common_symbols]
        # Renormalize weights
        w = w / w.sum()

        ret = aligned_returns[common_symbols]

        if rebalance_method == "fixed_weight_rebalanced":
            portfolio_ret = (ret * w).sum(axis=1)
        else:
            # Buy and hold: weights drift with returns
            portfolio_ret = pd.Series(index=ret.index, dtype=float)
            current_weights = w.copy()
            prev_nav = 1.0

            for i, (date, row) in enumerate(ret.iterrows()):
                # Portfolio return this period
                p_ret = (current_weights * row).sum()
                portfolio_ret.iloc[i] = p_ret

                # Update weights based on returns
                for sym in common_symbols:
                    current_weights[sym] *= (1 + row[sym])
                current_weights = current_weights / current_weights.sum()

        return portfolio_ret

    def calculate_nav(
        self,
        portfolio_returns: pd.Series,
        initial_nav: float = 1.0,
    ) -> pd.Series:
        """Calculate portfolio NAV from returns."""
        nav = initial_nav * (1 + portfolio_returns).cumprod()
        return nav

    def calculate_drawdown(
        self,
        nav: pd.Series,
    ) -> tuple[pd.DataFrame, dict]:
        """
        Calculate drawdown series and statistics.

        Returns:
            (drawdown_df, drawdown_stats)
        """
        running_max = nav.cummax()
        drawdown = (nav - running_max) / running_max

        max_dd = drawdown.min()
        max_dd_idx = drawdown.idxmin()

        # Find drawdown start (last peak before max drawdown)
        peak_nav = running_max.loc[:max_dd_idx]
        dd_start = peak_nav.idxmax()

        # Find recovery date (first date after max drawdown where nav recovers)
        peak_value = running_max.loc[dd_start]
        recovery_candidates = nav.loc[max_dd_idx:]
        recovered = recovery_candidates[recovery_candidates >= peak_value]
        recovery_date = recovered.index[0] if len(recovered) > 0 else None

        dd_duration = (max_dd_idx - dd_start).days if hasattr((max_dd_idx - dd_start), 'days') else 0

        drawdown_df = pd.DataFrame({
            "date": nav.index,
            "nav": nav.values,
            "drawdown": drawdown.values,
        })

        stats = {
            "max_drawdown": float(max_dd),
            "drawdown_start_date": str(dd_start.date()) if hasattr(dd_start, 'date') else str(dd_start),
            "drawdown_end_date": str(max_dd_idx.date()) if hasattr(max_dd_idx, 'date') else str(max_dd_idx),
            "recovery_date": str(recovery_date.date()) if recovery_date is not None and hasattr(recovery_date, 'date') else str(recovery_date) if recovery_date is not None else None,
            "drawdown_duration_days": int(dd_duration),
        }

        return drawdown_df, stats
