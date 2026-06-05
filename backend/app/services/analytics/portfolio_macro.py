"""Portfolio macro regime analysis."""
import numpy as np
import pandas as pd


class PortfolioMacroService:
    """Analyze portfolio performance under different macro regimes."""

    def analyze_by_regime(
        self,
        portfolio_returns: pd.DataFrame,
        macro_regime_series: pd.DataFrame,
    ) -> list[dict]:
        """
        Analyze portfolio performance by macro regime.

        Args:
            portfolio_returns: DataFrame with [date, return] or Series
            macro_regime_series: DataFrame with [date, growth_inflation_regime]

        Returns:
            List of regime performance dicts
        """
        # Ensure date alignment
        if isinstance(portfolio_returns, pd.Series):
            pr = portfolio_returns.reset_index()
            pr.columns = ["date", "return"]
        else:
            pr = portfolio_returns.copy()

        pr["date"] = pd.to_datetime(pr["date"])
        mr = macro_regime_series.copy()
        mr["date"] = pd.to_datetime(mr["date"])

        # Merge
        merged = pr.merge(mr[["date", "growth_inflation_regime"]], on="date", how="inner")

        if merged.empty:
            return []

        results = []
        for regime, group in merged.groupby("growth_inflation_regime"):
            returns = group["return"].dropna()
            if len(returns) < 2:
                continue

            # Calculate regime-specific drawdown
            nav = (1 + returns).cumprod()
            dd = (nav / nav.cummax() - 1).min()

            results.append({
                "regime": str(regime),
                "mean_return": round(float(returns.mean()), 6),
                "median_return": round(float(returns.median()), 6),
                "volatility": round(float(returns.std()), 6),
                "sharpe_like": round(float(returns.mean() / returns.std()), 4) if returns.std() > 0 else 0.0,
                "max_drawdown": round(float(dd), 6),
                "positive_ratio": round(float((returns > 0).mean()), 4),
                "n_obs": int(len(returns)),
            })

        return results

    def analyze_by_macro_score_bucket(
        self,
        portfolio_returns: pd.DataFrame,
        macro_score_series: pd.DataFrame,
    ) -> list[dict]:
        """
        Analyze portfolio performance by macro score buckets.

        Args:
            portfolio_returns: DataFrame with [date, return]
            macro_score_series: DataFrame with [date, macro_score]

        Returns:
            List of score bucket performance dicts
        """
        if isinstance(portfolio_returns, pd.Series):
            pr = portfolio_returns.reset_index()
            pr.columns = ["date", "return"]
        else:
            pr = portfolio_returns.copy()

        pr["date"] = pd.to_datetime(pr["date"])
        ms = macro_score_series.copy()
        ms["date"] = pd.to_datetime(ms["date"])

        merged = pr.merge(ms[["date", "macro_score"]], on="date", how="inner")
        if merged.empty:
            return []

        # Define buckets
        def score_bucket(score):
            if score < 30:
                return "low_score"
            elif score < 70:
                return "mid_score"
            else:
                return "high_score"

        merged["bucket"] = merged["macro_score"].apply(score_bucket)

        results = []
        for bucket, group in merged.groupby("bucket"):
            returns = group["return"].dropna()
            if len(returns) < 2:
                continue

            results.append({
                "score_bucket": str(bucket),
                "mean_return": round(float(returns.mean()), 6),
                "volatility": round(float(returns.std()), 6),
                "positive_ratio": round(float((returns > 0).mean()), 4),
                "n_obs": int(len(returns)),
            })

        return results

    def compare_with_rotation_signals(
        self,
        holdings: pd.DataFrame,
        rotation_signals: list[dict],
    ) -> list[dict]:
        """
        Compare portfolio weights with MacroLab rotation signals.

        Args:
            holdings: DataFrame with [symbol, weight, asset_class]
            rotation_signals: List of signal dicts from MacroLab

        Returns:
            List of comparison notes
        """
        signal_lookup = {s["asset_class"]: s for s in rotation_signals}
        comparisons = []

        for _, row in holdings.iterrows():
            asset_class = row.get("asset_class", "other")
            weight = float(row["weight"])
            signal = signal_lookup.get(asset_class)

            if signal is None:
                continue

            signal_type = signal.get("signal", "neutral")
            reason = signal.get("reason", "")

            note = None
            if signal_type == "negative" and weight > 0.2:
                note = f"当前组合{asset_class}权重较高({weight:.1%})，但MacroLab研究信号对该资产类别为{signal_type}。该信息仅作为组合暴露检查，不构成调仓建议。"
            elif signal_type == "positive" and weight < 0.05:
                note = f"当前组合{asset_class}权重较低({weight:.1%})，但MacroLab研究信号对该资产类别为{signal_type}。该信息仅作为组合暴露检查，不构成调仓建议。"

            if note:
                comparisons.append({
                    "asset_class": asset_class,
                    "weight": weight,
                    "signal": signal_type,
                    "note": note,
                })

        return comparisons
