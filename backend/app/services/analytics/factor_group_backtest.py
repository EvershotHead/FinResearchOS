"""Group backtest for factor analysis

Groups stocks by factor values and computes group returns.
"""
import numpy as np
import pandas as pd
from dataclasses import dataclass, field
from typing import Literal, Optional


@dataclass
class GroupReturn:
    """Return statistics for a single group"""
    group_id: int
    mean_return: float
    cumulative_return: float
    annualized_return: float
    annualized_volatility: float
    sharpe: float
    max_drawdown: float
    win_rate: float

    def to_dict(self) -> dict:
        return {
            "group_id": self.group_id,
            "mean_return": round(self.mean_return, 6),
            "cumulative_return": round(self.cumulative_return, 4),
            "annualized_return": round(self.annualized_return, 4),
            "annualized_volatility": round(self.annualized_volatility, 4),
            "sharpe": round(self.sharpe, 4),
            "max_drawdown": round(self.max_drawdown, 4),
            "win_rate": round(self.win_rate, 4),
        }


@dataclass
class LongShortResult:
    """Long-short portfolio result"""
    annualized_return: float
    annualized_volatility: float
    sharpe: float
    max_drawdown: float
    win_rate: float
    total_return: float
    nav_series: pd.DataFrame  # [date, nav]

    def to_dict(self) -> dict:
        return {
            "annualized_return": round(self.annualized_return, 4),
            "annualized_volatility": round(self.annualized_volatility, 4),
            "sharpe": round(self.sharpe, 4),
            "max_drawdown": round(self.max_drawdown, 4),
            "win_rate": round(self.win_rate, 4),
            "total_return": round(self.total_return, 4),
        }


@dataclass
class GroupBacktestResult:
    """Complete group backtest result"""
    factor_name: str
    horizon: str
    n_groups: int
    rebalance: str
    group_returns: list[GroupReturn]
    long_short: Optional[LongShortResult]
    group_nav: pd.DataFrame  # [date, group_1_nav, group_2_nav, ...]
    group_return_series: pd.DataFrame  # [date, group_1_return, group_2_nav, ...]
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "factor_name": self.factor_name,
            "horizon": self.horizon,
            "n_groups": self.n_groups,
            "rebalance": self.rebalance,
            "group_returns": [g.to_dict() for g in self.group_returns],
            "long_short": self.long_short.to_dict() if self.long_short else None,
            "warnings": self.warnings,
        }


TRADING_DAYS_PER_YEAR = 252


