"""Tests for MacroLab API"""
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


class TestMacroAPI:
    """Test suite for MacroLab API"""

    def test_list_indicators(self, client):
        """Test listing macro indicators"""
        response = client.get("/api/v1/macro/indicators")

        assert response.status_code == 200
        data = response.json()
        assert "indicators" in data
        assert len(data["indicators"]) > 0

        # Check structure
        indicator = data["indicators"][0]
        assert "indicator_code" in indicator
        assert "indicator_name" in indicator
        assert "category" in indicator

    def test_run_macro_analysis_sample(self, client):
        """Test running macro analysis with sample data"""
        response = client.post("/api/v1/macro/analyze", json={
            "macro_source": "sample",
            "asset_source": "sample",
            "indicators": ["PMI", "CPI_YOY", "PPI_YOY", "M2_YOY"],
            "start_date": "2016-01-01",
            "end_date": "2025-12-31",
            "frequency": "monthly",
            "transforms": ["zscore", "percentile_rank", "diff"],
            "score_method": "percentile",
            "regime_method": "growth_inflation",
            "rolling_window": 36,
            "asset_horizons": [1, 3],
            "correlation_method": "pearson",
            "include_rotation_signal": True,
        })

        assert response.status_code == 200
        data = response.json()

        assert data["status"] == "success"
        assert "run_id" in data
        assert "summary" in data

        # Check summary
        assert data["summary"]["n_indicators"] > 0
        assert data["summary"]["n_assets"] > 0
        assert data["summary"]["n_observations"] > 0

        # Check results
        assert "macro_score_series" in data
        assert "regime_series" in data
        assert "rotation_signals" in data

    def test_run_macro_analysis_all_indicators(self, client):
        """Test running macro analysis with all indicators"""
        response = client.post("/api/v1/macro/analyze", json={
            "macro_source": "sample",
            "asset_source": "sample",
            "start_date": "2016-01-01",
            "end_date": "2025-12-31",
            "frequency": "monthly",
            "transforms": ["zscore", "percentile_rank"],
            "score_method": "percentile",
            "regime_method": "growth_inflation",
            "rolling_window": 24,
            "asset_horizons": [1, 3, 6],
            "correlation_method": "pearson",
            "include_rotation_signal": True,
        })

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"

    def test_get_run_result(self, client):
        """Test getting run result"""
        # First run analysis
        run_response = client.post("/api/v1/macro/analyze", json={
            "macro_source": "sample",
            "asset_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "transforms": ["zscore"],
            "regime_method": "growth_inflation",
            "rolling_window": 12,
        })

        assert run_response.status_code == 200
        run_id = run_response.json()["run_id"]

        # Get result
        response = client.get(f"/api/v1/macro/runs/{run_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["run_id"] == run_id

    def test_list_runs(self, client):
        """Test listing runs"""
        response = client.get("/api/v1/macro/runs")
        assert response.status_code == 200
        data = response.json()
        assert "runs" in data

    def test_generate_report(self, client):
        """Test generating report"""
        # First run analysis
        run_response = client.post("/api/v1/macro/analyze", json={
            "macro_source": "sample",
            "asset_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "transforms": ["zscore"],
            "regime_method": "growth_inflation",
            "rolling_window": 12,
        })

        assert run_response.status_code == 200
        run_id = run_response.json()["run_id"]

        # Generate report
        response = client.post(f"/api/v1/macro/runs/{run_id}/report")
        assert response.status_code == 200
        data = response.json()
        assert "report_id" in data
        assert "content" in data
        assert len(data["content"]) > 0

    def test_macro_scores_present(self, client):
        """Test that macro scores are present in response"""
        response = client.post("/api/v1/macro/analyze", json={
            "macro_source": "sample",
            "asset_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "transforms": ["zscore", "percentile_rank"],
            "regime_method": "growth_inflation",
            "rolling_window": 12,
        })

        assert response.status_code == 200
        data = response.json()

        # Check macro score series
        assert len(data["macro_score_series"]) > 0
        score_item = data["macro_score_series"][0]
        assert "macro_score" in score_item
        assert "growth_score" in score_item
        assert "inflation_score" in score_item

    def test_regime_series_present(self, client):
        """Test that regime series are present in response"""
        response = client.post("/api/v1/macro/analyze", json={
            "macro_source": "sample",
            "asset_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "transforms": ["zscore"],
            "regime_method": "growth_inflation",
            "rolling_window": 12,
        })

        assert response.status_code == 200
        data = response.json()

        # Check regime series
        assert len(data["regime_series"]) > 0
        regime_item = data["regime_series"][0]
        assert "growth_inflation_regime" in regime_item

    def test_rotation_signals_present(self, client):
        """Test that rotation signals are present in response"""
        response = client.post("/api/v1/macro/analyze", json={
            "macro_source": "sample",
            "asset_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "transforms": ["zscore"],
            "regime_method": "growth_inflation",
            "rolling_window": 12,
            "include_rotation_signal": True,
        })

        assert response.status_code == 200
        data = response.json()

        # Check rotation signals
        assert len(data["rotation_signals"]) > 0
        signal = data["rotation_signals"][0]
        assert "asset_class" in signal
        assert "signal" in signal
        assert "reason" in signal
        assert signal["signal"] in ["positive", "neutral", "negative"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
