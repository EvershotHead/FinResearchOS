"""Backtest parameter sensitivity analysis."""
import itertools
import numpy as np
import pandas as pd
from typing import Optional


class BacktestSensitivityService:
    """Run parameter sensitivity analysis for backtests."""

    def run_grid(
        self,
        base_request: dict,
        parameter_grid: dict,
        max_grid_runs: int = 20,
    ) -> list:
        """Run grid search over parameter combinations.

        Args:
            base_request: Base backtest request dict.
            parameter_grid: Dict of param_name -> list of values.
            max_grid_runs: Maximum number of grid runs.

        Returns:
            List of result dicts with parameter values and metrics.
        """
        # Generate all combinations
        param_names = list(parameter_grid.keys())
        param_values = list(parameter_grid.values())
        combinations = list(itertools.product(*param_values))

        # Limit combinations
        if len(combinations) > max_grid_runs:
            # Sample evenly
            indices = np.linspace(0, len(combinations) - 1, max_grid_runs, dtype=int)
            combinations = [combinations[i] for i in indices]

        results = []
        for combo in combinations:
            params = dict(zip(param_names, combo))

            # Create modified request
            req = base_request.copy()
            req["strategy_params"] = {**base_request.get("strategy_params", {}), **params}
            req["run_sensitivity"] = False  # Prevent recursion

            try:
                from .backtest_engine import BacktestEngine
                engine = BacktestEngine()
                result = engine.run(req)

                summary = result.get("summary", {})
                row = {
                    "strategy_type": req.get("strategy_type", "unknown"),
                    "parameters": params,
                    "total_return": summary.get("total_return"),
                    "annual_return": summary.get("annual_return"),
                    "annual_volatility": summary.get("annual_volatility"),
                    "sharpe_ratio": summary.get("sharpe_ratio"),
                    "max_drawdown": summary.get("max_drawdown"),
                    "turnover": summary.get("annualized_turnover"),
                }
                results.append(row)
            except Exception as e:
                results.append({
                    "strategy_type": req.get("strategy_type", "unknown"),
                    "parameters": params,
                    "error": str(e),
                })

        return results
