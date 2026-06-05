"""Backtest metrics calculation service."""
import numpy as np
import pandas as pd
from typing import Optional


class BacktestMetricsService:
    """Calculate backtest performance metrics."""

    def calculate_absolute_metrics(
        self,
        returns: pd.Series,
        nav: pd.Series,
        risk_free_rate: float = 0.02,
        periods_per_year: int = 12,
    ) -> dict:
        """Calculate absolute risk and return metrics."""
        if returns.empty or nav.empty:
            return {}

        n = len(returns)
        total_return = float(nav.iloc[-1] / nav.iloc[0] - 1) if len(nav) > 1 else 0.0
        years = n / periods_per_year
        annual_return = float((1 + total_return) ** (1 / years) - 1) if years > 0 else 0.0
        annual_vol = float(returns.std() * np.sqrt(periods_per_year))

        # Sharpe
        excess = annual_return - risk_free_rate
        sharpe = excess / annual_vol if annual_vol > 0 else 0.0

        # Sortino
        downside = returns[returns < 0]
        downside_std = float(downside.std() * np.sqrt(periods_per_year)) if len(downside) > 0 else 0.0
        sortino = excess / downside_std if downside_std > 0 else 0.0

        # Drawdown
        running_max = nav.cummax()
        drawdown = (nav - running_max) / running_max
        max_dd = float(drawdown.min())

        # Calmar
        calmar = annual_return / abs(max_dd) if max_dd != 0 else 0.0

        # VaR / CVaR
        var_95 = float(np.percentile(returns, 5))
        var_99 = float(np.percentile(returns, 1))
        cvar_95 = float(returns[returns <= var_95].mean()) if len(returns[returns <= var_95]) > 0 else var_95
        cvar_99 = float(returns[returns <= var_99].mean()) if len(returns[returns <= var_99]) > 0 else var_99

        # Higher moments
        skewness = float(returns.skew())
        kurtosis = float(returns.kurtosis())

        # Win rate
        win_rate = float((returns > 0).mean())

        return {
            "total_return": round(total_return, 6),
            "annual_return": round(annual_return, 6),
            "annual_volatility": round(annual_vol, 6),
            "sharpe_ratio": round(sharpe, 4),
            "sortino_ratio": round(sortino, 4),
            "calmar_ratio": round(calmar, 4),
            "max_drawdown": round(max_dd, 6),
            "var_95": round(var_95, 6),
            "var_99": round(var_99, 6),
            "cvar_95": round(cvar_95, 6),
            "cvar_99": round(cvar_99, 6),
            "skewness": round(skewness, 4),
            "kurtosis": round(kurtosis, 4),
            "win_rate": round(win_rate, 4),
            "best_period_return": round(float(returns.max()), 6),
            "worst_period_return": round(float(returns.min()), 6),
            "positive_periods": int((returns > 0).sum()),
            "negative_periods": int((returns < 0).sum()),
        }

    def calculate_relative_metrics(
        self,
        strategy_returns: pd.Series,
        benchmark_returns: pd.Series,
        risk_free_rate: float = 0.02,
        periods_per_year: int = 12,
    ) -> dict:
        """Calculate relative metrics vs benchmark."""
        # Align
        common = strategy_returns.index.intersection(benchmark_returns.index)
        sr = strategy_returns.loc[common]
        br = benchmark_returns.loc[common]

        if len(sr) < 2:
            return {}

        excess = sr - br
        n = len(sr)
        years = n / periods_per_year

        # Benchmark metrics
        bench_total = float((1 + br).prod() - 1)
        bench_annual = float((1 + bench_total) ** (1 / years) - 1) if years > 0 else 0.0

        # Excess
        excess_total = float((1 + sr).prod() - 1) - bench_total
        annual_excess = float(excess.mean() * periods_per_year)

        # Tracking error
        tracking_error = float(excess.std() * np.sqrt(periods_per_year))

        # Information ratio
        info_ratio = annual_excess / tracking_error if tracking_error > 0 else 0.0

        # CAPM alpha / beta
        cov_matrix = np.cov(sr.values, br.values)
        beta = float(cov_matrix[0, 1] / cov_matrix[1, 1]) if cov_matrix[1, 1] > 0 else 0.0
        alpha = float((sr.mean() - risk_free_rate / periods_per_year) - beta * (br.mean() - risk_free_rate / periods_per_year)) * periods_per_year

        # Up / Down capture
        up_mask = br > 0
        down_mask = br < 0
        up_capture = float(sr[up_mask].mean() / br[up_mask].mean()) if up_mask.sum() > 0 and br[up_mask].mean() != 0 else 0.0
        down_capture = float(sr[down_mask].mean() / br[down_mask].mean()) if down_mask.sum() > 0 and br[down_mask].mean() != 0 else 0.0

        # Correlation
        correlation = float(sr.corr(br))

        # Hit rate
        hit_rate = float((excess > 0).mean())

        return {
            "benchmark_total_return": round(bench_total, 6),
            "benchmark_annual_return": round(bench_annual, 6),
            "excess_total_return": round(excess_total, 6),
            "annual_excess_return": round(annual_excess, 6),
            "tracking_error": round(tracking_error, 6),
            "information_ratio": round(info_ratio, 4),
            "alpha": round(alpha, 6),
            "beta": round(beta, 4),
            "up_capture": round(up_capture, 4),
            "down_capture": round(down_capture, 4),
            "correlation_to_benchmark": round(correlation, 4),
            "hit_rate_vs_benchmark": round(hit_rate, 4),
        }

    def calculate_annual_returns(
        self,
        returns: pd.Series,
        benchmark_returns: Optional[pd.Series] = None,
    ) -> list:
        """Calculate annual returns."""
        returns = returns.copy()
        returns.index = pd.to_datetime(returns.index)
        annual = returns.groupby(returns.index.year).apply(lambda x: (1 + x).prod() - 1)

        result = []
        for year, ret in annual.items():
            entry = {
                "year": int(year),
                "strategy_return": round(float(ret), 6),
                "benchmark_return": None,
                "excess_return": None,
            }
            if benchmark_returns is not None:
                br = benchmark_returns.copy()
                br.index = pd.to_datetime(br.index)
                br_annual = br.groupby(br.index.year).apply(lambda x: (1 + x).prod() - 1)
                if year in br_annual.index:
                    bench_r = float(br_annual[year])
                    entry["benchmark_return"] = round(bench_r, 6)
                    entry["excess_return"] = round(float(ret) - bench_r, 6)
            result.append(entry)

        return result

    def calculate_monthly_returns(
        self,
        returns: pd.Series,
        benchmark_returns: Optional[pd.Series] = None,
    ) -> list:
        """Calculate monthly returns for heatmap."""
        returns = returns.copy()
        returns.index = pd.to_datetime(returns.index)
        monthly = returns.groupby([returns.index.year, returns.index.month]).apply(lambda x: (1 + x).prod() - 1)

        result = []
        for (year, month), ret in monthly.items():
            entry = {
                "year": int(year),
                "month": int(month),
                "strategy_return": round(float(ret), 6),
                "benchmark_return": None,
                "excess_return": None,
            }
            if benchmark_returns is not None:
                br = benchmark_returns.copy()
                br.index = pd.to_datetime(br.index)
                br_monthly = br.groupby([br.index.year, br.index.month]).apply(lambda x: (1 + x).prod() - 1)
                if (year, month) in br_monthly.index:
                    bench_r = float(br_monthly[(year, month)])
                    entry["benchmark_return"] = round(bench_r, 6)
                    entry["excess_return"] = round(float(ret) - bench_r, 6)
            result.append(entry)

        return result

    def calculate_drawdown_series(self, nav: pd.Series) -> list:
        """Calculate drawdown time series."""
        running_max = nav.cummax()
        drawdown = (nav - running_max) / running_max
        return [{"date": str(dt.date()), "drawdown": round(float(dd), 6)} for dt, dd in drawdown.items()]

    def calculate_turnover_stats(self, turnover_series: list) -> dict:
        """Calculate turnover statistics."""
        if not turnover_series:
            return {}

        values = [t["turnover"] for t in turnover_series]
        n = len(values)

        return {
            "total_turnover": round(sum(values), 6),
            "annualized_turnover": round(sum(values) * 12 / n, 6) if n > 0 else 0.0,
            "average_turnover": round(np.mean(values), 6),
            "max_turnover": round(max(values), 6),
            "n_rebalances": sum(1 for v in values if v > 0),
        }
