"""Tests for EventLab API"""
import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


class TestEventAPI:
    """Test suite for EventLab API"""

    def test_list_event_types(self, client):
        """Test listing event types"""
        response = client.get("/api/v1/events/types")

        assert response.status_code == 200
        data = response.json()
        assert "event_types" in data
        assert len(data["event_types"]) > 0

        # Check structure
        event_type = data["event_types"][0]
        assert "value" in event_type
        assert "label" in event_type
        assert "description" in event_type

    def test_get_sample_events(self, client):
        """Test getting sample events"""
        response = client.get("/api/v1/events/sample/events")

        assert response.status_code == 200
        data = response.json()
        assert "n_events" in data
        assert "events" in data
        assert data["n_events"] > 0

    def test_run_event_study_sample(self, client):
        """Test running event study with sample data"""
        response = client.post("/api/v1/events/run-study", json={
            "events_source": "sample",
            "data_source": "sample",
            "benchmark_symbol": "SAMPLE_INDEX",
            "model": "market_model",
            "estimation_window": [-120, -20],
            "event_window": [-5, 5],
            "event_date_adjustment": "next_trading_day",
            "min_estimation_obs": 30,
            "car_windows": [[-1, 1], [-3, 3], [-5, 5]],
            "group_by": ["event_type", "industry"],
            "overlap_policy": "keep_all",
        })

        assert response.status_code == 200
        data = response.json()

        assert data["status"] == "success"
        assert "run_id" in data
        assert "summary" in data

        # Check summary
        assert data["summary"]["model"] == "market_model"
        assert data["summary"]["benchmark_symbol"] == "SAMPLE_INDEX"
        assert data["summary"]["n_events_used"] > 0

        # Check AAR series
        assert "aar_series" in data
        assert len(data["aar_series"]) > 0

        # Check CAAR series
        assert "caar_series" in data

        # Check CAR summary
        assert "car_summary" in data
        assert len(data["car_summary"]) > 0

        # Check event level results
        assert "event_level_results" in data
        assert len(data["event_level_results"]) > 0

    def test_run_event_study_mean_adjusted(self, client):
        """Test running event study with mean adjusted model"""
        response = client.post("/api/v1/events/run-study", json={
            "events_source": "sample",
            "data_source": "sample",
            "benchmark_symbol": "SAMPLE_INDEX",
            "model": "mean_adjusted",
            "estimation_window": [-60, -10],
            "event_window": [-3, 3],
            "event_date_adjustment": "next_trading_day",
            "min_estimation_obs": 20,
            "car_windows": [[-1, 1]],
            "group_by": ["event_type"],
            "overlap_policy": "keep_all",
        })

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["summary"]["model"] == "mean_adjusted"

    def test_run_event_study_market_adjusted(self, client):
        """Test running event study with market adjusted model"""
        response = client.post("/api/v1/events/run-study", json={
            "events_source": "sample",
            "data_source": "sample",
            "benchmark_symbol": "SAMPLE_INDEX",
            "model": "market_adjusted",
            "estimation_window": [-60, -10],
            "event_window": [-3, 3],
            "event_date_adjustment": "next_trading_day",
            "min_estimation_obs": 20,
            "car_windows": [[-1, 1]],
            "group_by": ["event_type"],
            "overlap_policy": "keep_all",
        })

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["summary"]["model"] == "market_adjusted"

    def test_get_run_result(self, client):
        """Test getting event study run result"""
        # First run a study
        run_response = client.post("/api/v1/events/run-study", json={
            "events_source": "sample",
            "data_source": "sample",
            "benchmark_symbol": "SAMPLE_INDEX",
            "model": "mean_adjusted",
            "estimation_window": [-60, -10],
            "event_window": [-3, 3],
            "event_date_adjustment": "next_trading_day",
            "min_estimation_obs": 20,
            "car_windows": [[-1, 1]],
            "group_by": ["event_type"],
            "overlap_policy": "keep_all",
        })

        assert run_response.status_code == 200
        run_id = run_response.json()["run_id"]

        # Get the result
        response = client.get(f"/api/v1/events/runs/{run_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["run_id"] == run_id

    def test_list_runs(self, client):
        """Test listing event study runs"""
        response = client.get("/api/v1/events/runs")

        assert response.status_code == 200
        data = response.json()
        assert "runs" in data

    def test_generate_report(self, client):
        """Test generating event study report"""
        # First run a study
        run_response = client.post("/api/v1/events/run-study", json={
            "events_source": "sample",
            "data_source": "sample",
            "benchmark_symbol": "SAMPLE_INDEX",
            "model": "mean_adjusted",
            "estimation_window": [-60, -10],
            "event_window": [-3, 3],
            "event_date_adjustment": "next_trading_day",
            "min_estimation_obs": 20,
            "car_windows": [[-1, 1]],
            "group_by": ["event_type"],
            "overlap_policy": "keep_all",
        })

        assert run_response.status_code == 200
        run_id = run_response.json()["run_id"]

        # Generate report
        response = client.post(f"/api/v1/events/runs/{run_id}/report")

        assert response.status_code == 200
        data = response.json()
        assert "report_id" in data
        assert "content" in data
        assert len(data["content"]) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
