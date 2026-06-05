"""Tests for PortfolioLab API."""
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestPortfolioSample:
    def test_get_sample_portfolio(self):
        response = client.get("/api/v1/portfolio/sample")
        assert response.status_code == 200
        data = response.json()
        assert "portfolio" in data
        assert "prices_summary" in data
        assert "scenarios" in data

    def test_sample_portfolio_structure(self):
        response = client.get("/api/v1/portfolio/sample")
        data = response.json()
        portfolio = data["portfolio"]
        assert portfolio is not None
        assert portfolio["n_assets"] > 0
        assert abs(portfolio["weight_sum"] - 1.0) < 0.01


class TestPortfolioAnalyze:
    def test_analyze_sample(self):
        response = client.post("/api/v1/portfolio/analyze", json={
            "portfolio_source": "sample",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "frequency": "monthly",
            "run_optimization": True,
            "optimization_methods": ["equal_weight", "minimum_variance"],
            "run_stress_test": True,
            "stress_scenarios": ["equity_crash"],
            "include_macro_regime_analysis": True,
        })
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert "run_id" in data
        assert "summary" in data
        assert "risk_metrics" in data

    def test_analyze_has_nav(self):
        response = client.post("/api/v1/portfolio/analyze", json={
            "portfolio_source": "sample",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
        })
        data = response.json()
        assert len(data["portfolio_nav"]) > 0

    def test_analyze_has_risk_metrics(self):
        response = client.post("/api/v1/portfolio/analyze", json={
            "portfolio_source": "sample",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
        })
        data = response.json()
        rm = data["risk_metrics"]
        assert "sharpe_ratio" in rm
        assert "max_drawdown" in rm
        assert "var_95" in rm

    def test_analyze_has_correlation(self):
        response = client.post("/api/v1/portfolio/analyze", json={
            "portfolio_source": "sample",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
        })
        data = response.json()
        assert len(data["correlation_matrix"]) > 0

    def test_analyze_has_risk_contributions(self):
        response = client.post("/api/v1/portfolio/analyze", json={
            "portfolio_source": "sample",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
        })
        data = response.json()
        assert len(data["risk_contributions"]) > 0

    def test_analyze_has_stress_results(self):
        response = client.post("/api/v1/portfolio/analyze", json={
            "portfolio_source": "sample",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "run_stress_test": True,
            "stress_scenarios": ["equity_crash"],
        })
        data = response.json()
        assert len(data["stress_results"]) > 0

    def test_analyze_has_optimization(self):
        response = client.post("/api/v1/portfolio/analyze", json={
            "portfolio_source": "sample",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "run_optimization": True,
            "optimization_methods": ["equal_weight"],
        })
        data = response.json()
        assert len(data["optimization_results"]) > 0


class TestPortfolioRuns:
    def test_list_runs(self):
        # First create a run
        client.post("/api/v1/portfolio/analyze", json={
            "portfolio_source": "sample",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
        })
        response = client.get("/api/v1/portfolio/runs")
        assert response.status_code == 200
        data = response.json()
        assert "runs" in data

    def test_get_run_result(self):
        # Create a run
        create_resp = client.post("/api/v1/portfolio/analyze", json={
            "portfolio_source": "sample",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
        })
        run_id = create_resp.json()["run_id"]

        response = client.get(f"/api/v1/portfolio/runs/{run_id}")
        assert response.status_code == 200
        assert response.json()["run_id"] == run_id

    def test_run_not_found(self):
        response = client.get("/api/v1/portfolio/runs/nonexistent")
        assert response.status_code == 404


class TestPortfolioReport:
    def test_generate_report(self):
        create_resp = client.post("/api/v1/portfolio/analyze", json={
            "portfolio_source": "sample",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
        })
        run_id = create_resp.json()["run_id"]

        response = client.post(f"/api/v1/portfolio/runs/{run_id}/report")
        assert response.status_code == 200
        data = response.json()
        assert "content" in data
        assert len(data["content"]) > 0
        assert "report_id" in data
