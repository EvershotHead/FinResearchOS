"""Tests for FactorLab API"""
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    """Create test client"""
    return TestClient(app)


class TestFactorAPI:
    """Test suite for FactorLab API"""

    def test_list_factors(self, client):
        """Test listing available factors"""
        response = client.get("/api/v1/factors/list")

        assert response.status_code == 200
        data = response.json()
        assert "factors" in data
        assert len(data["factors"]) >= 12

        # Check factor structure
        factor = data["factors"][0]
        assert "name" in factor
        assert "display_name" in factor
        assert "category" in factor
        assert "description" in factor
        assert "formula" in factor
        assert "required_fields" in factor
        assert "default_direction" in factor

    def test_get_factor_definition(self, client):
        """Test getting specific factor definition"""
        response = client.get("/api/v1/factors/definitions/momentum_20")

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "momentum_20"
        assert data["category"] == "momentum"
        assert "formula" in data

    def test_get_factor_definition_not_found(self, client):
        """Test getting nonexistent factor definition"""
        response = client.get("/api/v1/factors/definitions/nonexistent")

        assert response.status_code == 404

    def test_get_sample_universe(self, client):
        """Test getting sample universe"""
        response = client.post("/api/v1/factors/sample/universe")

        assert response.status_code == 200
        data = response.json()
        assert "symbols" in data
        assert "universe" in data
        assert len(data["symbols"]) >= 20

    def test_run_factor_analysis_sample(self, client):
        """Test running factor analysis with sample data"""
        response = client.post("/api/v1/factors/analyze", json={
            "universe": ["SAMPLE001", "SAMPLE002", "SAMPLE003", "SAMPLE004", "SAMPLE005",
                         "SAMPLE006", "SAMPLE007", "SAMPLE008", "SAMPLE009", "SAMPLE010"],
            "start_date": "2023-01-03",
            "end_date": "2024-02-26",
            "data_source": "sample",
            "factors": ["momentum_20", "reversal_5"],
            "horizons": [5, 20],
            "cleaning": {
                "missing": "drop",
                "winsorize": {"enabled": True, "method": "quantile", "lower": 0.01, "upper": 0.99},
                "standardize": "zscore",
                "neutralize": {"enabled": False, "by_industry": False, "by_market_cap": False},
            },
            "group_backtest": {
                "enabled": True,
                "n_groups": 5,
                "rebalance": "monthly",
                "long_short": True,
            },
        })

        assert response.status_code == 200
        data = response.json()

        assert data["status"] == "success"
        assert "run_id" in data
        assert "summary" in data
        assert "ic_summary" in data
        assert "group_backtest" in data

        # Check summary
        assert data["summary"]["n_factors"] == 2
        assert data["summary"]["n_symbols_used"] >= 5

        # Check IC summary
        assert len(data["ic_summary"]) > 0
        ic = data["ic_summary"][0]
        assert "factor_name" in ic
        assert "ic_mean" in ic
        assert "ic_std" in ic
        assert "ic_ir" in ic

        # Check group backtest
        assert len(data["group_backtest"]) > 0
        bt = data["group_backtest"][0]
        assert "factor_name" in bt
        assert "group_returns" in bt
        assert "long_short" in bt

    def test_run_factor_analysis_all_factors(self, client):
        """Test running factor analysis with all factors"""
        response = client.post("/api/v1/factors/analyze", json={
            "universe": ["SAMPLE001", "SAMPLE002", "SAMPLE003", "SAMPLE004", "SAMPLE005"],
            "start_date": "2023-06-01",
            "end_date": "2024-02-26",
            "data_source": "sample",
            "factors": ["momentum_20", "volatility_20", "ma_gap_20"],
            "horizons": [5],
            "cleaning": {
                "missing": "drop",
                "winsorize": {"enabled": True, "method": "quantile", "lower": 0.01, "upper": 0.99},
                "standardize": "zscore",
                "neutralize": {"enabled": False, "by_industry": False, "by_market_cap": False},
            },
            "group_backtest": {
                "enabled": True,
                "n_groups": 5,
                "rebalance": "monthly",
                "long_short": True,
            },
        })

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"

    def test_get_run_result(self, client):
        """Test getting run result"""
        # First run an analysis
        run_response = client.post("/api/v1/factors/analyze", json={
            "universe": ["SAMPLE001", "SAMPLE002", "SAMPLE003"],
            "start_date": "2023-06-01",
            "end_date": "2024-02-26",
            "data_source": "sample",
            "factors": ["momentum_20"],
            "horizons": [5],
            "cleaning": {
                "missing": "drop",
                "winsorize": {"enabled": False},
                "standardize": "none",
                "neutralize": {"enabled": False},
            },
            "group_backtest": {"enabled": False},
        })

        assert run_response.status_code == 200
        run_id = run_response.json()["run_id"]

        # Now get the result
        response = client.get(f"/api/v1/factors/runs/{run_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["run_id"] == run_id

    def test_list_runs(self, client):
        """Test listing runs"""
        response = client.get("/api/v1/factors/runs")

        assert response.status_code == 200
        data = response.json()
        assert "runs" in data

    def test_analysis_with_invalid_source(self, client):
        """Test analysis with invalid data source"""
        response = client.post("/api/v1/factors/analyze", json={
            "universe": ["SAMPLE001"],
            "start_date": "2023-01-01",
            "end_date": "2024-01-01",
            "data_source": "invalid_source",
            "factors": ["momentum_20"],
            "horizons": [5],
            "cleaning": {
                "missing": "drop",
                "winsorize": {"enabled": False},
                "standardize": "none",
                "neutralize": {"enabled": False},
            },
            "group_backtest": {"enabled": False},
        })

        # Pydantic validation returns 422 for invalid literal values
        assert response.status_code in [400, 422]

    def test_analysis_with_invalid_factor(self, client):
        """Test analysis with invalid factor name"""
        response = client.post("/api/v1/factors/analyze", json={
            "universe": ["SAMPLE001"],
            "start_date": "2023-01-01",
            "end_date": "2024-01-01",
            "data_source": "sample",
            "factors": ["nonexistent_factor"],
            "horizons": [5],
            "cleaning": {
                "missing": "drop",
                "winsorize": {"enabled": False},
                "standardize": "none",
                "neutralize": {"enabled": False},
            },
            "group_backtest": {"enabled": False},
        })

        assert response.status_code == 500  # Error from factor engine
