"""Portfolio stress testing services."""
import pandas as pd
from typing import Optional


class PortfolioStressService:
    """Run stress test scenarios on portfolios."""

    BUILTIN_SCENARIOS = {
        "equity_crash": {
            "scenario_id": "equity_crash",
            "scenario_name": "权益下跌10%",
            "shocks": {"equity": -0.10, "bond": 0.01, "commodity": -0.03, "gold": 0.02, "cash": 0.00},
            "description": "假设权益资产单期下跌10%，债券小幅上涨，商品下跌，黄金避险上涨",
        },
        "bond_selloff": {
            "scenario_id": "bond_selloff",
            "scenario_name": "债券下跌3%",
            "shocks": {"equity": -0.02, "bond": -0.03, "commodity": 0.01, "gold": 0.01, "cash": 0.001},
            "description": "假设债券收益率大幅上行导致债券价格下跌3%",
        },
        "commodity_spike": {
            "scenario_id": "commodity_spike",
            "scenario_name": "商品上涨8%",
            "shocks": {"equity": -0.02, "bond": -0.01, "commodity": 0.08, "gold": 0.03, "cash": 0.00},
            "description": "假设大宗商品供给冲击导致商品价格上涨8%",
        },
        "stagflation_shock": {
            "scenario_id": "stagflation_shock",
            "scenario_name": "滞胀冲击",
            "shocks": {"equity": -0.08, "bond": -0.02, "commodity": 0.06, "gold": 0.04, "cash": 0.00},
            "description": "假设经济陷入滞胀：权益下跌8%，债券下跌2%，商品上涨6%，黄金上涨4%",
        },
        "recession_shock": {
            "scenario_id": "recession_shock",
            "scenario_name": "衰退冲击",
            "shocks": {"equity": -0.12, "bond": 0.04, "commodity": -0.05, "gold": 0.02, "cash": 0.002},
            "description": "假设经济衰退：权益下跌12%，债券避险上涨4%，商品需求下降5%",
        },
        "liquidity_tightening": {
            "scenario_id": "liquidity_tightening",
            "scenario_name": "流动性收紧",
            "shocks": {"equity": -0.07, "bond": -0.02, "commodity": -0.03, "gold": 0.00, "cash": 0.001},
            "description": "假设央行收紧流动性：权益下跌7%，债券下跌2%，商品下跌3%",
        },
    }

    def load_builtin_scenarios(self) -> list[dict]:
        """Return list of built-in scenario metadata."""
        return [
            {"scenario_id": s["scenario_id"], "scenario_name": s["scenario_name"], "description": s["description"]}
            for s in self.BUILTIN_SCENARIOS.values()
        ]

    def run_scenarios(
        self,
        holdings: pd.DataFrame,
        scenario_ids: list[str],
        custom_scenarios: list[dict] = None,
    ) -> list[dict]:
        """
        Run stress test scenarios on the portfolio.

        Args:
            holdings: DataFrame with [symbol, weight, asset_class]
            scenario_ids: List of scenario IDs to run
            custom_scenarios: Optional list of custom scenario dicts

        Returns:
            List of stress test results
        """
        # Build scenario lookup
        scenarios = dict(self.BUILTIN_SCENARIOS)
        if custom_scenarios:
            for s in custom_scenarios:
                scenarios[s["scenario_id"]] = s

        results = []
        for sid in scenario_ids:
            scenario = scenarios.get(sid)
            if scenario is None:
                continue
            result = self._run_single_scenario(holdings, scenario)
            results.append(result)

        return results

    def _run_single_scenario(self, holdings: pd.DataFrame, scenario: dict) -> dict:
        """Run a single stress test scenario."""
        shocks = scenario.get("shocks", {})
        asset_impacts = []
        total_portfolio_return = 0.0

        for _, row in holdings.iterrows():
            symbol = row["symbol"]
            weight = float(row["weight"])
            asset_class = row.get("asset_class", "other")

            # Get shock for this asset class
            shock = shocks.get(asset_class, 0.0)

            impact = weight * shock
            total_portfolio_return += impact

            asset_impacts.append({
                "symbol": symbol,
                "asset_class": asset_class,
                "weight": weight,
                "shock": shock,
                "impact": round(impact, 6),
            })

        # Find worst and best contributors
        if asset_impacts:
            worst = min(asset_impacts, key=lambda x: x["impact"])
            best = max(asset_impacts, key=lambda x: x["impact"])
            worst_asset = worst["symbol"]
            best_asset = best["symbol"]
        else:
            worst_asset = None
            best_asset = None

        return {
            "scenario_id": scenario["scenario_id"],
            "scenario_name": scenario["scenario_name"],
            "portfolio_return": round(total_portfolio_return, 6),
            "portfolio_nav_after_shock": round(1.0 + total_portfolio_return, 6),
            "worst_asset_contributor": worst_asset,
            "best_asset_contributor": best_asset,
            "asset_impacts": asset_impacts,
            "description": scenario.get("description", ""),
        }
