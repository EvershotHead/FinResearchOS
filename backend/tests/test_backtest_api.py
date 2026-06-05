"""Tests for BacktestLab API."""
import os
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

SAMPLE_DATA_EXISTS = os.path.exists(
    os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "samples", "backtestlab_sample_prices.csv")
)


class TestBacktestStrategies:
    """Test strategy listing."""

    def test_list_strategies(self):
        """Test listing available strategies."""
        response = client.get("/api/v1/backtest/strategies")
        assert response.status_code == 200
        data = response.json()
        assert "strategies" in data
        assert len(data["strategies"]) >= 5
        types = [s["strategy_type"] for s in data["strategies"]]
        assert "buy_and_hold" in types
        assert "momentum_rotation" in types


class TestBacktestSample:
    """Test sample data endpoint."""

    def test_get_sample_summary(self):
        """Test getting sample data summary."""
        response = client.get("/api/v1/backtest/sample")
        assert response.status_code == 200
        data = response.json()
        assert "prices" in data
        assert "benchmark" in data


@pytest.mark.skipif(not SAMPLE_DATA_EXISTS, reason="Sample data not generated")
class TestBacktestRun:
    """Test backtest run endpoints."""

    def test_run_buy_and_hold(self):
        """Test running buy and hold backtest."""
        response = client.post("/api/v1/backtest/run", json={
            "strategy_type": "buy_and_hold",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "frequency": "monthly",
            "initial_capital": 1000000,
        })
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert "run_id" in data
        assert "nav_series" in data
        assert len(data["nav_series"]) > 0

    def test_run_momentum_rotation(self):
        """Test running momentum rotation backtest."""
        response = client.post("/api/v1/backtest/run", json={
            "strategy_type": "momentum_rotation",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "frequency": "monthly",
            "strategy_params": {
                "lookback": 6,
                "top_n": 2,
                "safe_asset": "CASH",
            },
        })
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["summary"]["strategy_type"] == "momentum_rotation"

    def test_result_has_risk_metrics(self):
        """Test that result includes risk metrics."""
        response = client.post("/api/v1/backtest/run", json={
            "strategy_type": "buy_and_hold",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "frequency": "monthly",
        })
        data = response.json()
        assert "risk_metrics" in data
        assert "sharpe_ratio" in data["risk_metrics"]

    def test_result_has_trades(self):
        """Test that result includes trades."""
        response = client.post("/api/v1/backtest/run", json={
            "strategy_type": "momentum_rotation",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "frequency": "monthly",
            "strategy_params": {"lookback": 3, "top_n": 2},
        })
        data = response.json()
        assert "trades" in data
        assert "positions" in data

    def test_result_has_report_available(self):
        """Test that result includes report_available flag."""
        response = client.post("/api/v1/backtest/run", json={
            "strategy_type": "buy_and_hold",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "frequency": "monthly",
        })
        data = response.json()
        assert "report_available" in data
        assert data["report_available"] is True


@pytest.mark.skipif(not SAMPLE_DATA_EXISTS, reason="Sample data not generated")
class TestBacktestRuns:
    """Test run listing and retrieval."""

    def test_list_runs(self):
        """Test listing runs."""
        # First run a backtest
        client.post("/api/v1/backtest/run", json={
            "strategy_type": "buy_and_hold",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "frequency": "monthly",
        })

        response = client.get("/api/v1/backtest/runs")
        assert response.status_code == 200
        data = response.json()
        assert "runs" in data
        assert len(data["runs"]) > 0

    def test_get_run_result(self):
        """Test getting a specific run result."""
        # First run a backtest
        run_response = client.post("/api/v1/backtest/run", json={
            "strategy_type": "buy_and_hold",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "frequency": "monthly",
        })
        run_id = run_response.json()["run_id"]

        response = client.get(f"/api/v1/backtest/runs/{run_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["run_id"] == run_id


@pytest.mark.skipif(not SAMPLE_DATA_EXISTS, reason="Sample data not generated")
class TestBacktestReport:
    """Test report generation."""

    def test_generate_report(self):
        """Test generating a backtest report."""
        # First run a backtest
        run_response = client.post("/api/v1/backtest/run", json={
            "strategy_type": "buy_and_hold",
            "price_source": "sample",
            "start_date": "2020-01-01",
            "end_date": "2025-12-31",
            "frequency": "monthly",
        })
        run_id = run_response.json()["run_id"]

        response = client.post(f"/api/v1/backtest/runs/{run_id}/report")
        assert response.status_code == 200
        data = response.json()
        assert "content" in data
        assert "report_id" in data
        assert "策略回测报告" in data["content"]
