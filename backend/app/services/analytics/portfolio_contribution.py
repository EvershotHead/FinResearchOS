"""Portfolio risk and return contribution analysis."""
import numpy as np
import pandas as pd


class PortfolioContributionService:
    """Calculate risk and return contributions."""

    def calculate_risk_contributions(
        self,
        weights: pd.Series,
        cov_matrix: pd.DataFrame,
        asset_info: pd.DataFrame = None,
    ) -> list[dict]:
        """
        Calculate volatility risk contribution for each asset.

        Args:
            weights: Series with symbol -> weight
            cov_matrix: Annualized covariance matrix
            asset_info: DataFrame with symbol, asset_name, asset_class

        Returns:
            List of risk contribution dicts
        """
        # Align
        common = [s for s in weights.index if s in cov_matrix.columns]
        w = weights[common].values
        cov = cov_matrix.loc[common, common].values

        # Portfolio volatility
        port_var = w @ cov @ w
        port_vol = np.sqrt(port_var)

        if port_vol == 0:
            return []

        # Marginal risk contribution
        mrc = (cov @ w) / port_vol

        # Absolute risk contribution
        rc = w * mrc

        # Percentage risk contribution
        rc_pct = rc / port_vol

        results = []
        for i, sym in enumerate(common):
            entry = {
                "symbol": sym,
                "asset_name": sym,
                "asset_class": "other",
                "weight": float(w[i]),
                "marginal_risk_contribution": float(mrc[i]),
                "risk_contribution": float(rc[i]),
                "risk_contribution_pct": float(rc_pct[i]),
            }
            if asset_info is not None:
                info = asset_info[asset_info["symbol"] == sym]
                if not info.empty:
                    entry["asset_name"] = info.iloc[0].get("asset_name", sym)
                    entry["asset_class"] = info.iloc[0].get("asset_class", "other")
            results.append(entry)

        return results

    def calculate_return_contributions(
        self,
        aligned_returns: pd.DataFrame,
        weights: pd.Series,
        asset_info: pd.DataFrame = None,
    ) -> list[dict]:
        """
        Calculate cumulative return contribution for each asset.

        Args:
            aligned_returns: Pivot DataFrame [date x symbol]
            weights: Series with symbol -> weight
            asset_info: DataFrame with symbol, asset_name, asset_class

        Returns:
            List of return contribution dicts
        """
        common = [s for s in weights.index if s in aligned_returns.columns]
        w = weights[common]
        ret = aligned_returns[common]

        # Weighted returns per period
        weighted_ret = ret * w

        # Cumulative contribution
        cum_contrib = weighted_ret.sum()

        # Total portfolio return
        total_port_return = (1 + (weighted_ret.sum(axis=1))).prod() - 1

        results = []
        for sym in common:
            contrib = float(cum_contrib[sym])
            pct = contrib / total_port_return if total_port_return != 0 else 0.0

            entry = {
                "symbol": sym,
                "asset_name": sym,
                "asset_class": "other",
                "weight": float(w[sym]),
                "total_return_contribution": round(contrib, 6),
                "return_contribution_pct": round(pct, 4),
            }
            if asset_info is not None:
                info = asset_info[asset_info["symbol"] == sym]
                if not info.empty:
                    entry["asset_name"] = info.iloc[0].get("asset_name", sym)
                    entry["asset_class"] = info.iloc[0].get("asset_class", "other")
            results.append(entry)

        return results

    def calculate_asset_class_contributions(
        self,
        holdings: pd.DataFrame,
        risk_contributions: list[dict],
        return_contributions: list[dict],
    ) -> list[dict]:
        """Aggregate contributions by asset class."""
        # Build lookup
        rc_lookup = {r["symbol"]: r for r in risk_contributions}
        ret_lookup = {r["symbol"]: r for r in return_contributions}

        class_data = {}
        for _, row in holdings.iterrows():
            cls = row.get("asset_class", "other")
            sym = row["symbol"]
            w = float(row["weight"])

            if cls not in class_data:
                class_data[cls] = {"weight": 0, "risk_contrib": 0, "return_contrib": 0}

            class_data[cls]["weight"] += w
            class_data[cls]["risk_contrib"] += rc_lookup.get(sym, {}).get("risk_contribution", 0)
            class_data[cls]["return_contrib"] += ret_lookup.get(sym, {}).get("total_return_contribution", 0)

        results = []
        for cls, data in class_data.items():
            results.append({
                "asset_class": cls,
                "class_weight": round(data["weight"], 4),
                "class_risk_contribution": round(data["risk_contrib"], 6),
                "class_return_contribution": round(data["return_contrib"], 6),
            })

        return results
