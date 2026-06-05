"""Portfolio optimization services."""
import numpy as np
import pandas as pd
from typing import Optional


class PortfolioOptimizationService:
    """Portfolio optimization methods."""

    def equal_weight(self, n_assets: int) -> dict:
        """Equal weight portfolio."""
        w = np.ones(n_assets) / n_assets
        return {
            "method": "equal_weight",
            "weights": {f"asset_{i}": float(w[i]) for i in range(n_assets)},
            "optimization_status": "success",
            "warnings": [],
        }

    def minimum_variance(
        self,
        expected_returns: pd.Series,
        cov_matrix: pd.DataFrame,
        bounds: tuple[float, float] = (0.0, 1.0),
    ) -> dict:
        """Minimum variance portfolio optimization."""
        try:
            from scipy.optimize import minimize
        except ImportError:
            return self._inverse_volatility_fallback(cov_matrix, "minimum_variance")

        n = len(expected_returns)
        cov = cov_matrix.values

        def objective(w):
            return w @ cov @ w

        constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}]
        bounds_list = [bounds] * n
        x0 = np.ones(n) / n

        try:
            result = minimize(objective, x0, method="SLSQP", bounds=bounds_list, constraints=constraints)
            if result.success:
                weights = dict(zip(expected_returns.index, result.x.tolist()))
                port_ret = float(result.x @ expected_returns.values)
                port_vol = float(np.sqrt(result.x @ cov @ result.x))
                sharpe = (port_ret - 0.02) / port_vol if port_vol > 0 else 0
                return {
                    "method": "minimum_variance",
                    "weights": weights,
                    "expected_return": round(port_ret, 6),
                    "expected_volatility": round(port_vol, 6),
                    "expected_sharpe": round(sharpe, 4),
                    "max_weight": round(float(max(result.x)), 4),
                    "min_weight": round(float(min(result.x)), 4),
                    "optimization_status": "success",
                    "warnings": [],
                }
            else:
                return self._inverse_volatility_fallback(cov_matrix, "minimum_variance")
        except Exception:
            return self._inverse_volatility_fallback(cov_matrix, "minimum_variance")

    def maximum_sharpe(
        self,
        expected_returns: pd.Series,
        cov_matrix: pd.DataFrame,
        risk_free_rate: float = 0.02,
        bounds: tuple[float, float] = (0.0, 1.0),
    ) -> dict:
        """Maximum Sharpe ratio portfolio optimization."""
        try:
            from scipy.optimize import minimize
        except ImportError:
            return self._inverse_volatility_fallback(cov_matrix, "maximum_sharpe")

        n = len(expected_returns)
        mu = expected_returns.values
        cov = cov_matrix.values

        def neg_sharpe(w):
            port_ret = w @ mu
            port_vol = np.sqrt(w @ cov @ w)
            if port_vol == 0:
                return 0
            return -(port_ret - risk_free_rate) / port_vol

        constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}]
        bounds_list = [bounds] * n
        x0 = np.ones(n) / n

        try:
            result = minimize(neg_sharpe, x0, method="SLSQP", bounds=bounds_list, constraints=constraints)
            if result.success:
                weights = dict(zip(expected_returns.index, result.x.tolist()))
                port_ret = float(result.x @ mu)
                port_vol = float(np.sqrt(result.x @ cov @ result.x))
                sharpe = (port_ret - risk_free_rate) / port_vol if port_vol > 0 else 0
                return {
                    "method": "maximum_sharpe",
                    "weights": weights,
                    "expected_return": round(port_ret, 6),
                    "expected_volatility": round(port_vol, 6),
                    "expected_sharpe": round(sharpe, 4),
                    "max_weight": round(float(max(result.x)), 4),
                    "min_weight": round(float(min(result.x)), 4),
                    "optimization_status": "success",
                    "warnings": [],
                }
            else:
                return self._inverse_volatility_fallback(cov_matrix, "maximum_sharpe")
        except Exception:
            return self._inverse_volatility_fallback(cov_matrix, "maximum_sharpe")

    def risk_parity(
        self,
        cov_matrix: pd.DataFrame,
        bounds: tuple[float, float] = (0.0, 1.0),
    ) -> dict:
        """Risk parity portfolio optimization."""
        try:
            from scipy.optimize import minimize
        except ImportError:
            return self._inverse_volatility_fallback(cov_matrix, "risk_parity")

        n = len(cov_matrix)
        cov = cov_matrix.values
        target_pct = 1.0 / n

        def objective(w):
            port_vol = np.sqrt(w @ cov @ w)
            if port_vol == 0:
                return 1e10
            mrc = (cov @ w) / port_vol
            rc = w * mrc
            rc_pct = rc / port_vol
            return np.sum((rc_pct - target_pct) ** 2)

        constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}]
        bounds_list = [(max(0.001, bounds[0]), bounds[1])] * n
        x0 = np.ones(n) / n

        try:
            result = minimize(objective, x0, method="SLSQP", bounds=bounds_list, constraints=constraints)
            if result.success:
                weights = dict(zip(cov_matrix.index, result.x.tolist()))
                port_vol = float(np.sqrt(result.x @ cov @ result.x))
                return {
                    "method": "risk_parity",
                    "weights": weights,
                    "expected_return": None,
                    "expected_volatility": round(port_vol, 6),
                    "expected_sharpe": None,
                    "max_weight": round(float(max(result.x)), 4),
                    "min_weight": round(float(min(result.x)), 4),
                    "optimization_status": "success",
                    "warnings": [],
                }
            else:
                return self._inverse_volatility_fallback(cov_matrix, "risk_parity")
        except Exception:
            return self._inverse_volatility_fallback(cov_matrix, "risk_parity")

    def volatility_target(
        self,
        weights: pd.Series,
        cov_matrix: pd.DataFrame,
        target_volatility: float = 0.10,
        max_leverage: float = 1.5,
    ) -> dict:
        """Volatility target portfolio scaling."""
        common = [s for s in weights.index if s in cov_matrix.columns]
        w = weights[common].values
        cov = cov_matrix.loc[common, common].values

        current_vol = float(np.sqrt(w @ cov @ w))
        leverage = min(target_volatility / current_vol, max_leverage) if current_vol > 0 else 1.0

        scaled_weights = w * leverage
        cash_weight = 1.0 - leverage

        weight_dict = dict(zip(common, scaled_weights.tolist()))
        weight_dict["CASH"] = cash_weight

        return {
            "method": "volatility_target",
            "weights": weight_dict,
            "target_volatility": target_volatility,
            "current_volatility": round(current_vol, 6),
            "leverage": round(leverage, 4),
            "cash_weight": round(cash_weight, 4),
            "optimization_status": "success",
            "warnings": [] if leverage >= 1.0 else ["Leverage capped, cash allocated"],
        }

    def _inverse_volatility_fallback(self, cov_matrix: pd.DataFrame, method_name: str) -> dict:
        """Fallback: inverse volatility weighting."""
        vols = np.sqrt(np.diag(cov_matrix.values))
        inv_vol = 1.0 / vols
        w = inv_vol / inv_vol.sum()
        weights = dict(zip(cov_matrix.index, w.tolist()))

        return {
            "method": method_name,
            "weights": weights,
            "expected_return": None,
            "expected_volatility": None,
            "expected_sharpe": None,
            "max_weight": round(float(max(w)), 4),
            "min_weight": round(float(min(w)), 4),
            "optimization_status": "fallback_inverse_volatility",
            "warnings": ["scipy not available or optimization failed, using inverse volatility fallback"],
        }
