"""Tests for portfolio stress testing services."""
import pytest
import pandas as pd
from app.services.analytics.portfolio_stress import PortfolioStressService


@pytest.fixture
def stress_service():
    return PortfolioStressService()


@pytest.fixture
def sample_holdings():
    return pd.DataFrame({
        "symbol": ["CSI300", "CGB10Y", "GOLD"],
        "weight": [0.5, 0.3, 0.2],
        "asset_class": ["equity", "bond", "gold"],
    })


class TestStressScenarios:
    def test_builtin_scenarios(self, stress_service):
        scenarios = stress_service.load_builtin_scenarios()
        assert len(scenarios) >= 6
        assert all("scenario_id" in s for s in scenarios)

    def test_equity_crash(self, stress_service, sample_holdings):
        results = stress_service.run_scenarios(sample_holdings, ["equity_crash"])
        assert len(results) == 1
        assert results[0]["scenario_id"] == "equity_crash"
        assert results[0]["portfolio_return"] < 0

    def test_higher_equity_weight_more_loss(self, stress_service):
        heavy_equity = pd.DataFrame({
            "symbol": ["E", "B"],
            "weight": [0.9, 0.1],
            "asset_class": ["equity", "bond"],
        })
        light_equity = pd.DataFrame({
            "symbol": ["E", "B"],
            "weight": [0.1, 0.9],
            "asset_class": ["equity", "bond"],
        })
        r1 = stress_service.run_scenarios(heavy_equity, ["equity_crash"])
        r2 = stress_service.run_scenarios(light_equity, ["equity_crash"])
        assert r1[0]["portfolio_return"] < r2[0]["portfolio_return"]

    def test_scenario_with_all_classes(self, stress_service, sample_holdings):
        results = stress_service.run_scenarios(sample_holdings, ["stagflation_shock"])
        assert len(results) == 1
        assert "asset_impacts" in results[0]
        assert len(results[0]["asset_impacts"]) == 3

    def test_unknown_asset_class(self, stress_service):
        holdings = pd.DataFrame({
            "symbol": ["X"],
            "weight": [1.0],
            "asset_class": ["crypto"],
        })
        results = stress_service.run_scenarios(holdings, ["equity_crash"])
        assert len(results) == 1
        assert results[0]["portfolio_return"] == 0.0  # No shock for unknown class

    def test_multiple_scenarios(self, stress_service, sample_holdings):
        results = stress_service.run_scenarios(
            sample_holdings,
            ["equity_crash", "bond_selloff", "recession_shock"]
        )
        assert len(results) == 3
