"""Event study models for normal return estimation"""
import numpy as np
import pandas as pd
from typing import Optional


class EventStudyModels:
    """Implements event study models for normal return estimation"""

    def estimate_mean_adjusted(
        self,
        estimation_data: pd.DataFrame,
        event_data: pd.DataFrame,
    ) -> dict:
        """
        Mean Adjusted Model.

        Normal return = mean(stock return in estimation window)
        AR = actual return - normal return

        Args:
            estimation_data: DataFrame with 'return' column from estimation window
            event_data: DataFrame with 'return' column from event window

        Returns:
            Dictionary with model parameters and AR calculations
        """
        estimation_returns = estimation_data["return"].dropna()

        if len(estimation_returns) < 10:
            return {"status": "error", "reason": "Insufficient estimation data"}

        mean_return = float(estimation_returns.mean())
        residual_std = float(estimation_returns.std())

        # Calculate AR for event window
        event_returns = event_data["return"].values
        abnormal_returns = event_returns - mean_return

        return {
            "status": "success",
            "model": "mean_adjusted",
            "mean_return": mean_return,
            "residual_std": residual_std,
            "expected_return": mean_return,
            "abnormal_return": abnormal_returns.tolist(),
            "event_returns": event_returns.tolist(),
            "relative_days": event_data["relative_day"].tolist(),
        }

    def estimate_market_adjusted(
        self,
        estimation_data: pd.DataFrame,
        event_data: pd.DataFrame,
    ) -> dict:
        """
        Market Adjusted Model.

        Normal return = benchmark return
        AR = stock return - benchmark return

        Args:
            estimation_data: DataFrame with 'return' and 'benchmark_return' columns
            event_data: DataFrame with 'return' and 'benchmark_return' columns

        Returns:
            Dictionary with model parameters and AR calculations
        """
        event_returns = event_data["return"].values
        benchmark_returns = event_data["benchmark_return"].values

        # Check for missing benchmark returns
        if np.isnan(benchmark_returns).any():
            return {"status": "error", "reason": "Missing benchmark returns in event window"}

        abnormal_returns = event_returns - benchmark_returns

        return {
            "status": "success",
            "model": "market_adjusted",
            "benchmark_return": benchmark_returns.tolist(),
            "expected_return": benchmark_returns.tolist(),
            "abnormal_return": abnormal_returns.tolist(),
            "event_returns": event_returns.tolist(),
            "relative_days": event_data["relative_day"].tolist(),
        }

    def estimate_market_model(
        self,
        estimation_data: pd.DataFrame,
        event_data: pd.DataFrame,
        min_obs: int = 30,
    ) -> dict:
        """
        Market Model.

        R_i = alpha + beta * R_m + epsilon
        Expected return = alpha + beta * R_m
        AR = actual return - expected return

        Args:
            estimation_data: DataFrame with 'return' and 'benchmark_return' columns
            event_data: DataFrame with 'return' and 'benchmark_return' columns
            min_obs: Minimum observations for regression

        Returns:
            Dictionary with model parameters and AR calculations
        """
        # Clean estimation data
        est_clean = estimation_data[["return", "benchmark_return"]].dropna()

        if len(est_clean) < min_obs:
            return {
                "status": "error",
                "reason": f"Insufficient estimation data: {len(est_clean)} < {min_obs}",
            }

        stock_returns = est_clean["return"].values
        bench_returns = est_clean["benchmark_return"].values

        # OLS regression: R_i = alpha + beta * R_m
        try:
            # Add constant for intercept
            X = np.column_stack([np.ones(len(bench_returns)), bench_returns])
            y = stock_returns

            # Solve least squares
            beta_vec, residuals, rank, sv = np.linalg.lstsq(X, y, rcond=None)
            alpha = float(beta_vec[0])
            beta = float(beta_vec[1])

            # Calculate R-squared
            y_pred = X @ beta_vec
            ss_res = np.sum((y - y_pred) ** 2)
            ss_tot = np.sum((y - np.mean(y)) ** 2)
            r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0

            # Calculate residual standard error
            residual_std = float(np.sqrt(ss_res / (len(y) - 2))) if len(y) > 2 else 0

            # Calculate p-value for beta (simplified)
            n = len(y)
            if n > 2 and residual_std > 0:
                se_beta = residual_std / np.sqrt(np.sum((bench_returns - np.mean(bench_returns)) ** 2))
                t_stat = beta / se_beta if se_beta > 0 else 0
                # Approximate p-value using normal distribution
                p_value_beta = 2 * (1 - self._norm_cdf(abs(t_stat)))
            else:
                t_stat = 0
                p_value_beta = 1.0

            # Calculate expected returns and AR for event window
            event_returns = event_data["return"].values
            event_bench = event_data["benchmark_return"].values
            expected_returns = alpha + beta * event_bench
            abnormal_returns = event_returns - expected_returns

            return {
                "status": "success",
                "model": "market_model",
                "alpha": alpha,
                "beta": beta,
                "r_squared": float(r_squared),
                "t_stat_beta": float(t_stat),
                "p_value_beta": float(p_value_beta),
                "residual_std": residual_std,
                "n_estimation_obs": len(est_clean),
                "expected_return": expected_returns.tolist(),
                "abnormal_return": abnormal_returns.tolist(),
                "benchmark_return": event_bench.tolist(),
                "event_returns": event_returns.tolist(),
                "relative_days": event_data["relative_day"].tolist(),
            }

        except Exception as e:
            return {"status": "error", "reason": f"Regression failed: {str(e)}"}

    def _norm_cdf(self, x: float) -> float:
        """Approximate standard normal CDF"""
        # Using error function approximation
        return 0.5 * (1 + self._erf(x / np.sqrt(2)))

    def _erf(self, x: float) -> float:
        """Approximate error function"""
        # Abramowitz and Stegun approximation
        sign = 1 if x >= 0 else -1
        x = abs(x)

        t = 1.0 / (1.0 + 0.3275911 * x)
        y = 1.0 - (
            ((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592
        ) * t * np.exp(-x * x)

        return sign * y
