"""Macro scoring service"""
import numpy as np
import pandas as pd
from typing import Optional


class MacroScoreService:
    """Calculate macro scores"""

    # Default weights for macro score
    DEFAULT_WEIGHTS = {
        "growth": 0.25,
        "inflation": 0.20,
        "liquidity": 0.20,
        "credit": 0.20,
        "interest_rate": 0.10,
        "external": 0.05,
    }

    def calculate_category_scores(
        self,
        transformed: pd.DataFrame,
        metadata: pd.DataFrame,
        method: str = "percentile",
    ) -> pd.DataFrame:
        """
        Calculate category scores from transformed indicators.

        Args:
            transformed: DataFrame with transformed indicator values
            metadata: DataFrame with indicator metadata (indicator_code, category, direction)
            method: Scoring method ('percentile' or 'zscore')

        Returns:
            DataFrame with columns [date, category, score, n_indicators]
        """
        # Merge with metadata to get category and direction
        # Use suffixes to avoid column conflicts
        meta_cols = ["indicator_code", "category", "direction"]
        if "category" in transformed.columns:
            # Drop category from transformed to avoid conflict
            transformed_clean = transformed.drop(columns=["category"], errors="ignore")
        else:
            transformed_clean = transformed

        merged = transformed_clean.merge(
            metadata[meta_cols],
            on="indicator_code",
            how="left",
        )
        merged["direction"] = merged["direction"].fillna("neutral")
        merged["category"] = merged["category"].fillna("other")

        # Calculate individual indicator scores
        if method == "percentile":
            merged["indicator_score"] = merged.apply(
                lambda row: self._percentile_score(row.get("percentile_rank", 0.5), row["direction"]),
                axis=1,
            )
        else:  # zscore
            merged["indicator_score"] = merged.apply(
                lambda row: self._zscore_score(row.get("zscore", 0), row["direction"]),
                axis=1,
            )

        # Aggregate by category and date
        category_scores = []
        for (date, category), group in merged.groupby(["date", "category"]):
            scores = group["indicator_score"].dropna()
            if len(scores) > 0:
                category_scores.append({
                    "date": date,
                    "category": category,
                    "score": float(scores.mean()),
                    "n_indicators": len(scores),
                })

        return pd.DataFrame(category_scores)

    def calculate_macro_score(
        self,
        category_scores: pd.DataFrame,
        weights: Optional[dict[str, float]] = None,
    ) -> pd.DataFrame:
        """
        Calculate overall macro score from category scores.

        Args:
            category_scores: DataFrame with [date, category, score]
            weights: Optional category weights

        Returns:
            DataFrame with macro scores over time
        """
        if weights is None:
            weights = self.DEFAULT_WEIGHTS

        # Pivot category scores
        pivot = category_scores.pivot_table(
            index="date",
            columns="category",
            values="score",
            aggfunc="mean",
        )

        # Calculate weighted macro score
        result_rows = []
        for date in pivot.index:
            row = pivot.loc[date]
            total_weight = 0
            weighted_sum = 0
            category_details = {}

            for category, weight in weights.items():
                if category in row and not np.isnan(row[category]):
                    weighted_sum += row[category] * weight
                    total_weight += weight
                    category_details[category] = float(row[category])

            if total_weight > 0:
                macro_score = weighted_sum / total_weight
            else:
                macro_score = 50.0  # Neutral

            # Calculate data coverage
            available_categories = sum(1 for c in weights if c in row and not np.isnan(row[c]))
            data_coverage = available_categories / len(weights)

            result_rows.append({
                "date": date,
                "macro_score": float(macro_score),
                "growth_score": category_details.get("growth"),
                "inflation_score": category_details.get("inflation"),
                "liquidity_score": category_details.get("liquidity"),
                "credit_score": category_details.get("credit"),
                "interest_rate_score": category_details.get("interest_rate"),
                "external_score": category_details.get("external"),
                "data_coverage": float(data_coverage),
            })

        return pd.DataFrame(result_rows)

    def _percentile_score(self, percentile: float, direction: str) -> float:
        """Convert percentile to 0-100 score based on direction."""
        if direction == "positive":
            return percentile * 100
        elif direction == "negative":
            return (1 - percentile) * 100
        else:  # neutral
            # Peak at 50th percentile
            return 100 - abs(percentile - 0.5) * 200

    def _zscore_score(self, zscore: float, direction: str) -> float:
        """Convert z-score to 0-100 score based on direction."""
        if direction == "positive":
            # Map z-score to 0-100 using sigmoid-like mapping
            return 50 + 25 * np.tanh(zscore / 2)
        elif direction == "negative":
            return 50 - 25 * np.tanh(zscore / 2)
        else:  # neutral
            return 50 - 25 * abs(np.tanh(zscore / 2))