class GroupBacktester:
    """Runs group backtests for factor analysis"""

    def __init__(
        self,
        n_groups: int = 5,
        rebalance: Literal["daily", "weekly", "monthly"] = "monthly",
        long_short: bool = True,
    ):
        self.n_groups = n_groups
        self.rebalance = rebalance
        self.long_short = long_short

    def run(
        self,
        factor_df: pd.DataFrame,
        forward_returns: pd.DataFrame,
        factor_name: str,
        horizon: int,
        reverse: bool = False,
    ) -> GroupBacktestResult:
        """
        Run group backtest for a single factor.

        Args:
            factor_df: DataFrame with [symbol, date, factor_name, factor_value]
            forward_returns: DataFrame with [symbol, date, forward_return_Xd]
            factor_name: Name of the factor to backtest
            horizon: Forward return horizon
            reverse: If True, reverse the factor direction

        Returns:
            GroupBacktestResult
        """
        fr_col = f"forward_return_{horizon}d"
        if fr_col not in forward_returns.columns:
            raise ValueError(f"Forward return column {fr_col} not found")

        # Get factor data
        factor_data = factor_df[factor_df["factor_name"] == factor_name].copy()
        if factor_data.empty:
            raise ValueError(f"No data for factor {factor_name}")

        # Merge with forward returns
        merged = factor_data.merge(
            forward_returns[["symbol", "date", fr_col]],
            on=["symbol", "date"],
            how="inner",
        ).dropna(subset=["factor_value", fr_col])

        if merged.empty:
            raise ValueError("No valid data after merging factor with forward returns")

        # Determine rebalance dates
        rebalance_dates = self._get_rebalance_dates(merged["date"].unique())

        # Assign groups for each rebalance date
        group_returns_list = []
        warnings = []

        for date in rebalance_dates:
            date_data = merged[merged["date"] == date].copy()
            if len(date_data) < self.n_groups:
                warnings.append(f"Insufficient stocks on {date}: {len(date_data)} < {self.n_groups}")
                continue

            # Sort by factor value
            date_data = date_data.sort_values("factor_value", ascending=not reverse)

            # Assign groups
            date_data["group"] = pd.qcut(
                range(len(date_data)),
                q=self.n_groups,
                labels=False,
            ) + 1

            # Compute group returns
            for group_id in range(1, self.n_groups + 1):
                group_data = date_data[date_data["group"] == group_id]
                if len(group_data) == 0:
                    continue

                group_returns_list.append({
                    "date": date,
                    "group": group_id,
                    "return": group_data[fr_col].mean(),
                    "n_stocks": len(group_data),
                })

        if not group_returns_list:
            raise ValueError("No valid group returns computed")

        group_returns_df = pd.DataFrame(group_returns_list)

        # Pivot to get group return series
        group_return_series = group_returns_df.pivot_table(
            index="date",
            columns="group",
            values="return",
            aggfunc="mean",
        ).reset_index()
        group_return_series.columns = ["date"] + [f"group_{i}" for i in range(1, self.n_groups + 1)]

        # Compute cumulative NAV for each group
        group_nav = group_return_series.copy()
        for i in range(1, self.n_groups + 1):
            col = f"group_{i}"
            if col in group_nav.columns:
                group_nav[f"{col}_nav"] = (1 + group_nav[col]).cumprod()

        # Compute group statistics
        group_stats = []
        for group_id in range(1, self.n_groups + 1):
            col = f"group_{group_id}"
            if col not in group_return_series.columns:
                continue

            returns = group_return_series[col].dropna()
            if len(returns) == 0:
                continue

            stats = self._compute_return_stats(returns)
            group_stats.append(GroupReturn(
                group_id=group_id,
                mean_return=stats["mean_return"],
                cumulative_return=stats["cumulative_return"],
                annualized_return=stats["annualized_return"],
                annualized_volatility=stats["annualized_volatility"],
                sharpe=stats["sharpe"],
                max_drawdown=stats["max_drawdown"],
                win_rate=stats["win_rate"],
            ))

        # Compute long-short portfolio
        long_short_result = None
        if self.long_short and self.n_groups >= 2:
            top_col = f"group_{self.n_groups}"
            bottom_col = "group_1"

            if top_col in group_return_series.columns and bottom_col in group_return_series.columns:
                ls_returns = group_return_series[top_col] - group_return_series[bottom_col]
                ls_stats = self._compute_return_stats(ls_returns)

                # Compute NAV
                ls_nav = (1 + ls_returns).cumprod()
                ls_nav_df = pd.DataFrame({
                    "date": group_return_series["date"],
                    "nav": ls_nav.values,
                })

                long_short_result = LongShortResult(
                    annualized_return=ls_stats["annualized_return"],
                    annualized_volatility=ls_stats["annualized_volatility"],
                    sharpe=ls_stats["sharpe"],
                    max_drawdown=ls_stats["max_drawdown"],
                    win_rate=ls_stats["win_rate"],
                    total_return=ls_stats["cumulative_return"],
                    nav_series=ls_nav_df,
                )

        return GroupBacktestResult(
            factor_name=factor_name,
            horizon=f"{horizon}d",
            n_groups=self.n_groups,
            rebalance=self.rebalance,
            group_returns=group_stats,
            long_short=long_short_result,
            group_nav=group_nav,
            group_return_series=group_return_series,
            warnings=warnings,
        )

    def _get_rebalance_dates(self, dates: np.ndarray) -> list:
        """Get rebalance dates based on frequency"""
        dates_sorted = sorted(dates)

        if self.rebalance == "daily":
            return dates_sorted
        elif self.rebalance == "weekly":
            # Get first trading day of each week
            df = pd.DataFrame({"date": dates_sorted})
            df["date"] = pd.to_datetime(df["date"])
            return df.groupby(df["date"].dt.isocalendar().week)["date"].first().tolist()
        elif self.rebalance == "monthly":
            # Get first trading day of each month
            df = pd.DataFrame({"date": dates_sorted})
            df["date"] = pd.to_datetime(df["date"])
            return df.groupby(df["date"].dt.to_period("M"))["date"].first().tolist()
        else:
            return dates_sorted

    def _compute_return_stats(self, returns: pd.Series) -> dict:
        """Compute return statistics"""
        n_periods = len(returns)
        mean_return = returns.mean()
        cumulative_return = (1 + returns).prod() - 1

        # Annualize
        periods_per_year = TRADING_DAYS_PER_YEAR
        if self.rebalance == "monthly":
            periods_per_year = 12
        elif self.rebalance == "weekly":
            periods_per_year = 52

        years = n_periods / periods_per_year
        annualized_return = (1 + cumulative_return) ** (1 / years) - 1 if years > 0 else 0
        annualized_volatility = returns.std() * np.sqrt(periods_per_year)
        sharpe = annualized_return / annualized_volatility if annualized_volatility > 0 else 0

        # Max drawdown
        cum_returns = (1 + returns).cumprod()
        running_max = cum_returns.expanding().max()
        drawdown = (cum_returns - running_max) / running_max
        max_drawdown = drawdown.min()

        # Win rate
        win_rate = (returns > 0).mean()

        return {
            "mean_return": mean_return,
            "cumulative_return": cumulative_return,
            "annualized_return": annualized_return,
            "annualized_volatility": annualized_volatility,
            "sharpe": sharpe,
            "max_drawdown": max_drawdown,
            "win_rate": win_rate,
        }
