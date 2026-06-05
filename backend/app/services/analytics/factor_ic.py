"""IC (Information Coefficient) and Rank IC analysis

Computes correlation between factor values and forward returns.
"""
import numpy as np
import pandas as pd
from dataclasses import dataclass, field
from typing import Optional
from scipy import stats


@dataclass
class ICSummary:
    """Summary statistics for IC analysis"""
    factor_name: str
    horizon: str
    ic_mean: float
    ic_std: float
    ic_ir: float  # IC / IC_std
    ic_t_stat: float
    ic_positive_ratio: float
    ic_skew: float
    ic_kurtosis: float
    rank_ic_mean: float
    rank_ic_std: float
    rank_ic_ir: float
    rank_ic_t_stat: float
    rank_ic_positive_ratio: float
    n_dates: int
    n_observations: int

    def to_dict(self) -> dict:
        return {
            "factor_name": self.factor_name,
            "horizon": self.horizon,
            "ic_mean": round(self.ic_mean, 6),
            "ic_std": round(self.ic_std, 6),
            "ic_ir": round(self.ic_ir, 4),
            "ic_t_stat": round(self.ic_t_stat, 4),
            "ic_positive_ratio": round(self.ic_positive_ratio, 4),
            "ic_skew": round(self.ic_skew, 4),
            "ic_kurtosis": round(self.ic_kurtosis, 4),
            "rank_ic_mean": round(self.rank_ic_mean, 6),
            "rank_ic_std": round(self.rank_ic_std, 6),
            "rank_ic_ir": round(self.rank_ic_ir, 4),
            "rank_ic_t_stat": round(self.rank_ic_t_stat, 4),
            "rank_ic_positive_ratio": round(self.rank_ic_positive_ratio, 4),
            "n_dates": self.n_dates,
            "n_observations": self.n_observations,
        }


@dataclass
class ICResult:
    """Complete IC analysis result"""
    summaries: list[ICSummary]
    ic_series: pd.DataFrame  # [date, factor_name, horizon, ic, rank_ic]
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "summaries": [s.to_dict() for s in self.summaries],
            "ic_series": self.ic_series.to_dict(orient="records") if not self.ic_series.empty else [],
            "warnings": self.warnings,
        }


class ICAnalyzer:
    """Analyzes Information Coefficient between factors and forward returns"""

    def __init__(self, min_cross_section: int = 5):
        """
        Args:
            min_cross_section: Minimum number of observations per date for IC calculation
        """
        self.min_cross_section = min_cross_section

    def analyze(
        self,
        factor_df: pd.DataFrame,
        forward_returns: pd.DataFrame,
        horizons: list[int],
    ) -> ICResult:
        """
        Perform IC analysis for all factors and horizons.

        Args:
            factor_df: DataFrame with columns [symbol, date, factor_name, factor_value]
            forward_returns: DataFrame with columns [symbol, date, forward_return_Xd]
            horizons: List of horizons to analyze

        Returns:
            ICResult with summaries and time series
        """
        summaries = []
        all_ic_series = []
        warnings = []

        # Get unique factors
        factors = factor_df["factor_name"].unique()

        for factor_name in factors:
            factor_data = factor_df[factor_df["factor_name"] == factor_name].copy()

            for horizon in horizons:
                fr_col = f"forward_return_{horizon}d"
                if fr_col not in forward_returns.columns:
                    warnings.append(f"Forward return column {fr_col} not found")
                    continue

                # Merge factor with forward returns
                merged = factor_data.merge(
                    forward_returns[["symbol", "date", fr_col]],
                    on=["symbol", "date"],
                    how="inner",
                )

                # Drop NaN
                merged = merged.dropna(subset=["factor_value", fr_col])

                if merged.empty:
                    warnings.append(f"No data for {factor_name} with horizon {horizon}")
                    continue

                # Compute IC by date
                ic_by_date = []
                for date, group in merged.groupby("date"):
                    if len(group) < self.min_cross_section:
                        continue

                    factor_vals = group["factor_value"].values
                    returns = group[fr_col].values

                    # Pearson IC
                    if np.std(factor_vals) > 0 and np.std(returns) > 0:
                        ic = np.corrcoef(factor_vals, returns)[0, 1]
                    else:
                        ic = np.nan

                    # Spearman Rank IC
                    try:
                        rank_ic, _ = stats.spearmanr(factor_vals, returns)
                    except Exception:
                        rank_ic = np.nan

                    ic_by_date.append({
                        "date": date,
                        "factor_name": factor_name,
                        "horizon": f"{horizon}d",
                        "ic": ic,
                        "rank_ic": rank_ic,
                        "n_stocks": len(group),
                    })

                if not ic_by_date:
                    warnings.append(f"No valid IC calculations for {factor_name} with horizon {horizon}")
                    continue

                ic_df = pd.DataFrame(ic_by_date)
                all_ic_series.append(ic_df)

                # Compute summary statistics
                valid_ic = ic_df["ic"].dropna()
                valid_rank_ic = ic_df["rank_ic"].dropna()

                if len(valid_ic) == 0:
                    continue

                ic_mean = valid_ic.mean()
                ic_std = valid_ic.std()
                ic_ir = ic_mean / ic_std if ic_std > 0 else 0
                ic_t_stat = ic_mean / (ic_std / np.sqrt(len(valid_ic))) if ic_std > 0 else 0

                rank_ic_mean = valid_rank_ic.mean()
                rank_ic_std = valid_rank_ic.std()
                rank_ic_ir = rank_ic_mean / rank_ic_std if rank_ic_std > 0 else 0
                rank_ic_t_stat = rank_ic_mean / (rank_ic_std / np.sqrt(len(valid_rank_ic))) if rank_ic_std > 0 else 0

                summary = ICSummary(
                    factor_name=factor_name,
                    horizon=f"{horizon}d",
                    ic_mean=ic_mean,
                    ic_std=ic_std,
                    ic_ir=ic_ir,
                    ic_t_stat=ic_t_stat,
                    ic_positive_ratio=(valid_ic > 0).mean(),
                    ic_skew=float(stats.skew(valid_ic)),
                    ic_kurtosis=float(stats.kurtosis(valid_ic)),
                    rank_ic_mean=rank_ic_mean,
                    rank_ic_std=rank_ic_std,
                    rank_ic_ir=rank_ic_ir,
                    rank_ic_t_stat=rank_ic_t_stat,
                    rank_ic_positive_ratio=(valid_rank_ic > 0).mean(),
                    n_dates=len(ic_df),
                    n_observations=int(ic_df["n_stocks"].sum()),
                )
                summaries.append(summary)

        # Combine IC series
        if all_ic_series:
            combined_series = pd.concat(all_ic_series, ignore_index=True)
        else:
            combined_series = pd.DataFrame(columns=["date", "factor_name", "horizon", "ic", "rank_ic", "n_stocks"])

        return ICResult(
            summaries=summaries,
            ic_series=combined_series,
            warnings=warnings,
        )
