"""Portfolio risk metrics calculation."""
import numpy as np
import pandas as pd
from typing import Optional


class PortfolioRiskService:
    """Calculate portfolio risk metrics."""

    def calculate_risk_metrics(
        self,
        portfolio_returns: pd.Series,
        nav: pd.Series,
        drawdown_stats: dict,
        risk_free_rate: float = 0.02,
        periods_per_year: int = 12,
        confidence_levels: list[float] = None,
    ) -> dict:
        """
        Calculate comprehensive risk metrics.

        Args:
            portfolio_returns: Series of portfolio returns
            nav: Series of portfolio NAV
            drawdown_stats: Drawdown statistics from core service
            risk_free_rate: Annual risk-free rate
            periods_per_year: 12 for monthly, 252 for daily
            confidence_levels: List of confidence levels for VaR/CVaR

        Returns:
            Dictionary of risk metrics
        """
        if confidence_levels is None:
            confidence_levels = [0.95, 0.99]

        returns = portfolio_returns.dropna()
        if len(returns) < 2:
            return self._empty_metrics()

        # Basic metrics
        n_periods = len(returns)
        total_return = float(nav.iloc[-1] / nav.iloc[0] - 1) if len(nav) > 0 else 0.0
        years = n_periods / periods_per_year

        annual_return = float((1 + total_return) ** (1 / years) - 1) if years > 0 else 0.0
        annual_volatility = float(returns.std() * np.sqrt(periods_per_year))

        # Risk-adjusted metrics
        excess_return = annual_return - risk_free_rate
        sharpe_ratio = excess_return / annual_volatility if annual_volatility > 0 else 0.0

        # Sortino
        downside_returns = returns[returns < 0]
        downside_std = float(downside_returns.std() * np.sqrt(periods_per_year)) if len(downside_returns) > 0 else 0.0
        sortino_ratio = excess_return / downside_std if downside_std > 0 else 0.0

        # Calmar
        max_dd = drawdown_stats.get("max_drawdown", 0.0)
        calmar_ratio = annual_return / abs(max_dd) if max_dd != 0 else 0.0

        # VaR and CVaR
        var_results = {}
        cvar_results = {}
        for cl in confidence_levels:
            var_val = float(np.percentile(returns, (1 - cl) * 100))
            var_results[f"var_{int(cl*100)}"] = var_val
            cvar_val = float(returns[returns <= var_val].mean()) if len(returns[returns <= var_val]) > 0 else var_val
            cvar_results[f"cvar_{int(cl*100)}"] = cvar_val

        # Higher moments
        skewness = float(returns.skew())
        kurtosis = float(returns.kurtosis())

        # Win rate
        win_rate = float((returns > 0).mean())

        # Best/worst periods
        best_period = float(returns.max())
        worst_period = float(returns.min())
        positive_periods = int((returns > 0).sum())
        negative_periods = int((returns < 0).sum())

        metrics = {
            "total_return": round(total_return, 6),
            "annual_return": round(annual_return, 6),
            "annual_volatility": round(annual_volatility, 6),
            "sharpe_ratio": round(sharpe_ratio, 4),
            "sortino_ratio": round(sortino_ratio, 4),
            "calmar_ratio": round(calmar_ratio, 4),
            "max_drawdown": round(max_dd, 6),
            "drawdown_start_date": drawdown_stats.get("drawdown_start_date"),
            "drawdown_end_date": drawdown_stats.get("drawdown_end_date"),
            "recovery_date": drawdown_stats.get("recovery_date"),
            **var_results,
            **cvar_results,
            "skewness": round(skewness, 4),
            "kurtosis": round(kurtosis, 4),
            "win_rate": round(win_rate, 4),
            "best_period_return": round(best_period, 6),
            "worst_period_return": round(worst_period, 6),
            "positive_periods": positive_periods,
            "negative_periods": negative_periods,
        }

        return metrics

    def _empty_metrics(self) -> dict:
        """Return empty metrics dict."""
        return {
            "total_return": None, "annual_return": None, "annual_volatility": None,
            "sharpe_ratio": None, "sortino_ratio": None, "calmar_ratio": None,
            "max_drawdown": None, "drawdown_start_date": None, "drawdown_end_date": None,
            "recovery_date": None, "var_95": None, "var_99": None, "cvar_95": None,
            "cvar_99": None, "skewness": None, "kurtosis": None, "win_rate": None,
            "best_period_return": None, "worst_period_return": None,
            "positive_periods": None, "negative_periods": None,
        }

    def calculate_rolling_metrics(
        self,
        portfolio_returns: pd.Series,
        window: int = 12,
        risk_free_rate: float = 0.02,
        periods_per_year: int = 12,
    ) -> pd.DataFrame:
        """Calculate rolling return, volatility, and Sharpe."""
        returns = portfolio_returns.dropna()

        rolling_return = returns.rolling(window).mean() * periods_per_year
        rolling_vol = returns.rolling(window).std() * np.sqrt(periods_per_year)
        rolling_sharpe = (rolling_return - risk_free_rate) / rolling_vol

        # Rolling max drawdown
        rolling_dd = pd.Series(index=returns.index, dtype=float)
        for i in range(window, len(returns)):
            window_returns = returns.iloc[i - window:i]
            nav = (1 + window_returns).cumprod()
            dd = (nav / nav.cummax() - 1).min()
            rolling_dd.iloc[i] = dd

        result = pd.DataFrame({
            "date": returns.index,
            "rolling_return": rolling_return.values,
            "rolling_volatility": rolling_vol.values,
            "rolling_sharpe": rolling_sharpe.values,
            "rolling_max_drawdown": rolling_dd.values,
        }).dropna()

        return result

    def calculate_correlation_matrix(
        self,
        aligned_returns: pd.DataFrame,
        method: str = "pearson",
    ) -> pd.DataFrame:
        """Calculate asset correlation matrix."""
        return aligned_returns.corr(method=method)

    def calculate_covariance_matrix(
        self,
        aligned_returns: pd.DataFrame,
        periods_per_year: int = 12,
    ) -> pd.DataFrame:
        """Calculate annualized covariance matrix."""
        return aligned_returns.cov() * periods_per_year
