"""Macro regime identification service"""
import numpy as np
import pandas as pd
from typing import Optional


class MacroRegimeService:
    """Identify macro economic regimes"""

    def classify_growth_inflation_regime(
        self,
        category_scores: pd.DataFrame,
        momentum_window: int = 3,
    ) -> pd.DataFrame:
        """
        Classify Growth-Inflation four quadrant regime.

        Args:
            category_scores: DataFrame with [date, category, score]
            momentum_window: Window for momentum calculation

        Returns:
            DataFrame with regime classifications
        """
        # Pivot scores
        pivot = category_scores.pivot_table(
            index="date",
            columns="category",
            values="score",
            aggfunc="mean",
        )

        result_rows = []
        prev_growth = None
        prev_inflation = None

        for date in sorted(pivot.index):
            row = pivot.loc[date]
            growth_score = row.get("growth")
            inflation_score = row.get("inflation")

            if np.isnan(growth_score) or np.isnan(inflation_score):
                result_rows.append({
                    "date": date,
                    "growth_inflation_regime": "unknown",
                    "growth_score": growth_score,
                    "inflation_score": inflation_score,
                    "growth_momentum": None,
                    "inflation_momentum": None,
                    "regime_confidence": 0.0,
                })
                continue

            # Calculate momentum (change over window)
            growth_momentum = None
            inflation_momentum = None

            if prev_growth is not None:
                growth_momentum = growth_score - prev_growth
            if prev_inflation is not None:
                inflation_momentum = inflation_score - prev_inflation

            # Classify regime
            regime = "unknown"
            confidence = 0.5

            if growth_momentum is not None and inflation_momentum is not None:
                if growth_momentum > 0 and inflation_momentum <= 0:
                    regime = "recovery"
                    confidence = min(1.0, abs(growth_momentum) / 10 + abs(inflation_momentum) / 10)
                elif growth_momentum > 0 and inflation_momentum > 0:
                    regime = "overheat"
                    confidence = min(1.0, abs(growth_momentum) / 10 + abs(inflation_momentum) / 10)
                elif growth_momentum <= 0 and inflation_momentum > 0:
                    regime = "stagflation"
                    confidence = min(1.0, abs(growth_momentum) / 10 + abs(inflation_momentum) / 10)
                elif growth_momentum <= 0 and inflation_momentum <= 0:
                    regime = "recession"
                    confidence = min(1.0, abs(growth_momentum) / 10 + abs(inflation_momentum) / 10)

            result_rows.append({
                "date": date,
                "growth_inflation_regime": regime,
                "growth_score": float(growth_score),
                "inflation_score": float(inflation_score),
                "growth_momentum": float(growth_momentum) if growth_momentum is not None else None,
                "inflation_momentum": float(inflation_momentum) if inflation_momentum is not None else None,
                "regime_confidence": float(confidence),
            })

            prev_growth = growth_score
            prev_inflation = inflation_score

        return pd.DataFrame(result_rows)

    def classify_credit_liquidity_regime(
        self,
        category_scores: pd.DataFrame,
        momentum_window: int = 3,
    ) -> pd.DataFrame:
        """
        Classify Credit-Liquidity regime.

        Args:
            category_scores: DataFrame with [date, category, score]
            momentum_window: Window for momentum calculation

        Returns:
            DataFrame with regime classifications
        """
        # Pivot scores
        pivot = category_scores.pivot_table(
            index="date",
            columns="category",
            values="score",
            aggfunc="mean",
        )

        result_rows = []
        prev_credit = None
        prev_liquidity = None

        for date in sorted(pivot.index):
            row = pivot.loc[date]
            credit_score = row.get("credit")
            liquidity_score = row.get("liquidity")

            if np.isnan(credit_score) or np.isnan(liquidity_score):
                result_rows.append({
                    "date": date,
                    "credit_liquidity_regime": "unknown",
                    "credit_score": credit_score,
                    "liquidity_score": liquidity_score,
                })
                continue

            # Calculate momentum
            credit_momentum = credit_score - prev_credit if prev_credit is not None else None
            liquidity_momentum = liquidity_score - prev_liquidity if prev_liquidity is not None else None

            # Classify regime
            regime = "unknown"

            if credit_momentum is not None and liquidity_momentum is not None:
                if credit_momentum > 0 and liquidity_momentum > 0:
                    regime = "credit_expansion_liquidity_easing"
                elif credit_momentum > 0 and liquidity_momentum <= 0:
                    regime = "credit_expansion_liquidity_tightening"
                elif credit_momentum <= 0 and liquidity_momentum > 0:
                    regime = "credit_contraction_liquidity_easing"
                elif credit_momentum <= 0 and liquidity_momentum <= 0:
                    regime = "credit_contraction_liquidity_tightening"

            result_rows.append({
                "date": date,
                "credit_liquidity_regime": regime,
                "credit_score": float(credit_score),
                "liquidity_score": float(liquidity_score),
                "credit_momentum": float(credit_momentum) if credit_momentum is not None else None,
                "liquidity_momentum": float(liquidity_momentum) if liquidity_momentum is not None else None,
            })

            prev_credit = credit_score
            prev_liquidity = liquidity_score

        return pd.DataFrame(result_rows)

    def classify_combined_regime(
        self,
        category_scores: pd.DataFrame,
        momentum_window: int = 3,
    ) -> pd.DataFrame:
        """
        Classify combined regime using both growth-inflation and credit-liquidity.

        Args:
            category_scores: DataFrame with [date, category, score]
            momentum_window: Window for momentum calculation

        Returns:
            DataFrame with combined regime classifications
        """
        gi_regime = self.classify_growth_inflation_regime(category_scores, momentum_window)
        cl_regime = self.classify_credit_liquidity_regime(category_scores, momentum_window)

        # Merge
        combined = gi_regime.merge(
            cl_regime[["date", "credit_liquidity_regime", "credit_score", "liquidity_score"]],
            on="date",
            how="outer",
        )

        return combined
