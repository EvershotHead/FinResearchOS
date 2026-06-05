"""Tests for portfolio contribution services."""
import pytest
import pandas as pd
import numpy as np
from app.services.analytics.portfolio_contribution import PortfolioContributionService


@pytest.fixture
def contrib_service():
    return PortfolioContributionService()


@pytest.fixture
def sample_data():
    np.random.seed(42)
    cov_matrix = pd.DataFrame(
        [[0.04, 0.01], [0.01, 0.01]],
        index=["A", "B"],
        columns=["A", "B"],
    )
    weights = pd.Series({"A": 0.6, "B": 0.4})
    return weights, cov_matrix


class TestRiskContributions:
    def test_risk_contributions_sum(self, contrib_service, sample_data):
        weights, cov_matrix = sample_data
        results = contrib_service.calculate_risk_contributions(weights, cov_matrix)
        assert len(results) == 2
        total_pct = sum(r["risk_contribution_pct"] for r in results)
        assert abs(total_pct - 1.0) < 0.01

    def test_risk_contributions_positive(self, contrib_service, sample_data):
        weights, cov_matrix = sample_data
        results = contrib_service.calculate_risk_contributions(weights, cov_matrix)
        for r in results:
            assert r["risk_contribution"] >= 0

    def test_with_asset_info(self, contrib_service, sample_data):
        weights, cov_matrix = sample_data
        asset_info = pd.DataFrame({
            "symbol": ["A", "B"],
            "asset_name": ["Asset A", "Asset B"],
            "asset_class": ["equity", "bond"],
        })
        results = contrib_service.calculate_risk_contributions(weights, cov_matrix, asset_info)
        assert results[0]["asset_name"] == "Asset A"


class TestReturnContributions:
    def test_return_contributions(self, contrib_service):
        aligned_returns = pd.DataFrame({
            "A": [0.01, 0.02, -0.01],
            "B": [0.005, 0.01, -0.005],
        }, index=pd.date_range("2020-01-01", periods=3))
        weights = pd.Series({"A": 0.6, "B": 0.4})
        results = contrib_service.calculate_return_contributions(aligned_returns, weights)
        assert len(results) == 2


class TestAssetClassContributions:
    def test_class_contributions(self, contrib_service):
        holdings = pd.DataFrame({
            "symbol": ["A", "B", "C"],
            "weight": [0.5, 0.3, 0.2],
            "asset_class": ["equity", "bond", "cash"],
        })
        risk_contribs = [
            {"symbol": "A", "risk_contribution": 0.03},
            {"symbol": "B", "risk_contribution": 0.01},
            {"symbol": "C", "risk_contribution": 0.001},
        ]
        return_contribs = [
            {"symbol": "A", "total_return_contribution": 0.05},
            {"symbol": "B", "total_return_contribution": 0.02},
            {"symbol": "C", "total_return_contribution": 0.005},
        ]
        results = contrib_service.calculate_asset_class_contributions(holdings, risk_contribs, return_contribs)
        assert len(results) == 3
