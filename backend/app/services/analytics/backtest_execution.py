"""Transaction cost model and execution simulation."""
import numpy as np
import pandas as pd
from typing import Optional


class TransactionCostModel:
    """Calculate transaction costs for trades."""

    def calculate_costs(
        self,
        trade_value: float,
        trade_type: str,
        commission_rate: float = 0.0003,
        slippage_rate: float = 0.0005,
        stamp_tax_rate: float = 0.0,
        min_commission: float = 0.0,
    ) -> dict:
        """Calculate costs for a single trade.

        Args:
            trade_value: Absolute value of the trade.
            trade_type: 'buy' or 'sell'.
            commission_rate: Commission rate.
            slippage_rate: Slippage rate.
            stamp_tax_rate: Stamp tax rate (sell-side only).
            min_commission: Minimum commission.

        Returns:
            Dict with commission, slippage, stamp_tax, total_cost.
        """
        abs_value = abs(trade_value)

        commission = max(abs_value * commission_rate, min_commission)
        slippage = abs_value * slippage_rate

        # Stamp tax only on sell side
        stamp_tax = 0.0
        if trade_type == "sell" and stamp_tax_rate > 0:
            stamp_tax = abs_value * stamp_tax_rate

        total_cost = commission + slippage + stamp_tax

        return {
            "commission": round(commission, 4),
            "slippage": round(slippage, 4),
            "stamp_tax": round(stamp_tax, 4),
            "total_cost": round(total_cost, 4),
        }


class PortfolioSimulator:
    """Simulate portfolio trading over time."""

    def __init__(self, cost_model: TransactionCostModel):
        self.cost_model = cost_model

    def simulate(
        self,
        prices: pd.DataFrame,
        target_weights_by_date: dict,
        rebalance_dates: list,
        initial_capital: float = 1_000_000,
        cost_config: dict = None,
        cash_asset: str = "CASH",
    ) -> dict:
        """Simulate portfolio over time.

        Args:
            prices: Price DataFrame with [symbol, date, close].
            target_weights_by_date: Dict mapping date -> Series of target weights.
            rebalance_dates: List of rebalance dates.
            initial_capital: Starting capital.
            cost_config: Transaction cost configuration.
            cash_asset: Symbol for cash asset.

        Returns:
            Dict with nav_series, returns_series, positions, trades, weight_history, turnover_series, cost_series.
        """
        if cost_config is None:
            cost_config = {}

        commission_rate = cost_config.get("commission_rate", 0.0003)
        slippage_rate = cost_config.get("slippage_rate", 0.0005)
        stamp_tax_rate = cost_config.get("stamp_tax_rate", 0.0)
        min_commission = cost_config.get("min_commission", 0.0)

        # Build price pivot
        pivot = prices.pivot_table(index="date", columns="symbol", values="close")
        pivot.index = pd.to_datetime(pivot.index)
        all_dates = sorted(pivot.index)
        all_symbols = list(pivot.columns)

        # Initialize
        portfolio_value = initial_capital
        current_weights = pd.Series(0.0, index=all_symbols)
        if cash_asset in all_symbols:
            current_weights[cash_asset] = 1.0

        nav_series = []
        returns_series = []
        positions = []
        trades = []
        weight_history = []
        turnover_series = []
        cost_series = []

        prev_value = initial_capital

        for i, dt in enumerate(all_dates):
            # Get asset returns for this period
            if i > 0:
                prev_dt = all_dates[i - 1]
                asset_returns = {}
                for sym in all_symbols:
                    prev_p = pivot.loc[prev_dt, sym] if prev_dt in pivot.index else np.nan
                    curr_p = pivot.loc[dt, sym] if dt in pivot.index else np.nan
                    if pd.notna(prev_p) and pd.notna(curr_p) and prev_p > 0:
                        asset_returns[sym] = curr_p / prev_p - 1
                    else:
                        asset_returns[sym] = 0.0

                # Calculate portfolio return (before costs)
                gross_return = sum(current_weights.get(sym, 0) * asset_returns.get(sym, 0) for sym in all_symbols)

                # Check if rebalance date
                is_rebalance = dt in rebalance_dates
                total_cost = 0.0
                turnover = 0.0

                if is_rebalance and dt in target_weights_by_date:
                    target_w = target_weights_by_date[dt]
                    target_w = target_w.reindex(all_symbols, fill_value=0.0)

                    # Calculate trades
                    weight_changes = target_w - current_weights
                    turnover = float(abs(weight_changes).sum() / 2)

                    for sym in all_symbols:
                        change = float(weight_changes[sym])
                        if abs(change) < 1e-8:
                            continue

                        trade_value = abs(change) * portfolio_value
                        trade_type = "sell" if change < 0 else "buy"

                        costs = self.cost_model.calculate_costs(
                            trade_value, trade_type,
                            commission_rate, slippage_rate,
                            stamp_tax_rate, min_commission,
                        )
                        total_cost += costs["total_cost"]

                        trades.append({
                            "date": str(dt.date()),
                            "symbol": sym,
                            "trade_type": trade_type,
                            "trade_weight": round(change, 6),
                            "trade_value": round(trade_value, 2),
                            "price": round(float(pivot.loc[dt, sym]), 2) if sym in pivot.columns else 0,
                            "commission": costs["commission"],
                            "slippage": costs["slippage"],
                            "stamp_tax": costs["stamp_tax"],
                            "total_cost": costs["total_cost"],
                        })

                    current_weights = target_w.copy()

                # Apply costs
                net_return = gross_return - total_cost / prev_value if prev_value > 0 else gross_return
                portfolio_value = prev_value * (1 + net_return)
            else:
                net_return = 0.0
                is_rebalance = dt in rebalance_dates
                turnover = 0.0
                total_cost = 0.0

            # Record NAV
            nav_series.append({"date": str(dt.date()), "nav": round(portfolio_value, 2)})
            returns_series.append({"date": str(dt.date()), "return": round(net_return, 6)})
            weight_history.append({
                "date": str(dt.date()),
                "weights": {sym: round(float(current_weights.get(sym, 0)), 4) for sym in all_symbols},
            })
            turnover_series.append({"date": str(dt.date()), "turnover": round(turnover, 6)})
            cost_series.append({"date": str(dt.date()), "cost": round(total_cost, 4)})

            # Record positions
            for sym in all_symbols:
                w = float(current_weights.get(sym, 0))
                if abs(w) > 1e-6:
                    price = float(pivot.loc[dt, sym]) if sym in pivot.columns and pd.notna(pivot.loc[dt, sym]) else 0
                    positions.append({
                        "date": str(dt.date()),
                        "symbol": sym,
                        "weight": round(w, 4),
                        "market_value": round(w * portfolio_value, 2),
                        "price": round(price, 2),
                    })

            prev_value = portfolio_value

        return {
            "nav_series": nav_series,
            "returns_series": returns_series,
            "positions": positions,
            "trades": trades,
            "weight_history": weight_history,
            "turnover_series": turnover_series,
            "cost_series": cost_series,
        }
